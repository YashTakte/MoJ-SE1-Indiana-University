import os
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'moj.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
migrate = Migrate(app, db)

from models import User, Joke

@app.route("/")
def hello_world():
    """
    A simple 'Hello World' endpoint to verify the app is running.
    """
    return jsonify({
        "message": "Ministry of Jokes is now open!",
        "version": 0.1
    })

if __name__ == "__main__":
    app.run(debug=True)
