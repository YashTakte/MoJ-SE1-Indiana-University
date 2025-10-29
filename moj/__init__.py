"""App factory and shared objects for the Ministry of Jokes app."""
from __future__ import annotations
from flask import Flask
try:
    # Optional: only if your project actually uses SQLAlchemy.
    from flask_sqlalchemy import SQLAlchemy
    db = SQLAlchemy()
except Exception:  # pragma: no cover
    db = None  # Allows project to run even if SQLAlchemy isn't configured.
def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    # Example config hook (adapt to your project):
    # app.config.from_object("config.Config")
    if db is not None:
        db.init_app(app)
    from .routes import bp as routes_bp
    app.register_blueprint(routes_bp)
    return app
# Expose an 'app' object so FLASK_APP=moj works out of the box.
app = create_app()
