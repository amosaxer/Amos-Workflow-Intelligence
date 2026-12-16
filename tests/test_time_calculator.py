import unittest

from engine.time_calculator import savings_summary, weekly_minutes


class TimeCalculatorTests(unittest.TestCase):
    def test_frequency_conversions(self):
        self.assertEqual(weekly_minutes(30, "Daily"), 210)
        self.assertEqual(weekly_minutes(30, "Weekly"), 30)
        self.assertAlmostEqual(weekly_minutes(60, "Monthly"), 60 * 12 / 52)
        self.assertEqual(weekly_minutes(40, "Occasional"), 10)

    def test_invalid_frequency_and_negative_time_are_rejected(self):
        with self.assertRaises(ValueError):
            weekly_minutes(10, "Hourly")
        with self.assertRaises(ValueError):
            weekly_minutes(-1, "Weekly")

    def test_estimated_measured_and_net_savings_are_separate(self):
        automations = [
            {"status": "Active", "estimated_savings_minutes": 90, "actual_savings_minutes": 35, "maintenance_minutes": 10},
            {"status": "Paused", "estimated_savings_minutes": 200, "actual_savings_minutes": 15, "maintenance_minutes": 5},
        ]
        logs = [{"log_type": "saved", "minutes": 20}, {"log_type": "spent", "minutes": 60}]
        result = savings_summary(automations, logs)
        self.assertEqual(result["weekly_estimated_minutes"], 90)
        self.assertEqual(result["monthly_estimated_minutes"], 90 * 52 / 12)
        self.assertEqual(result["actual_minutes"], 70)
        self.assertEqual(result["maintenance_minutes"], 15)
        self.assertEqual(result["net_actual_minutes"], 55)


if __name__ == "__main__":
    unittest.main()
