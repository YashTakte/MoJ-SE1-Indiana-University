def test_hello_world(client):
    """
    GIVEN a configured test client
    WHEN GET '/' is requested
    THEN response is 200 and contains 'Hello World!'
    """
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Hello World!" in resp.data
