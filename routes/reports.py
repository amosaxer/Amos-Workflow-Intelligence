import csv
import io
from datetime import date

from flask import Blueprint, Response, render_template, url_for

from database.db import get_db
from engine.time_calculator import savings_summary, weekly_minutes

bp = Blueprint("reports", __name__, url_prefix="/reports")


def report_data(db):
    automations = db.execute("SELECT * FROM automations ORDER BY name").fetchall()
    logs = db.execute("SELECT * FROM time_logs ORDER BY logged_on DESC, id DESC").fetchall()
    summary = savings_summary(automations, logs)
    tasks = db.execute(
        """SELECT t.*, c.name AS category FROM tasks t JOIN categories c ON c.id=t.category_id
        ORDER BY c.name, t.title"""
    ).fetchall()
    category_totals = {}
    for task in tasks:
        category_totals[task["category"]] = category_totals.get(task["category"], 0) + weekly_minutes(
            task["duration_minutes"], task["frequency"])
    return summary, automations, logs, tasks, category_totals


@bp.get("/")
def index():
    summary, automations, logs, tasks, category_totals = report_data(get_db())
    return render_template("reports.html", summary=summary, automations=automations, logs=logs,
                           tasks=tasks, category_totals=category_totals,
                           export_url=url_for("reports.export"), today=date.today().isoformat())


@bp.get("/export.csv")
def export():
    summary, automations, logs, tasks, categories = report_data(get_db())
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Amos Workflow Intelligence report", date.today().isoformat()])
    writer.writerow(["Metric", "Minutes"])
    writer.writerow(["Estimated weekly savings (active automations)", round(summary["weekly_estimated_minutes"], 2)])
    writer.writerow(["Estimated monthly savings", round(summary["monthly_estimated_minutes"], 2)])
    writer.writerow(["Measured actual savings", round(summary["actual_minutes"], 2)])
    writer.writerow(["Maintenance time", round(summary["maintenance_minutes"], 2)])
    writer.writerow(["Net measured savings", round(summary["net_actual_minutes"], 2)])
    writer.writerow([])
    writer.writerow(["Automation", "Status", "Estimated weekly minutes", "Measured actual minutes", "Maintenance minutes"])
    for item in automations:
        writer.writerow([item["name"], item["status"], item["estimated_savings_minutes"],
                         item["actual_savings_minutes"], item["maintenance_minutes"]])
    writer.writerow([])
    writer.writerow(["Task", "Category", "Frequency", "Weekly minutes"])
    for task in tasks:
        writer.writerow([task["title"], task["category"], task["frequency"],
                         round(weekly_minutes(task["duration_minutes"], task["frequency"]), 2)])
    writer.writerow([])
    writer.writerow(["Category", "Weekly minutes"])
    for category, minutes in categories.items():
        writer.writerow([category, round(minutes, 2)])
    writer.writerow([])
    writer.writerow(["Date", "Type", "Minutes", "Notes"])
    for log in logs:
        writer.writerow([log["logged_on"], log["log_type"], log["minutes"], log["notes"]])
    return Response(
        buffer.getvalue(), mimetype="text/csv",
        headers={"Content-Disposition": 'attachment; filename="amos-workflow-report.csv"'},
    )


@bp.post("/logs")
def add_log():
    from flask import flash, redirect, request
    from routes.common import number, optional
    db = get_db()
    try:
        log_type = request.form.get("log_type")
        if log_type not in ("spent", "saved"):
            raise ValueError("Choose a valid time log type.")
        minutes = number(request.form, "minutes", "Minutes", 0, 100000)
        logged_on = request.form.get("logged_on", "").strip()
        date.fromisoformat(logged_on)
        task_raw = request.form.get("task_id", "").strip()
        task_id = int(task_raw) if task_raw else None
        notes = optional(request.form, "notes", "Note", 1000)
        if task_id is not None and not db.execute("SELECT 1 FROM tasks WHERE id=?", (task_id,)).fetchone():
            raise ValueError("Choose an existing task.")
    except ValueError:
        flash("Enter a valid date, type, duration, and optional task.", "error")
        return redirect(url_for("reports.index"))
    db.execute("INSERT INTO time_logs (task_id, log_type, minutes, logged_on, notes) VALUES (?, ?, ?, ?, ?)",
               (task_id, log_type, minutes, logged_on, notes))
    db.commit()
    flash("Time log recorded.", "success")
    return redirect(url_for("reports.index"))


@bp.post("/logs/<int:log_id>/delete")
def delete_log(log_id):
    from flask import flash, redirect
    db = get_db()
    db.execute("DELETE FROM time_logs WHERE id=?", (log_id,))
    db.commit()
    flash("Time log removed.", "success")
    return redirect(url_for("reports.index"))
