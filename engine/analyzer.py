DEFAULT_WEIGHTS = {
    "time": 0.35,
    "frustration": 0.20,
    "difficulty": 0.15,
    "cost": 0.10,
    "reliability": 0.10,
    "maintenance": 0.10,
}


def analyze_task(task, weights=None):
    weights = weights or DEFAULT_WEIGHTS
    total_weight = sum(max(float(weights.get(key, 0)), 0) for key in DEFAULT_WEIGHTS)
    if total_weight <= 0:
        weights = DEFAULT_WEIGHTS
        total_weight = sum(DEFAULT_WEIGHTS.values())
    weekly = float(task.get("weekly_minutes", 0))
    frequency = task.get("frequency", "Weekly")
    time_score = min(weekly / 300.0, 1.0)
    frustration = (int(task.get("frustration", 1)) - 1) / 4
    difficulty = (int(task.get("difficulty", 1)) - 1) / 4
    cost = min(float(task.get("monthly_cost", 0)) / 100.0, 1.0)
    reliability_need = (int(task.get("reliability", 3)) - 1) / 4
    maintenance_ratio = min(float(task.get("maintenance_minutes", 0)) / max(weekly, 1), 1.0)
    score = 100 * sum(
        max(float(weights.get(key, 0)), 0) / total_weight * value
        for key, value in {
            "time": time_score,
            "frustration": frustration,
            "difficulty": 1 - difficulty,
            "cost": cost,
            "reliability": 1 - reliability_need,
            "maintenance": 1 - maintenance_ratio,
        }.items()
    )
    benefit_minutes = weekly * 0.7
    setup_cost_minutes = difficulty * 90
    maintenance_cost_minutes = float(task.get("maintenance_minutes", 0))
    if weekly <= 10 or benefit_minutes <= setup_cost_minutes / 12 + maintenance_cost_minutes:
        recommendation = "ELIMINATE" if weekly <= 10 and frustration >= 0.5 else "SIMPLIFY"
        rationale = "The recoverable time is too small to justify an automation; remove or streamline the steps first."
    elif difficulty >= 0.75 or reliability_need >= 0.75:
        recommendation = "DELEGATE"
        rationale = "The task has high implementation or reliability demands; use a human-reviewed handoff rather than unattended automation."
    elif score >= 62:
        recommendation = "AUTOMATE"
        rationale = f"About {benefit_minutes:.0f} minutes per week may be recoverable, with manageable setup and maintenance."
    else:
        recommendation = "SIMPLIFY"
        rationale = "Reduce unnecessary steps first; the current time, cost, or maintenance profile does not justify full automation."
    return {"score": round(score, 1), "recommendation": recommendation, "rationale": rationale}
