from moj import db
from moj.models import User, UserAction


def make_users():
    user = User(username="alice", email="alice@a.com", role="user")
    user.set_password("a")
    admin = User(username="admin", email="admin@a.com", role="admin")
    admin.set_password("a")
    return user, admin


def test_admin_can_edit_user_role(client, app):
    with app.app_context():
        user, admin = make_users()
        db.session.add_all([user, admin])
        db.session.commit()
        target_id = user.id

    client.post("/login", data={"username": "admin", "password": "a"})
    resp = client.post(
        f"/admin/edit_user/{target_id}",
        data={"role": "admin", "justification": "Promoting"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Admin Panel" in resp.data

    with app.app_context():
        changed = User.query.get(target_id)
        assert changed.role == "admin"

        # --- verify a log was created ---
        actions = UserAction.query.order_by(UserAction.id.asc()).all()
        assert len(actions) >= 1  # at least one log from this test run

        log = actions[-1]  # most recent action
        assert log is not None
        assert log.action_type == UserAction.ADMIN_EDIT_USER
        assert log.target_type == "User"
        assert log.target_id == target_id
        assert "Promoting" in (log.details or "")


def test_user_cannot_edit_user_role(client, app):
    with app.app_context():
        user, admin = make_users()
        db.session.add_all([user, admin])
        db.session.commit()
        target_id = user.id

    client.post("/login", data={"username": "alice", "password": "a"})
    resp = client.post(
        f"/admin/edit_user/{target_id}",
        data={"role": "admin", "justification": "Nope"},
    )
    assert resp.status_code == 403

    with app.app_context():
        unchanged = User.query.get(target_id)
        assert unchanged.role == "user"
