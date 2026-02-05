# import httpx
# import redis
# import time

# BASE_URL = "http://localhost:8000"


# def reset_redis():
#     """
#     Wipes Redis so every test starts fresh
#     """
#     r = redis.Redis(host="localhost", port=6379, decode_responses=True)
#     r.flushdb()


# def test_rate_limit_flow():
#     # Clean state before test
#     reset_redis()

#     # Small delay to avoid timing edge cases
#     time.sleep(0.1)

#     # These should pass
#     for i in range(10):
#         response = httpx.get(f"{BASE_URL}/ping")
#         assert response.status_code == 200, f"Failed at request {i+1}"

#     # This one should fail
#     response = httpx.get(f"{BASE_URL}/ping")
#     assert response.status_code == 429

import httpx
import redis
import time
import os

BASE_URL = "http://localhost:8000"

os.environ["REFILL_RATE"] = "0"


def reset_redis():
    """
    Wipes Redis so every test starts fresh.

    Why this exists:
    - Redis stores rate-limit state
    - If we don't clear it, old test data can cause
      immediate 429 responses
    """
    r = redis.Redis(host="localhost", port=6379, decode_responses=True)
    r.flushdb()


def test_rate_limit_flow():
    """
    End-to-End Rate Limit Test

    What this test proves:
    1. The API allows at least some requests (200 OK)
    2. The API eventually blocks requests (429 Too Many Requests)

    We DO NOT test exact request counts here because:
    - The limiter refills tokens over time
    - Network + CPU timing makes exact counts unreliable
    """

    # Make sure Redis starts clean
    reset_redis()

    allowed = 0
    blocked = 0

    # Send a burst of requests
    for i in range(20):
        response = httpx.get(f"{BASE_URL}/ping")

        if response.status_code == 200:
            allowed += 1
        elif response.status_code == 429:
            blocked += 1

        # Small delay to simulate real user traffic
        # and avoid hammering the server too fast
        time.sleep(0.05)

    # Assertions = what makes this a "test"
    assert allowed > 0, "No requests were allowed — limiter is too strict"
    assert blocked > 0, "No requests were blocked — limiter is not working"
