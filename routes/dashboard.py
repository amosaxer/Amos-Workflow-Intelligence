from datetime import date, timedelta

from flask import Blueprint, render_template

from database.db import get_db
from engine.recommendations import refresh_opportunities
from engine.time_calculator import savings_summary, weekly_minutes

bp = Blueprint("dashboard", __name__)


@bp.get("/")
def index():
    db = get_db()
    tasks = db.execute(
        """SELECT t.*, c.name AS category, c.color AS category_color
        FROM tasks t JOIN categories c ON c.id=t.category_id ORDER BY t.updated_at DESC"""
    ).fetchall()
    weights = {
        row["key"].replace("weight_", ""): float(row["value"])
        for row in db.execute("SELECT key, value FROM user_preferences WHERE key LIKE 'weight_%'")
    }
    analyzed = refresh_opportunities(db, tasks, weights)
    analyzed.sort(key=lambda task: task["score"], reverse=True)
    weekly_by_category = {}
    for task in analyzed:
        task["weekly_minutes"] = weekly_minutes(task["duration_minutes"], task["frequency"])
        weekly_by_category[task["category"]] = weekly_by_category.get(task["category"], 0) + task["weekly_minutes"]
    automations = db.execute("SELECT * FROM automations").fetchall()
    time_logs = db.execute("SELECT * FROM time_logs").fetchall()
    summary = savings_summary(automations, time_logs)
    by_recommendation = {key: sum(1 for task in analyzed if task["recommendation"] == key)
                         for key in ("AUTOMATE", "SIMPLIFY", "DELEGATE", "ELIMINATE")}
    total_weekly = sum(weekly_by_category.values())
    stats = {
        "task_count": len(analyzed),
        "daily_count": sum(1 for task in analyzed if task["frequency"] == "Daily"),
        "weekly_count": sum(1 for task in analyzed if task["frequency"] == "Weekly"),
        "estimated_waste": sum(task["weekly_minutes"] * (task["frustration"] / 5) for task in analyzed),
        "potential_savings": sum(task["weekly_minutes"] * 0.7 for task in analyzed
                                 if task["recommendation"] == "AUTOMATE"),
        "active_automations": sum(1 for item in automations if item["status"] == "Active"),
        "pending_opportunities": sum(1 for task in analyzed if task["recommendation"] == "AUTOMATE"),
        "total_weekly": total_weekly,
        "actual_saved": summary["actual_minutes"],
    }
    chart_data = {
        "categories": list(weekly_by_category.keys()),
        "category_minutes": [round(value, 1) for value in weekly_by_category.values()],
        "recommendations": list(by_recommendation.keys()),
        "recommendation_counts": list(by_recommendation.values()),
        "weekly_labels": [],
        "weekly_spent": [],
        "weekly_saved": [],
        "savings_labels": ["Estimated weekly", "Measured actual"],
        "savings_minutes": [round(summary["weekly_estimated_minutes"], 1), round(summary["actual_minutes"], 1)],
    }
    monday = date.today() - timedelta(days=date.today().weekday())
    starts = [monday - timedelta(weeks=offset) for offset in reversed(range(8))]
    buckets = {start: {"spent": 0.0, "saved": 0.0} for start in starts}
    for log in time_logs:
        logged_date = date.fromisoformat(log["logged_on"])
        start = logged_date - timedelta(days=logged_date.weekday())
        if start in buckets:
            buckets[start][log["log_type"]] += float(log["minutes"])
    chart_data["weekly_labels"] = [start.strftime("%b %d") for start in starts]
    chart_data["weekly_spent"] = [round(buckets[start]["spent"], 1) for start in starts]
    chart_data["weekly_saved"] = [round(buckets[start]["saved"], 1) for start in starts]
    return render_template("dashboard.html", stats=stats, chart_data=chart_data,
                           opportunities=analyzed[:5], savings=summary)
