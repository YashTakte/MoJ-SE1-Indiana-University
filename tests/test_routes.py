def test_hello_world(client):
    """
    GIVEN a configured test client (from conftest.py)
    WHEN the '/' route is requested (GET)
    THEN check that the response is a 302 (redirect)
    """
    # The index route is now protected by @login_required
    # An unauthenticated client should be redirected.
    response = client.get('/')
    assert response.status_code == 302
    assert 'login' in response.location  # Check that it redirects to login


def test_edit_joke(client, app):
    # Setup: create user + login + create joke
    with app.app_context():
        from moj import db
        from moj.models import User, Joke

        u = User(username='alice', email='alice@example.com')
        u.set_password('secret123')
        db.session.add(u)
        db.session.commit()

    client.post('/login', data={'username': 'alice', 'password': 'secret123'}, follow_redirects=True)

    with app.app_context():
        from moj import db
        from moj.models import User, Joke
        alice = User.query.filter_by(username='alice').first()
        j = Joke(body='old text', author=alice)
        db.session.add(j)
        db.session.commit()
        joke_id = j.id

    # Action: POST new body to edit route
    resp = client.post(f'/edit_joke/{joke_id}',
                       data={'body': 'new text'},
                       follow_redirects=True)
    assert resp.status_code == 200

    # Assert: updated in DB
    with app.app_context():
        from moj.models import Joke
        j2 = Joke.query.get(joke_id)
        assert j2.body == 'new text'


def test_cannot_edit_others_joke(client, app):
    # Setup: two users and a joke owned by user_a
    with app.app_context():
        from moj import db
        from moj.models import User, Joke

        user_a = User(username='owner', email='owner@example.com')
        user_a.set_password('passA123')
        user_b = User(username='intruder', email='intruder@example.com')
        user_b.set_password('passB123')
        db.session.add_all([user_a, user_b])
        db.session.commit()

        j = Joke(body='do not touch', author=user_a)
        db.session.add(j)
        db.session.commit()
        joke_id = j.id

    # Login as user_b
    client.post('/login', data={'username': 'intruder', 'password': 'passB123'}, follow_redirects=True)

    # Attempt to edit user_a's joke
    resp = client.post(f'/edit_joke/{joke_id}', data={'body': 'hacked'}, follow_redirects=True)

    # Assert: forbidden and not changed
    assert resp.status_code == 403

    with app.app_context():
        from moj.models import Joke
        j2 = Joke.query.get(joke_id)
        assert j2.body == 'do not touch'


def test_delete_joke(client, app):
    with app.app_context():
        from moj import db
        from moj.models import User, Joke
        u = User(username='bob', email='bob@example.com')
        u.set_password('pw12345')
        db.session.add(u)
        db.session.commit()

    client.post('/login', data={'username': 'bob', 'password': 'pw12345'}, follow_redirects=True)

    with app.app_context():
        from moj.models import User, Joke
        bob = User.query.filter_by(username='bob').first()
        j = Joke(body='will be deleted', author=bob)
        db.session.add(j)
        db.session.commit()
        joke_id = j.id

    resp = client.post(f'/delete_joke/{joke_id}', follow_redirects=True)
    assert resp.status_code == 200

    with app.app_context():
        from moj.models import Joke
        assert Joke.query.get(joke_id) is None


def test_cannot_delete_others_joke(client, app):
    with app.app_context():
        from moj import db
        from moj.models import User, Joke
        u1 = User(username='owner2', email='owner2@example.com')
        u1.set_password('pass1')
        u2 = User(username='nope', email='nope@example.com')
        u2.set_password('pass2')
        db.session.add_all([u1, u2])
        db.session.commit()
        j = Joke(body='mine only', author=u1)
        db.session.add(j)
        db.session.commit()
        joke_id = j.id

    client.post('/login', data={'username': 'nope', 'password': 'pass2'}, follow_redirects=True)

    resp = client.post(f'/delete_joke/{joke_id}', follow_redirects=True)
    assert resp.status_code == 403

    with app.app_context():
        from moj.models import Joke
        assert Joke.query.get(joke_id) is not None
