# moj/routes.py
from flask import render_template, redirect, url_for, request, flash, make_response, jsonify
from flask_login import login_user, logout_user, current_user, login_required

from moj import app, db
from moj.decorators import admin_required, author_required
from moj.models import User, Joke, Rating, UserAction
from moj.forms import (
    LoginForm,
    RegistrationForm,
    ChangePasswordForm,
    JokeForm,
    AdminJokeForm,
    AdminUserForm,
    RatingForm,
    PruneHistoryForm,
)

import csv
import io
import requests


@app.route("/")
@app.route("/index")
@login_required
def index():
    """Renders the main index.html page with a feed of jokes."""
    jokes_list = Joke.query.order_by(Joke.timestamp.desc()).all()
    return render_template("index.html", title="Home", jokes=jokes_list)


@app.route("/api/jokes", methods=["GET"])
def api_jokes():
    """Return all jokes as JSON for the frontend API."""
    jokes = Joke.query.order_by(Joke.timestamp.desc()).all()

    jokes_list = []
    for joke in jokes:
        jokes_list.append(
            {
                "id": joke.id,
                "body": joke.body,
                "timestamp": joke.timestamp.isoformat()
                if joke.timestamp
                else None,
                "author_username": joke.author.username if joke.author else None,
                "ai_rating": getattr(joke, "ai_rating", None),
                "ai_score": getattr(joke, "ai_score", None),
                # Only expose what we actually want the frontend to see
            }
        )

    return jsonify({"jokes": jokes_list, "count": len(jokes_list)})


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash("Invalid username or password")
            return redirect(url_for("login"))

        login_user(user, remember=form.remember_me.data)

        # --- A14: Log successful login ---
        db.session.add(UserAction(
            user=user,
            action_type=UserAction.LOGIN
        ))
        db.session.commit()
        # ---------------------------------

        return redirect(url_for("index"))
    return render_template("login.html", title="Sign In", form=form)


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Congratulations, you are now a registered user!")
        return redirect(url_for("login"))
    return render_template("register.html", title="Register", form=form)


@app.route("/change_password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.old_password.data):
            flash("Current password is incorrect.")
            return redirect(url_for("change_password"))

        current_user.set_password(form.new_password.data)
        db.session.commit()
        flash("Your password has been updated.")
        return redirect(url_for("index"))
    return render_template("change_password.html", title="Change Password", form=form)


@app.route("/submit_joke", methods=["GET", "POST"])
@login_required
def submit_joke():
    form = JokeForm()
    if form.validate_on_submit():
        joke_text = form.body.data

        # 1. Initialize AI fields with safe defaults
        ai_rating = None
        ai_score = None

        # 2. Call the AI Service (defensive: don't crash if AI is down)
        ai_url = app.config.get("AI_SERVICE_URL")
        if ai_url:
            try:
                response = requests.post(
                    f"{ai_url}/rate_joke",
                    json={"joke_text": joke_text},
                    timeout=2,
                )
                if response.ok:
                    data = response.json()  # expects keys: score, rating, analysis
                    ai_score = data.get("score")
                    ai_rating = data.get("rating")

                    # Flash what the AI decided
                    flash(
                        f"AI Analysis: Rating={ai_rating}, Score={ai_score}",
                        "info",
                    )
                else:
                    flash("AI service returned an error.", "warning")
            except requests.exceptions.RequestException:
                flash("AI service is unavailable right now.", "warning")

        # 3. Save the joke INCLUDING the AI fields (can still be None)
        joke = Joke(
            body=joke_text,
            author=current_user,
            ai_rating=ai_rating,
            ai_score=ai_score,
        )
        db.session.add(joke)
        db.session.commit()

        # 4. Log joke creation (A14)
        db.session.add(
            UserAction(
                user=current_user,
                action_type=UserAction.CREATE_JOKE,
                target_type="Joke",
                target_id=joke.id,
                details=(joke.body[:60] + "…") if len(joke.body) > 60 else joke.body,
            )
        )
        db.session.commit()

        flash("Your joke has been submitted!")
        return redirect(url_for("index"))

    return render_template("submit_joke.html", title="Submit Joke", form=form)


@app.route("/profile/<username>")
@login_required
def profile(username):
    """Shows a user's profile page, complete with their jokes."""
    user = User.query.filter_by(username=username).first_or_404()
    jokes = Joke.query.filter_by(author=user).order_by(Joke.timestamp.desc()).all()
    return render_template("profile.html", user=user, jokes=jokes)


@app.route("/logout")
@login_required
def logout():
    """Logs the current user out and sends them to the login page."""
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for("login"))


