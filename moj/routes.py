from moj import app
from flask import render_template, redirect, url_for, request, abort
from flask_login import login_user, logout_user, current_user, login_required
from moj.models import User, Joke


@app.route('/')
@app.route('/index')
@login_required  # <-- Note: The index is now protected
def index():
    """The main 'Hello World' route."""
    return "Ministry of Jokes is now serioulsy open! Seriuosly."


@app.route('/login')
def login():
    """
    This is the "hardcoded" placeholder from the lecture.
    Your team will REPLACE this in the ICE.
    """
    # TODO: Build a real login form!

    # 1. Get the one user from our DB (we'll assume it's user 1)
    user = User.query.get(1)

    # 2. "Log them in" using flask-login
    login_user(user)

    # 3. Send them to the index page
    return redirect(url_for('index'))


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))  # Send them to login page


@app.route('/staff_lounge')
@login_required  # This is the AuthN (authentication) check
def staff_lounge():
    return "Welcome to the staff lounge, {}!".format(current_user.username)


@app.route('/admin_panel')
@login_required  # 1. They must be logged in...
def admin_panel():
    # 2. ...and they MUST be an admin! (AuthZ)
    if current_user.role != 'admin':
        abort(403)  # "Forbidden" error

    return "Welcome to the ADMIN PANEL, {}.".format(current_user.username)
