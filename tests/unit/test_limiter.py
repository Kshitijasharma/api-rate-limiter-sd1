import fakeredis
import app.limiter as limiter


def test_allows_first_request(monkeypatch):
    """
    This test checks:
    - A brand new client should be allowed
    - We fake Redis so no real database is used
    """

    # Create fake Redis in memory
    fake_redis = fakeredis.FakeRedis(decode_responses=True)

    # Replace limiter.redis_client with fake Redis
    # This means:
    # Any call inside is_allowed() will use fake_redis instead of real Redis
    monkeypatch.setattr(limiter, "redis_client", fake_redis)

    # Call your real function
    allowed = limiter.is_allowed("user1")

    # First request should pass
    assert allowed is True


def test_blocks_after_limit(monkeypatch):
    """
    This test checks:
    - After enough requests, user should be blocked
    """

    fake_redis = fakeredis.FakeRedis(decode_responses=True)

    monkeypatch.setattr(limiter, "redis_client", fake_redis)

    # Use up all tokens
    for _ in range(10):
        limiter.is_allowed("user1")

    # Now this one should fail
    allowed = limiter.is_allowed("user1")

    assert allowed is False
