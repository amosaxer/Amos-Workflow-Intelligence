FREQUENCY_PER_WEEK = {
    "Daily": 7.0,
    "Weekly": 1.0,
    "Monthly": 12.0 / 52.0,
    "Occasional": 0.25,
}


def weekly_minutes(duration_minutes, frequency):
    if frequency not in FREQUENCY_PER_WEEK:
        raise ValueError("Unsupported task frequency.")
    duration = float(duration_minutes)
    if duration < 0:
        raise ValueError("Duration cannot be negative.")
    return duration * FREQUENCY_PER_WEEK[frequency]


def savings_summary(automations, time_logs):
    estimated_weekly = sum(float(a["estimated_savings_minutes"]) for a in automations if a["status"] == "Active")
    actual_from_automations = sum(float(a["actual_savings_minutes"]) for a in automations)
    maintenance = sum(float(a["maintenance_minutes"]) for a in automations)
    actual_from_logs = sum(float(log["minutes"]) for log in time_logs if log["log_type"] == "saved")
    measured_saved = actual_from_automations + actual_from_logs
    return {
        "weekly_estimated_minutes": estimated_weekly,
        "monthly_estimated_minutes": estimated_weekly * 52.0 / 12.0,
        "actual_minutes": measured_saved,
        "maintenance_minutes": maintenance,
        "net_actual_minutes": measured_saved - maintenance,
    }
