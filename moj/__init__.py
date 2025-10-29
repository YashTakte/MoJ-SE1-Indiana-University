"""App factory and shared objects for the Ministry of Jokes app."""
from __future__ import annotations
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
db = SQLAlchemy()
def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    # If you use configuration class:
    try:
        from moj.config import Config  # local import avoids circulars
        app.config.from_object(Config)
    except Exception:
        pass  # ok if you haven't set up Config yet
    db.init_app(app)
    Migrate(app, db)
    from .routes import bp as routes_bp
    app.register_blueprint(routes_bp)
    return app
# Expose `app` for FLASK_APP=moj
app = create_app()
