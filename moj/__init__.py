from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object("moj.config.Config")
    db.init_app(app)

    from .routes import bp
    app.register_blueprint(bp)

    return app


app = create_app()
