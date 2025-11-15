# moj/decorators.py
from functools import wraps
from flask import abort
from flask_login import current_user
from moj.models import Joke
from moj import db


def admin_required(f):
    """
    Decorator to restrict access to admin users.
    Usage: stack AFTER @login_required on admin-only routes.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if getattr(current_user, "role", None) != "admin":
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


# ----- Extra Credit (+2): author_required -----
def author_required(f):
    """
    Decorator to ensure the current_user is the author of the target Joke.
    Assumes the route signature contains joke_id as a kwarg.
    Usage: stack AFTER @login_required on edit/delete joke routes.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        joke_id = kwargs.get("joke_id")
        if joke_id is None:
            abort(400)  # missing id in route
        joke = Joke.query.get(joke_id)
        if joke is None:
            abort(404)
        if joke.author != current_user:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function
