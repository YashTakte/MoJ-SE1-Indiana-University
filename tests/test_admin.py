from datetime import datetime, date  # for EC1 timestamps

from moj import db
from moj.models import User, Joke, UserAction


# Helper function to create users in the DB
def make_users():
    user = User(username='testuser', email='user@a.com', role='user')
    user.set_password('a')
    admin = User(username='admin', email='admin@a.com', role='admin')
    admin.set_password('a')
    return user, admin


def test_admin_can_access_panel(client, app):
    """GIVEN a logged-in Admin,
    WHEN they GET /admin_panel,
    THEN they see the panel.
    """
    with app.app_context():
        user, admin = make_users()
        db.session.add_all([user, admin])
        db.session.commit()
    client.post('/login', data={'username': 'admin', 'password': 'a'})
    response = client.get('/admin_panel')
    assert response.status_code == 200
    assert b'Admin Panel' in response.data


def test_user_cannot_access_panel(client, app):
    """GIVEN a logged-in User,
    WHEN they GET /admin_panel,
    THEN they get a 403.
    """
    with app.app_context():
        user, admin = make_users()
        db.session.add_all([user, admin])
        db.session.commit()
    client.post('/login', data={'username': 'testuser', 'password': 'a'})
    response = client.get('/admin_panel')
    assert response.status_code == 403


def test_admin_can_edit_joke_route(client, app):
    """GIVEN a logged-in Admin,
    WHEN they POST to /admin/edit_joke,
    THEN the joke changes AND a log row is created.
    """
    with app.app_context():
        user, admin = make_users()
        joke = Joke(body="Original joke", author=user)
        db.session.add_all([user, admin, joke])
        db.session.commit()
        joke_id = joke.id

    client.post('/login', data={'username': 'admin', 'password': 'a'})
    response = client.post(
        f'/admin/edit_joke/{joke_id}',
        data={'body': 'Edited by admin', 'justification': 'Testing admin powers'},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b'Admin Panel' in response.data

    # Verify DB changes
    with app.app_context():
        joke = Joke.query.get_or_404(joke_id)
        assert joke.body == 'Edited by admin'

        log = (UserAction.query
               .filter_by(action_type=UserAction.ADMIN_EDIT_JOKE)
               .order_by(UserAction.timestamp.desc())
               .first())
        assert log is not None
        assert log.action_type == UserAction.ADMIN_EDIT_JOKE
        assert log.target_type == "Joke"
        assert log.target_id == joke_id
        assert "Testing admin powers" in (log.details or "")


def test_user_cannot_use_admin_edit_route(client, app):
    """GIVEN a logged-in User,
    WHEN they POST to /admin/edit_joke,
    THEN they get a 403.
    """
    with app.app_context():
        user, admin = make_users()
        joke = Joke(body="Original joke", author=user)
        db.session.add_all([user, admin, joke])
        db.session.commit()
        joke_id = joke.id

    client.post('/login', data={'username': 'testuser', 'password': 'a'})
    response = client.post(
        f'/admin/edit_joke/{joke_id}',
        data={'body': 'Edited by user', 'justification': 'Hacking'},
    )
    assert response.status_code == 403

    # query db for new values
    with app.app_context():
        joke = Joke.query.get_or_404(joke_id)
    assert joke.body == 'Original joke'


# -------------------------------------------------
# EC1: Prune History
# -------------------------------------------------
def test_prune_history(client, app):
    """GIVEN an admin and 3 old logs + 2 recent logs,
    WHEN they POST to /admin/prune_history with cutoff 2025-01-01,
    THEN 3 old logs are deleted, 2 recent logs remain,
         plus the login log and the prune log.
    """
    with app.app_context():
        user, admin = make_users()
        db.session.add_all([user, admin])
        db.session.commit()

        # Create 3 logs before 2025-01-01 (naive datetimes)
        old_logs = [
            UserAction(
                user=admin,
                action_type=UserAction.CREATE_JOKE,
                timestamp=datetime(2024, 1, 1),
                details="old-1",
            ),
            UserAction(
                user=admin,
                action_type=UserAction.CREATE_JOKE,
                timestamp=datetime(2024, 6, 1),
                details="old-2",
            ),
            UserAction(
                user=admin,
                action_type=UserAction.CREATE_JOKE,
                timestamp=datetime(2024, 12, 31),
                details="old-3",
            ),
        ]

        # Create 2 logs on/after 2025-01-02 (naive datetimes)
        new_logs = [
            UserAction(
                user=admin,
                action_type=UserAction.CREATE_JOKE,
                timestamp=datetime(2025, 1, 2),
                details="new-1",
            ),
            UserAction(
                user=admin,
                action_type=UserAction.CREATE_JOKE,
                timestamp=datetime(2025, 2, 1),
                details="new-2",
            ),
        ]

        db.session.add_all(old_logs + new_logs)
        db.session.commit()

    # Login as admin (creates a LOGIN log)
    client.post('/login', data={'username': 'admin', 'password': 'a'})

    # Post prune history form: delete logs before 2025-01-01
    resp = client.post(
        '/admin/prune_history',
        data={'date': '2025-01-01', 'justification': 'cleanup'},
        follow_redirects=True,
    )
    assert resp.status_code == 200

    with app.app_context():
        all_logs = UserAction.query.order_by(UserAction.timestamp.asc()).all()
        # Expect: 2 recent logs + 1 login log + 1 prune log = 4 logs total
        assert len(all_logs) == 4

        cutoff_date = date(2025, 1, 1)

        # Ensure no old (pre-2025) logs remain, except the prune action itself
        old_remaining = [
            log for log in all_logs
            if log.timestamp.date() < cutoff_date
        ]
        old_remaining = [
            log for log in old_remaining
            if log.action_type != UserAction.ADMIN_PRUNE_LOG
        ]
        assert old_remaining == []

        # Check prune history log exists and contains details
        prune_log = UserAction.query.filter_by(
            action_type=UserAction.ADMIN_PRUNE_LOG
        ).first()
        assert prune_log is not None
        assert "Justification: cleanup" in (prune_log.details or "")
        assert "Pruned 3 logs" in (prune_log.details or "")


# -------------------------------------------------
# EC2: CSV Export
# -------------------------------------------------
def test_csv_export(client, app):
    """GIVEN an admin and 2 logs,
    WHEN they GET /admin/export_logs,
    THEN they get a CSV download with a header and both logs.
    """
    with app.app_context():
        user, admin = make_users()
        db.session.add_all([user, admin])
        db.session.commit()

        # Create 2 logs to be exported
        log1 = UserAction(
            user=admin,
            action_type=UserAction.LOGIN,
            details="admin login",
        )
        log2 = UserAction(
            user=user,
            action_type=UserAction.CREATE_JOKE,
            details="user joke",
        )
        db.session.add_all([log1, log2])
        db.session.commit()

    # Login as admin
    client.post('/login', data={'username': 'admin', 'password': 'a'})

    resp = client.get('/admin/export_logs')
    assert resp.status_code == 200
    assert resp.headers['Content-Type'] == 'text/csv'
    assert 'attachment; filename=moj_logs.csv' in resp.headers['Content-Disposition']

    data = resp.data
    # CSV header row
    assert b"Timestamp,User,Action Type,Details" in data
    # Some evidence that both logs are present
    assert b"admin login" in data
    assert b"user joke" in data
