from moj.models import User
from moj import db


def test_register_new_user(client):
    """
    GIVEN a client and a new user's details
    WHEN the '/register' route is posted to (POST)
    THEN the user is created and redirected to the login page.
    """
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
    """
    GIVEN a client and a test user
    WHEN the '/login' and '/logout' routes are used
    THEN the user session is managed correctly.
    """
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
    with app.app_context():
        u = User(username='changepw', email='changepw@example.com')
        u.set_password('oldpass123')
        db.session.add(u)
        db.session.commit()

    resp = client.post(
        '/login',
        data={'username': 'changepw', 'password': 'oldpass123'},
        follow_redirects=True,
    )
    assert resp.status_code == 200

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

    client.get('/logout', follow_redirects=True)

    resp = client.post(
        '/login',
        data={'username': 'changepw', 'password': 'VeryStrongPass123!'},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b'Home' in resp.data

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
