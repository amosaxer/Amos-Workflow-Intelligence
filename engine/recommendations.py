from .analyzer import analyze_task
from .time_calculator import weekly_minutes


def refresh_opportunities(db, tasks, weights):
    results = []
    for task in tasks:
        row = dict(task)
        row["weekly_minutes"] = weekly_minutes(row["duration_minutes"], row["frequency"])
        analysis = analyze_task(row, weights)
        db.execute(
            """INSERT INTO automation_opportunities (task_id, recommendation, score, rationale, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(task_id) DO UPDATE SET recommendation=excluded.recommendation,
            score=excluded.score, rationale=excluded.rationale, updated_at=CURRENT_TIMESTAMP""",
            (task["id"], analysis["recommendation"], analysis["score"], analysis["rationale"]),
        )
        results.append({**row, **analysis})
    db.commit()
    return results
