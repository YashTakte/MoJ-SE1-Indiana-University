# tests/test_joke_create.py
import pytest
from unittest.mock import Mock
import requests

from moj import db
from moj.models import User, Joke


@pytest.fixture
def logged_in_user(client, app):
    """
    Helper fixture to create and log in a test user.
    If you already have this fixture elsewhere, you can remove this one.
    """
    with app.app_context():
        user = User(username="testuser", email="test@example.com")
        user.set_password("a")
        db.session.add(user)
        db.session.commit()

    # Log the user in via the login route
    client.post(
        "/login",
        data={"username": "testuser", "password": "a"},
        follow_redirects=True,
    )
    return user


def test_ai_rating_persisted_on_joke_create(client, app, logged_in_user, monkeypatch):
    """
    GIVEN a logged-in user
    WHEN they submit a new joke
      AND the AI service returns a mocked rating/score
    THEN the Joke in the database should have ai_rating and ai_score set
    """

    # 1. Mock the external AI service call
    def fake_post(url, json, timeout):
        fake_response = Mock()
        fake_response.ok = True
        fake_response.status_code = 200
        fake_response.json.return_value = {
            "rating": "Test-Rating",
            "score": 4,
            "analysis": "Mocked analysis",
        }
        return fake_response

    monkeypatch.setattr(requests, "post", fake_post)

    # 2. Perform POST to the submit_joke route
    joke_text = "This is a test joke for AI persistence."
    response = client.post(
        "/submit_joke",
        data={"body": joke_text},
        follow_redirects=True,
    )

    # Ensure the request itself succeeded
    assert response.status_code == 200

    # 3. Query the database for the new joke and check fields
    with app.app_context():
        joke = (
            Joke.query.filter_by(body=joke_text)
            .order_by(Joke.id.desc())
            .first()
        )

        assert joke is not None
        assert joke.body == joke_text
        # Extra-credit part: AI fields must be persisted
        assert joke.ai_rating == "Test-Rating"
        assert joke.ai_score == 4
