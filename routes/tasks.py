from flask import Blueprint, flash, redirect, render_template, request, url_for

from database.db import get_db
from engine.time_calculator import weekly_minutes
from routes.common import FREQUENCIES, number, optional, required

bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def task_values(form):
    title = required(form, "title", "Task name", 160)
    description = optional(form, "description", "Description")
    try:
        category_id = int(form.get("category_id", ""))
    except ValueError:
        raise ValueError("Choose a valid category.") from None
    frequency = form.get("frequency", "")
    if frequency not in FREQUENCIES:
        raise ValueError("Choose a valid frequency.")
    return (title, description, category_id, frequency,
            number(form, "duration_minutes", "Average duration", 0, 100000),
            number(form, "frustration", "Frustration", 1, 5, True),
            number(form, "difficulty", "Difficulty", 1, 5, True),
            number(form, "monthly_cost", "Monthly cost", 0, 10000000),
            number(form, "reliability", "Reliability requirement", 1, 5, True),
            number(form, "maintenance_minutes", "Expected maintenance", 0, 100000))


def render_form(task=None):
    db = get_db()
    return render_template("task_form.html", task=task,
                           categories=db.execute("SELECT * FROM categories ORDER BY name").fetchall(),
                           frequencies=FREQUENCIES)


@bp.get("/")
def index():
    db = get_db()
    tasks = db.execute(
        """SELECT t.*, c.name AS category FROM tasks t JOIN categories c ON c.id=t.category_id
        ORDER BY t.updated_at DESC"""
    ).fetchall()
    rows = []
    for task in tasks:
        row = dict(task)
        row["weekly_minutes"] = weekly_minutes(task["duration_minutes"], task["frequency"])
        rows.append(row)
    return render_template("tasks.html", tasks=rows)


@bp.route("/new", methods=("GET", "POST"))
def create():
    if request.method == "GET":
        return render_form()
    db = get_db()
    try:
        values = task_values(request.form)
        if not db.execute("SELECT 1 FROM categories WHERE id=?", (values[2],)).fetchone():
            raise ValueError("Choose an existing category.")
        db.execute(
            """INSERT INTO tasks (title, description, category_id, frequency, duration_minutes,
            frustration, difficulty, monthly_cost, reliability, maintenance_minutes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", values)
        db.commit()
        flash("Task created.", "success")
        return redirect(url_for("tasks.index"))
    except ValueError as error:
        flash(str(error), "error")
        return render_form()


@bp.route("/<int:task_id>/edit", methods=("GET", "POST"))
def edit(task_id):
    db = get_db()
    task = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    if not task:
        return "Task not found", 404
    if request.method == "GET":
        return render_form(task)
    try:
        values = task_values(request.form)
        if not db.execute("SELECT 1 FROM categories WHERE id=?", (values[2],)).fetchone():
            raise ValueError("Choose an existing category.")
        db.execute(
            """UPDATE tasks SET title=?, description=?, category_id=?, frequency=?, duration_minutes=?,
            frustration=?, difficulty=?, monthly_cost=?, reliability=?, maintenance_minutes=?,
            is_demo=0, updated_at=CURRENT_TIMESTAMP WHERE id=?""", (*values, task_id))
        db.commit()
        flash("Task updated.", "success")
        return redirect(url_for("tasks.index"))
    except ValueError as error:
        flash(str(error), "error")
        return render_form({**dict(task), **dict(zip(
            ("title", "description", "category_id", "frequency", "duration_minutes", "frustration",
             "difficulty", "monthly_cost", "reliability", "maintenance_minutes"), values if "values" in locals() else ()))})


@bp.post("/<int:task_id>/delete")
def delete(task_id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    db.commit()
    flash("Task removed.", "success")
    return redirect(url_for("tasks.index"))
