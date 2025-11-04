# moj/config.py
import os

basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, "../moj.db")


class Config:
    DEBUG = True
    TESTING = False
    SECRET_KEY = os.environ.get("SECRET_KEY") or "you-will-never-guess-this-secret"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or f"sqlite:///{db_path}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
