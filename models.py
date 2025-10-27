from app import db
import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    jokes = db.relationship('Joke', backref='author', lazy='dynamic')

    def __repr__(self):
        return f'<User {self.username}>'
