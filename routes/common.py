import math

FREQUENCIES = ("Daily", "Weekly", "Monthly", "Occasional")
STATUSES = ("Planned", "Building", "Testing", "Active", "Paused", "Failed")


def number(form, key, label, minimum=0, maximum=None, integer=False):
    raw = form.get(key, "").strip()
    try:
        value = int(raw) if integer else float(raw)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a valid number.") from None
    if not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number.")
    if value < minimum or (maximum is not None and value > maximum):
        upper = f" and at most {maximum}" if maximum is not None else ""
        raise ValueError(f"{label} must be at least {minimum}{upper}.")
    return value


def required(form, key, label, limit=2000):
    value = form.get(key, "").strip()
    if not value:
        raise ValueError(f"{label} is required.")
    if len(value) > limit:
        raise ValueError(f"{label} must be {limit} characters or fewer.")
    return value


def optional(form, key, label, limit=2000):
    value = form.get(key, "").strip()
    if len(value) > limit:
        raise ValueError(f"{label} must be {limit} characters or fewer.")
    return value
