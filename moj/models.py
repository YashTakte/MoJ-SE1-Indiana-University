from moj import db, login
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy.sql import func


# This "user_loader" callback is used to reload the user object
# from the user ID stored in the session.
@login.user_loader
def load_user(id: str):
    return db.session.get(User, int(id))


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)

    # New columns from Lecture 5
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(10), index=True, default="user")

    jokes = db.relationship("Joke", backref="author", lazy="dynamic")

    # New methods from Lecture 5
    def set_password(self, password):
        self.password_hash = generate_password_hash(
            password,
            method="pbkdf2:sha256",
        )

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return "<User {}>".format(self.username)


class Joke(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.String(280), nullable=False)
    timestamp = db.Column(
        db.DateTime,
        index=True,
        default=lambda: datetime.utcnow(),
    )
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    # NEW: AI rating fields (nullable)
    ai_rating = db.Column(db.String(30), nullable=True)
    ai_score = db.Column(db.Integer, nullable=True)

    # Ratings relationship (one-to-many from Joke to Rating)
    ratings = db.relationship("Rating", backref="joke", lazy="dynamic")

    def average_rating(self):
        """Average score rounded to 1 decimal, or 'Not rated' if none."""
        avg = (
            db.session.query(func.avg(Rating.score))
            .filter(Rating.joke_id == self.id)
            .scalar()
        )
        return round(avg, 1) if avg is not None else "Not rated"

    def __repr__(self):
        return "<Joke {}>".format(self.body)


class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    score = db.Column(db.Integer, index=True, nullable=False)
    timestamp = db.Column(
        db.DateTime,
        index=True,
        default=lambda: datetime.utcnow(),
    )
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    joke_id = db.Column(db.Integer, db.ForeignKey("joke.id"))

    def __repr__(self):
        return f"<Rating {self.score} for Joke {self.joke_id} by User {self.user_id}>"


class UserAction(db.Model):
    # --- ACTION TYPE CONSTANTS ---
    LOGIN = "User Login"
    CREATE_JOKE = "Create Joke"
    ADMIN_EDIT_JOKE = "Admin Edit Joke"
    ADMIN_EDIT_USER = "Admin Edit User"
    ADMIN_PRUNE_LOG = "Admin Prune Log"  # for EC1 prune history
    # --- End Constants ---

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(
        db.DateTime,
        index=True,
        default=lambda: datetime.utcnow(),
    )

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    user = db.relationship("User")

    action_type = db.Column(db.String(50), index=True)
    target_type = db.Column(db.String(50))
    target_id = db.Column(db.Integer)
    details = db.Column(db.String(256))

    def __repr__(self):
        uname = self.user.username if self.user else "?"
        return f"<UserAction {uname} {self.action_type}>"
