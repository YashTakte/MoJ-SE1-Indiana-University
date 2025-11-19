from moj import db
from moj.models import User, Joke, UserAction


def _login(client, username, password):
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


def _create_user(username, email, password):
    u = User(username=username, email=email)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    return u


def _create_joke(author, body):
    j = Joke(body=body, author=author)
    db.session.add(j)
    db.session.commit()
    return j


def test_hello_world(client):
    """
    GIVEN a configured test client (from conftest.py)
    WHEN the '/' route is requested (GET)
    THEN check that the response is a 302 (redirect to login)
    """
    resp = client.get("/")
    assert resp.status_code == 302
    assert "login" in resp.location


def test_edit_joke(client, app):
    # Setup: user + login + joke
    with app.app_context():
        u = _create_user("alice", "alice@example.com", "secret123")
        j = _create_joke(u, "old text")
        joke_id = j.id

    _login(client, "alice", "secret123")

    # Act
    resp = client.post(
        f"/edit_joke/{joke_id}",
        data={"body": "new text"},
        follow_redirects=True,
    )
    assert resp.status_code == 200

    # Assert
    with app.app_context():
        refreshed = db.session.get(Joke, joke_id)
        assert refreshed.body == "new text"


def test_cannot_edit_others_joke(client, app):
    # Setup: two users; intruder tries to edit owner's joke
    with app.app_context():
        owner = _create_user("owner", "owner@example.com", "passA123")
        _create_user("intruder", "intruder@example.com", "passB123")
        j = _create_joke(owner, "do not touch")
        joke_id = j.id

    _login(client, "intruder", "passB123")

    # Act (expect 403)
    resp = client.post(
        f"/edit_joke/{joke_id}",
        data={"body": "hacked"},
        follow_redirects=False,  # keep raw 403, no redirect chasing
    )
    assert resp.status_code == 403

    # Assert unchanged
    with app.app_context():
        refreshed = db.session.get(Joke, joke_id)
        assert refreshed.body == "do not touch"


def test_delete_joke(client, app):
    with app.app_context():
        u = _create_user("bob", "bob@example.com", "pw12345")
        j = _create_joke(u, "will be deleted")
        joke_id = j.id

    _login(client, "bob", "pw12345")

    resp = client.post(f"/delete_joke/{joke_id}", follow_redirects=True)
    assert resp.status_code == 200

    with app.app_context():
        assert db.session.get(Joke, joke_id) is None


def test_cannot_delete_others_joke(client, app):
    with app.app_context():
        owner = _create_user("owner2", "owner2@example.com", "pass1")
        _create_user("nope", "nope@example.com", "pass2")
        j = _create_joke(owner, "mine only")
        joke_id = j.id

    _login(client, "nope", "pass2")

    resp = client.post(f"/delete_joke/{joke_id}", follow_redirects=False)
    assert resp.status_code == 403

    with app.app_context():
        assert db.session.get(Joke, joke_id) is not None


def _create_action(user, details):
    a = UserAction(user=user, action_type=UserAction.CREATE_JOKE, details=details)
    db.session.add(a)
    db.session.commit()
    return a


def test_my_activity_page(client, app):
    with app.app_context():
        u1 = _create_user("u1", "u1@example.com", "p1")
        u2 = _create_user("u2", "u2@example.com", "p2")

        _create_action(u1, "u1-1")
        _create_action(u1, "u1-2")
        _create_action(u2, "u2-1")

    _login(client, "u1", "p1")
    resp = client.get("/my_activity")
    assert resp.status_code == 200
    body = resp.data

    # u1’s actions visible
    assert b"u1-1" in body
    assert b"u1-2" in body

    # u2’s action not visible
    assert b"u2-1" not in body
