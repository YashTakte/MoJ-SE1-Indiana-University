# tests/test_auth.py
from moj.models import User, UserAction
from moj import db


def test_register_new_user(client):
    response = client.post(
        '/register',
        data={
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'password123',
            'password2': 'password123',
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b'Sign In' in response.data
    assert b'Congratulations' in response.data

    user = User.query.filter_by(username='newuser').first()
    assert user is not None
    assert user.email == 'new@example.com'
    assert user.check_password('password123')
    assert not user.check_password('wrongpassword')


def test_login_and_logout_user(client, app):
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('testpassword')
        db.session.add(user)
        db.session.commit()

    response = client.post(
        '/login',
        data={'username': 'testuser', 'password': 'testpassword'},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b'Home' in response.data
    assert b'Sign In' not in response.data
    assert b'Logout' in response.data

    response = client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'Sign In' in response.data
    assert b'Logout' not in response.data


def test_change_password(client, app):
    # Create user
    with app.app_context():
        u = User(username='changepw', email='changepw@example.com')
        u.set_password('oldpass123')
        db.session.add(u)
        db.session.commit()

    # Login with old password
    resp = client.post(
        '/login',
        data={'username': 'changepw', 'password': 'oldpass123'},
        follow_redirects=True,
    )
    assert resp.status_code == 200

    # Change to strong new password
    resp = client.post(
        '/change_password',
        data={
            'old_password': 'oldpass123',
            'new_password': 'VeryStrongPass123!',
            'new_password2': 'VeryStrongPass123!',
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200

    # Logout
    client.get('/logout', follow_redirects=True)

    # Login with NEW password works
    resp = client.post(
        '/login',
        data={'username': 'changepw', 'password': 'VeryStrongPass123!'},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b'Home' in resp.data

    # Login with OLD password fails
    client.get('/logout', follow_redirects=True)
    resp = client.post(
        '/login',
        data={'username': 'changepw', 'password': 'oldpass123'},
        follow_redirects=True,
    )
    assert b'Invalid username or password' in resp.data


def test_change_password_rejects_weak_password(client, app):
    with app.app_context():
        u = User(username='weak', email='weak@example.com')
        u.set_password('OldPassword123!')
        db.session.add(u)
        db.session.commit()

    client.post(
        '/login',
        data={'username': 'weak', 'password': 'OldPassword123!'},
        follow_redirects=True,
    )

    resp = client.post(
        '/change_password',
        data={
            'old_password': 'OldPassword123!',
            'new_password': 'short',
            'new_password2': 'short',
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b'Password must be at least 15 characters long' in resp.data


def test_login_creates_log_entry(client, app):
    with app.app_context():
        u = User(username='logintest', email='logintest@example.com')
        u.set_password('pw123')
        db.session.add(u)
        db.session.commit()
        uid = u.id

    resp = client.post(
        '/login',
        data={'username': 'logintest', 'password': 'pw123'},
        follow_redirects=True,
    )
    assert resp.status_code == 200

    with app.app_context():
        log = UserAction.query.order_by(UserAction.id.desc()).first()
        assert log is not None
        assert log.action_type == UserAction.LOGIN
        assert log.user_id == uid
        assert log.user.username == 'logintest'
