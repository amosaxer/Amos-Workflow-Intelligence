import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, url_for

from database.db import get_db
from engine.analyzer import DEFAULT_WEIGHTS
from routes.common import number, required

bp = Blueprint("settings", __name__, url_prefix="/settings")


@bp.get("/")
def index():
    db = get_db()
    weights = {}
    for row in db.execute("SELECT key, value FROM user_preferences WHERE key LIKE 'weight_%'"):
        weights[row["key"].replace("weight_", "")] = float(row["value"])
    for key, value in DEFAULT_WEIGHTS.items():
        weights.setdefault(key, value)
    categories = db.execute("SELECT * FROM categories ORDER BY name").fetchall()
    return render_template("settings.html", weights=weights, categories=categories)


@bp.post("/weights")
def save_weights():
    db = get_db()
    try:
        values = {key: number(request.form, f"weight_{key}", f"{key.title()} weight", 0, 1)
                  for key in DEFAULT_WEIGHTS}
        if sum(values.values()) <= 0:
            raise ValueError("At least one scoring weight must be greater than zero.")
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("settings.index"))
    for key, value in values.items():
        db.execute("INSERT OR REPLACE INTO user_preferences (key, value) VALUES (?, ?)",
                   (f"weight_{key}", str(value)))
    db.commit()
    flash("Scoring weights updated.", "success")
    return redirect(url_for("settings.index"))


@bp.post("/categories")
def add_category():
    db = get_db()
    try:
        name = required(request.form, "name", "Category name", 80)
        color = request.form.get("color", "#9b7bff")
        if not (len(color) == 7 and color.startswith("#") and all(c in "0123456789abcdefABCDEF" for c in color[1:])):
            raise ValueError("Choose a valid category color.")
        db.execute("INSERT INTO categories (name, color) VALUES (?, ?)", (name, color))
        db.commit()
        flash("Category added.", "success")
    except ValueError as error:
        flash(str(error), "error")
    except sqlite3.IntegrityError as error:
        if "UNIQUE" in str(error):
            flash("That category already exists.", "error")
        else:
            raise
    return redirect(url_for("settings.index"))


@bp.post("/categories/<int:category_id>/edit")
def edit_category(category_id):
    db = get_db()
    try:
        name = required(request.form, "name", "Category name", 80)
        color = request.form.get("color", "")
        if not (len(color) == 7 and color.startswith("#") and all(c in "0123456789abcdefABCDEF" for c in color[1:])):
            raise ValueError("Choose a valid category color.")
        cursor = db.execute(
            "UPDATE categories SET name=?, color=?, is_demo=0 WHERE id=?",
            (name, color, category_id),
        )
        if cursor.rowcount == 0:
            flash("Category not found.", "error")
        else:
            db.commit()
            flash("Category updated.", "success")
    except ValueError as error:
        flash(str(error), "error")
    except sqlite3.IntegrityError as error:
        if "UNIQUE" in str(error):
            flash("That category name already exists.", "error")
        else:
            raise
    return redirect(url_for("settings.index"))


@bp.post("/categories/<int:category_id>/delete")
def delete_category(category_id):
    db = get_db()
    try:
        db.execute("DELETE FROM categories WHERE id=?", (category_id,))
        db.commit()
        flash("Category removed.", "success")
    except sqlite3.IntegrityError as error:
        db.rollback()
        if "FOREIGN KEY" in str(error):
            flash("This category still has tasks. Move or remove those tasks first.", "error")
        else:
            raise
    return redirect(url_for("settings.index"))