@app.route("/edit_joke/<int:joke_id>", methods=["GET", "POST"])
@login_required
@author_required
def edit_joke(joke_id):
    joke = Joke.query.get_or_404(joke_id)
    form = JokeForm()
    if form.validate_on_submit():
        joke.body = form.body.data
        db.session.commit()
        flash("Your joke has been updated!")
        return redirect(url_for("profile", username=current_user.username))

    if request.method == "GET":
        form.body.data = joke.body

    return render_template("edit_joke.html", title="Edit Joke", form=form, joke=joke)


@app.route("/delete_joke/<int:joke_id>", methods=["POST"])
@login_required
@author_required
def delete_joke(joke_id):
    joke = Joke.query.get_or_404(joke_id)
    db.session.delete(joke)
    db.session.commit()
    flash("Joke deleted.")
    return redirect(url_for("profile", username=current_user.username))


@app.route("/staff_lounge")
@login_required
def staff_lounge():
    # You can swap to render_template('staff_lounge.html') later
    return "Staff Lounge (Coming Soon!)"


@app.route("/admin_panel")
@login_required
@admin_required
def admin_panel():
    # Keep users/jokes lists if you like them on the page
    users = User.query.order_by(User.username).all()
    jokes = Joke.query.order_by(Joke.timestamp.desc()).all()

    # New: audit log rows (only relevant admin actions)
    admin_types = [
        UserAction.ADMIN_EDIT_JOKE,
        UserAction.ADMIN_EDIT_USER,
        UserAction.ADMIN_PRUNE_LOG,  # include prune history logs
    ]
    actions = (UserAction.query
               .filter(UserAction.action_type.in_(admin_types))
               .order_by(UserAction.timestamp.desc())
               .all())

    return render_template(
        "admin_panel.html",
        title="Admin Panel",
        users=users,
        jokes=jokes,
        actions=actions,
    )


@app.route("/admin/edit_joke/<int:joke_id>", methods=["GET", "POST"])
@login_required
@admin_required
def admin_edit_joke(joke_id):
    joke = Joke.query.get_or_404(joke_id)
    form = AdminJokeForm()

    if form.validate_on_submit():
        # Perform edit
        joke.body = form.body.data

        # Connect the wire: log it with justification
        db.session.add(UserAction(
            user=current_user,
            action_type=UserAction.ADMIN_EDIT_JOKE,
            target_type="Joke",
            target_id=joke.id,
            details=form.justification.data
        ))

        db.session.commit()
        flash("Admin edit successful. Action logged.")
        return redirect(url_for("admin_panel"))

    if request.method == "GET":
        form.body.data = joke.body

    return render_template(
        "admin_edit_joke.html",
        title="Admin Edit Joke",
        form=form,
        joke=joke,
    )


@app.route("/admin/edit_user/<int:user_id>", methods=["GET", "POST"])
@login_required
@admin_required
def admin_edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = AdminUserForm()

    if form.validate_on_submit():
        role_changed = (user.role != form.role.data)
        if role_changed:
            user.role = form.role.data

        # --- A14: Log admin user edit ---
        db.session.add(UserAction(
            user=current_user,
            action_type=UserAction.ADMIN_EDIT_USER,
            target_type="User",
            target_id=user.id,
            details=form.justification.data
        ))
        # --------------------------------------------------------

        db.session.commit()
        flash("User updated successfully.")
        return redirect(url_for("admin_panel"))

    if request.method == "GET":
        form.role.data = user.role

    return render_template(
        "admin_edit_user.html",
        title=f"Admin: Edit User {user.username}",
        form=form,
        user=user,
    )


