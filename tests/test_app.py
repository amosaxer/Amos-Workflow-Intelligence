import csv
import io
import os
import tempfile
import unittest

from app import create_app
from database.db import get_db


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.temp_dir.name, "test.sqlite3")
        self.app = create_app({"TESTING": True, "DATABASE": self.database_path, "SECRET_KEY": "test-key"})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def category_id(self):
        with self.app.app_context():
            return get_db().execute("SELECT id FROM categories LIMIT 1").fetchone()["id"]

    def test_dashboard_and_task_crud_calculations(self):
        response = self.client.post("/tasks/new", data={
            "title": "Weekly reading review", "description": "Review class notes",
            "category_id": self.category_id(), "frequency": "Weekly", "duration_minutes": "75",
            "frustration": "4", "difficulty": "2", "monthly_cost": "0",
            "reliability": "2", "maintenance_minutes": "0",
        })
        self.assertEqual(response.status_code, 302)
        page = self.client.get("/tasks/")
        self.assertIn(b"Weekly reading review", page.data)
        self.assertIn(b"75 min", page.data)
        with self.app.app_context():
            row = get_db().execute("SELECT * FROM tasks WHERE title=?", ("Weekly reading review",)).fetchone()
            self.assertIsNotNone(row)
            task_id = row["id"]
        response = self.client.post(f"/tasks/{task_id}/edit", data={
            "title": "Updated review", "category_id": self.category_id(), "frequency": "Daily",
            "duration_minutes": "10", "frustration": "2", "difficulty": "2",
            "monthly_cost": "0", "reliability": "2", "maintenance_minutes": "0",
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn(b"Updated review", self.client.get("/tasks/").data)
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.post(f"/tasks/{task_id}/delete").status_code, 302)

    def test_invalid_task_is_not_persisted(self):
        self.client.post("/tasks/new", data={
            "title": "Invalid", "category_id": self.category_id(), "frequency": "Yearly",
            "duration_minutes": "-2", "frustration": "3", "difficulty": "2",
            "monthly_cost": "0", "reliability": "2", "maintenance_minutes": "0",
        })
        with self.app.app_context():
            self.assertIsNone(get_db().execute("SELECT 1 FROM tasks WHERE title='Invalid'").fetchone())
        self.client.post("/tasks/new", data={
            "title": "NaN duration", "category_id": self.category_id(), "frequency": "Weekly",
            "duration_minutes": "nan", "frustration": "3", "difficulty": "2",
            "monthly_cost": "0", "reliability": "2", "maintenance_minutes": "0",
        })
        with self.app.app_context():
            self.assertIsNone(get_db().execute("SELECT 1 FROM tasks WHERE title='NaN duration'").fetchone())
        self.client.post("/tasks/new", data={
            "title": "Long description", "description": "x" * 2001,
            "category_id": self.category_id(), "frequency": "Weekly",
            "duration_minutes": "10", "frustration": "3", "difficulty": "2",
            "monthly_cost": "0", "reliability": "2", "maintenance_minutes": "0",
        })
        with self.app.app_context():
            self.assertIsNone(get_db().execute("SELECT 1 FROM tasks WHERE title='Long description'").fetchone())

    def test_database_records_persist_between_connections(self):
        with self.app.app_context():
            db = get_db()
            db.execute("INSERT INTO time_logs (log_type, minutes, logged_on) VALUES ('saved', 12, '2026-01-02')")
            db.commit()
        with self.app.app_context():
            self.assertEqual(get_db().execute("SELECT minutes FROM time_logs").fetchone()["minutes"], 12)

    def test_automation_savings_log_and_csv_report(self):
        self.client.post("/automations/new", data={
            "name": "Local notes helper", "description": "A test record", "status": "Active",
            "implementation_date": "2026-01-01", "maintenance_minutes": "5", "errors": "",
            "estimated_savings_minutes": "80", "actual_savings_minutes": "25",
        })
        self.client.post("/reports/logs", data={
            "log_type": "saved", "minutes": "15", "logged_on": "2026-01-05", "task_id": "", "notes": "Measured",
        })
        page = self.client.get("/reports/")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"0.7", page.data)
        export = self.client.get("/reports/export.csv")
        self.assertEqual(export.status_code, 200)
        self.assertEqual(export.mimetype, "text/csv")
        rows = list(csv.reader(io.StringIO(export.get_data(as_text=True))))
        self.assertIn(["Local notes helper", "Active", "80.0", "25.0", "5.0"], rows)
        self.assertIn(["Measured actual savings", "40.0"], rows)

    def test_workflow_template_creates_a_plan_without_execution(self):
        response = self.client.post("/workflows/create", data={"template_index": "0"})
        self.assertEqual(response.status_code, 302)
        page = self.client.get("/workflows/")
        self.assertIn(b"Organizing lecture notes", page.data)
        self.assertIn(b"has not been executed", page.data)

    def test_category_can_be_edited_and_categories_in_use_are_protected(self):
        with self.app.app_context():
            category_id = get_db().execute("SELECT id FROM categories LIMIT 1").fetchone()["id"]
            db = get_db()
            db.execute(
                """INSERT INTO tasks
                (title, category_id, frequency, duration_minutes, frustration, difficulty, reliability)
                VALUES ('Category protection fixture', ?, 'Weekly', 10, 2, 2, 2)""",
                (category_id,),
            )
            db.commit()
        response = self.client.post(f"/settings/categories/{category_id}/edit", data={
            "name": "Academic work", "color": "#8866ff",
        })
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            category = get_db().execute("SELECT name, color FROM categories WHERE id=?", (category_id,)).fetchone()
            self.assertEqual((category["name"], category["color"]), ("Academic work", "#8866ff"))
        self.client.post(f"/settings/categories/{category_id}/delete")
        with self.app.app_context():
            self.assertIsNotNone(get_db().execute("SELECT id FROM categories WHERE id=?", (category_id,)).fetchone())

    def test_production_post_requires_a_session_csrf_token(self):
        protected = create_app({
            "TESTING": False, "DATABASE": os.path.join(self.temp_dir.name, "protected.sqlite3"),
            "SECRET_KEY": "test-key",
        })
        response = protected.test_client().post("/tasks/new", data={"title": "Forged"})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
