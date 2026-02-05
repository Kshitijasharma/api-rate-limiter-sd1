# token bucket rate limiter implementation
import os
import time
from app.redis_client import redis_client

RATE_LIMIT = 10        # tokens
# REFILL_RATE = 1       # tokens per second

REFILL_RATE = float(os.getenv("REFILL_RATE", 1))

def is_allowed(client_id: str):
    key = f"bucket:{client_id}"
    now = time.time()

    bucket = redis_client.hgetall(key)

    if not bucket:
        redis_client.hset(key, mapping={
            "tokens": RATE_LIMIT - 1,
            "timestamp": now
        })
        return True

    tokens = float(bucket["tokens"])
    last_time = float(bucket["timestamp"])

    # Refill tokens
    elapsed = now - last_time
    refill = elapsed * REFILL_RATE
    tokens = min(RATE_LIMIT, tokens + refill)

    if tokens < 1:
        return False

    tokens -= 1

    redis_client.hset(key, mapping={
        "tokens": tokens,
        "timestamp": now
    })

    return True
