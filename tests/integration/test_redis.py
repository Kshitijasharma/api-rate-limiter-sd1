from app.redis_client import redis_client


def test_redis_connection():
    """
    This test checks:
    - Can we write and read from real Redis?
    """

    # Store a value
    redis_client.set("ping", "pong")

    # Get it back
    value = redis_client.get("ping")

    # Since decode_responses=True, Redis already returns a string
    assert value == "pong"