@app.route("/admin/delete_joke/<int:joke_id>", methods=["POST"])
@login_required
@admin_required
def admin_delete_joke(joke_id):
    joke = Joke.query.get_or_404(joke_id)
    justification = (request.form.get("justification") or "").strip()

    if not justification:
        flash("Justification is required to delete a joke.", "error")
        return redirect(url_for("admin_edit_joke", joke_id=joke.id))

    # TODO: persist an audit record later
    app.logger.info(
        "ADMIN DELETE: by=%s joke_id=%s justification=%s",
        current_user.username, joke.id, justification
    )

    db.session.delete(joke)
    db.session.commit()
    flash("Joke deleted by admin.")
    return redirect(url_for("admin_panel"))


@app.route("/rate_joke/<int:joke_id>", methods=["GET", "POST"])
@login_required
def rate_joke(joke_id):
    joke = Joke.query.get_or_404(joke_id)
    form = RatingForm()

    # --- Business rules ---
    if joke.author == current_user:
        flash("You cannot rate your own joke.", "error")
        return redirect(url_for("index"))

    existing = Rating.query.filter_by(
        user_id=current_user.id, joke_id=joke.id
    ).first()
    if existing:
        flash("You have already rated this joke.", "info")
        return redirect(url_for("index"))
    # ----------------------

    if form.validate_on_submit():
        r = Rating(score=form.score.data,
                   user_id=current_user.id,
                   joke_id=joke.id)
        db.session.add(r)
        db.session.commit()
        flash("Your rating has been submitted!", "success")
        return redirect(url_for("index"))

    return render_template(
        "rate_joke.html",
        title="Rate Joke",
        form=form,
        joke=joke
    )


@app.route("/my_activity")
@login_required
def my_activity():
    actions = (UserAction.query
               .filter_by(user=current_user)
               .order_by(UserAction.timestamp.desc())
               .all())
    return render_template("my_activity.html", title="My Activity", actions=actions)


# -----------------------------
# EC1: Prune History (Admin)
# -----------------------------
@app.route("/admin/prune_history", methods=["GET", "POST"])
@login_required
@admin_required
def prune_history():
    form = PruneHistoryForm()
    if form.validate_on_submit():
        cutoff = form.date.data  # DateField
        # delete logs older than cutoff
        query = UserAction.query.filter(UserAction.timestamp < cutoff)
        deleted_count = query.count()
        query.delete(synchronize_session=False)
        db.session.commit()

        # log the prune operation itself
        prune_action = UserAction(
            user=current_user,
            action_type=UserAction.ADMIN_PRUNE_LOG,
            details=(
                f"Pruned {deleted_count} logs before {cutoff} | "
                f"Justification: {form.justification.data}"
            ),
        )
        db.session.add(prune_action)
        db.session.commit()

        flash("History pruned.", "success")
        return redirect(url_for("admin_panel"))

    return render_template("prune_history.html", title="Prune History", form=form)


# -----------------------------
# EC2: CSV Export Logs (Admin)
# -----------------------------
@app.route("/admin/export_logs")
@login_required
@admin_required
def export_logs():
    actions = UserAction.query.order_by(UserAction.timestamp.asc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Timestamp", "User", "Action Type", "Details"])

    for a in actions:
        if a.timestamp is not None:
            ts = a.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        else:
            ts = ""
        writer.writerow([
            ts,
            a.user.username if a.user else "",
            a.action_type,
            a.details or "",
        ])

    response = make_response(output.getvalue())
    response.headers["Content-Type"] = "text/csv"
    response.headers["Content-Disposition"] = "attachment; filename=moj_logs.csv"
    return response
