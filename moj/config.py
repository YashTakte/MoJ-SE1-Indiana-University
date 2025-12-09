# moj/config.py
import os
from dotenv import load_dotenv

load_dotenv()
basedir = os.path.abspath(os.path.dirname(__file__))
# db_path = os.path.join(basedir, "../moj.db")
_default_sqlite_uri = f"sqlite:///{os.path.join(basedir, 'moj.db')}"


class Config:
    DEBUG = True
    TESTING = False
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-me"

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or _default_sqlite_uri
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    AI_SERVICE_URL = os.environ.get('AI_SERVICE_URL')
