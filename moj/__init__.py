from flask import Flask
from moj.config import Config
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from flask_cors import CORS

app = Flask(__name__, template_folder='../templates')
app.config.from_object(Config)

CORS(app)

csrf = CSRFProtect(app)

db = SQLAlchemy(app)
migrate = Migrate(app, db)

login = LoginManager(app)
# Because your /login is a plain route (no blueprint):
login.login_view = 'login'

from moj import routes, models, commands, decorators  # keep this last so app/db are defined first
