from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from database.db import get_db
from routes.common import STATUSES, number, optional, required

bp = Blueprint("automations", __name__, url_prefix="/automations")


def automation_form(item=None):
    return render_template("automation_form.html", item=item, statuses=STATUSES)


@bp.get("/")
def index():
    items = get_db().execute("SELECT * FROM automations ORDER BY created_at DESC").fetchall()
    return render_template("automations.html", automations=items)


@bp.route("/new", methods=("GET", "POST"))
def create():
    if request.method == "GET":
        return automation_form()
    db = get_db()
    try:
        name = required(request.form, "name", "Automation name", 160)
        description = optional(request.form, "description", "Description")
        status = request.form.get("status", "")
        if status not in STATUSES:
            raise ValueError("Choose a valid status.")
        implementation_date = request.form.get("implementation_date", "").strip() or None
        if implementation_date:
            date.fromisoformat(implementation_date)
        maintenance = number(request.form, "maintenance_minutes", "Maintenance time", 0, 100000)
        estimated = number(request.form, "estimated_savings_minutes", "Estimated weekly savings", 0, 100000)
        actual = number(request.form, "actual_savings_minutes", "Measured savings", 0, 100000)
        errors = optional(request.form, "errors", "Errors")
    except ValueError as error:
        flash(str(error), "error")
        return automation_form()
    db.execute(
        """INSERT INTO automations (name, description, status, implementation_date,
        maintenance_minutes, errors, estimated_savings_minutes, actual_savings_minutes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, description, status, implementation_date, maintenance, errors, estimated, actual),
    )
    db.commit()
    flash("Automation record created.", "success")
    return redirect(url_for("automations.index"))


@bp.route("/<int:automation_id>/edit", methods=("GET", "POST"))
def edit(automation_id):
    db = get_db()
    item = db.execute("SELECT * FROM automations WHERE id=?", (automation_id,)).fetchone()
    if not item:
        return "Automation not found", 404
    if request.method == "GET":
        return automation_form(item)
    try:
        name = required(request.form, "name", "Automation name", 160)
        description = optional(request.form, "description", "Description")
        status = request.form.get("status", "")
        if status not in STATUSES:
            raise ValueError("Choose a valid status.")
        implementation_date = request.form.get("implementation_date", "").strip() or None
        if implementation_date:
            date.fromisoformat(implementation_date)
        maintenance = number(request.form, "maintenance_minutes", "Maintenance time", 0, 100000)
        estimated = number(request.form, "estimated_savings_minutes", "Estimated weekly savings", 0, 100000)
        actual = number(request.form, "actual_savings_minutes", "Measured savings", 0, 100000)
        errors = optional(request.form, "errors", "Errors")
    except ValueError as error:
        flash(str(error), "error")
        return automation_form({**dict(item), **request.form})
    db.execute(
        """UPDATE automations SET name=?, description=?, status=?, implementation_date=?,
        maintenance_minutes=?, errors=?, estimated_savings_minutes=?, actual_savings_minutes=?,
        is_demo=0 WHERE id=?""",
        (name, description, status, implementation_date, maintenance, errors, estimated, actual, automation_id),
    )
    db.commit()
    flash("Automation record updated.", "success")
    return redirect(url_for("automations.index"))


@bp.post("/<int:automation_id>/delete")
def delete(automation_id):
    db = get_db()
    db.execute("DELETE FROM automations WHERE id=?", (automation_id,))
    db.commit()
    flash("Automation record removed.", "success")
    return redirect(url_for("automations.index"))
