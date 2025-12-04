# tests/test_joke_create.py

import pytest
from unittest.mock import Mock

from moj import app, db
from moj.models import User, Joke


@pytest.fixture
def test_client():
    """Create a fresh test client + DB with one user."""
    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,      # no CSRF in tests
        AI_SERVICE_URL="http://fake-ai",  # ensure the AI block runs
    )

    with app.app_context():
        # Fresh database for each test run
        db.drop_all()
        db.create_all()

        # Create a test user we can log in with
        user = User(username="tester", email="tester@example.com")
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()

        client = app.test_client()
        yield client

        # Teardown
        db.session.remove()
        db.drop_all()


def test_ai_rating_persisted(test_client, monkeypatch):
    """End-to-end test: joke submission persists AI rating and score."""

    # 1. Log in as the test user
    login_response = test_client.post(
        "/login",
        data={
            "username": "tester",
            "password": "password123",
        },
        follow_redirects=True,
    )
    assert login_response.status_code == 200

    # 2. Mock the external AI service call that moj.routes uses
    def fake_post(url, json, timeout):
        fake_resp = Mock()
        fake_resp.ok = True
        fake_resp.status_code = 200
        fake_resp.json.return_value = {
            "rating": "G",
            "score": 4,
            "analysis": "Test analysis from fake AI",
        }
        return fake_resp

    # Patch the `requests.post` symbol in moj.routes
    monkeypatch.setattr("moj.routes.requests.post", fake_post)

    # 3. Submit a new joke via the real route
    joke_text = "This is a test joke for AI persistence."
    resp = test_client.post(
        "/submit_joke",
        data={"body": joke_text},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    # We don't *need* to assert on flash text for extra credit

    # 4. Check the database for the new joke and its AI fields
    with app.app_context():
        joke = Joke.query.order_by(Joke.id.desc()).first()
        assert joke is not None
        assert joke.body == joke_text

        # The important part: values from the mocked AI response
        assert joke.ai_rating == "G"
        assert joke.ai_score == 4
