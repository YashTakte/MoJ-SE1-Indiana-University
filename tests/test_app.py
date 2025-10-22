def test_placeholder():
    """
    This is a placeholder test to ensure pytest
    passes on the initial CI run in ICE 2.
    """
    assert True

def test_intentional_failure():
    """
    This test is *meant* to fail to test our CI/CR loop.
    """
    assert "The Ministry" == "A silly place"
