import os

basedir = os.path.abspath(os.path.dirname(__file__))


# keep long strings short by precomputing once
DEFAULT_DB_URI = f"sqlite:///{os.path.join(basedir, 'app.db')}"


class Config:
    DEBUG = True
    TESTING = False
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or DEFAULT_DB_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False
