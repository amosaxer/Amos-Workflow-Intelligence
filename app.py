import hmac
import secrets

import click
from flask import Flask, abort, flash, render_template, request, session

from config import Config
from database.db import close_db, init_db


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    app.teardown_appcontext(close_db)

    from routes.automations import bp as automations_bp
    from routes.dashboard import bp as dashboard_bp
    from routes.reports import bp as reports_bp
    from routes.settings import bp as settings_bp
    from routes.tasks import bp as tasks_bp
    from routes.workflows import bp as workflows_bp
    for blueprint in (dashboard_bp, tasks_bp, workflows_bp, automations_bp, reports_bp, settings_bp):
        app.register_blueprint(blueprint)

    @app.before_request
    def protect_forms():
        if request.method == "POST" and not app.config.get("TESTING"):
            expected = session.get("_csrf_token", "")
            supplied = request.form.get("_csrf_token", "")
            if not expected or not hmac.compare_digest(expected, supplied):
                abort(400, description="Form security token is missing or invalid. Reload the page and try again.")

    @app.context_processor
    def inject_template_values():
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_urlsafe(32)
        return {"csrf_token": session["_csrf_token"]}

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Content-Security-Policy",
                                    "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                                    "font-src 'self'; script-src 'self' https://cdn.jsdelivr.net; "
                                    "img-src 'self' data:; base-uri 'self'; form-action 'self'; frame-ancestors 'self'")
        return response

    @app.errorhandler(413)
    def too_large(_error):
        return render_template("error.html", code=413, message="The submitted content is too large."), 413

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("error.html", code=400, message=getattr(error, "description", "Invalid request.")), 400

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        click.echo("Database initialized.")

    with app.app_context():
        init_db()
    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
