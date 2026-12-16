import unittest

from engine.analyzer import analyze_task


class AnalyzerTests(unittest.TestCase):
    def test_promising_low_complexity_task_is_automated(self):
        result = analyze_task({
            "weekly_minutes": 180, "frequency": "Daily", "frustration": 5,
            "difficulty": 1, "monthly_cost": 50, "reliability": 1, "maintenance_minutes": 0,
        })
        self.assertEqual(result["recommendation"], "AUTOMATE")
        self.assertGreater(result["score"], 60)
        self.assertIn("minutes per week", result["rationale"])

    def test_costly_setup_and_maintenance_blocks_automation(self):
        result = analyze_task({
            "weekly_minutes": 35, "frustration": 5, "difficulty": 5, "monthly_cost": 100,
            "reliability": 1, "maintenance_minutes": 20,
        })
        self.assertNotEqual(result["recommendation"], "AUTOMATE")
        self.assertIn("too small", result["rationale"])

    def test_high_reliability_need_routes_to_human_review(self):
        result = analyze_task({
            "weekly_minutes": 180, "frustration": 4, "difficulty": 2, "monthly_cost": 0,
            "reliability": 5, "maintenance_minutes": 0,
        })
        self.assertEqual(result["recommendation"], "DELEGATE")

    def test_custom_weights_are_normalized(self):
        task = {"weekly_minutes": 180, "frustration": 5, "difficulty": 1,
                "monthly_cost": 50, "reliability": 1, "maintenance_minutes": 0}
        one = analyze_task(task, {"time": 1})
        many = analyze_task(task, {"time": 4})
        self.assertEqual(one["score"], many["score"])


if __name__ == "__main__":
    unittest.main()
