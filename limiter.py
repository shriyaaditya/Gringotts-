import time
import redis
from fastapi import Request
from fastapi.responses import JSONResponse

redis_client = redis.Redis(host="localhost", port=6379, db=0)

RATE_LIMIT = 10
WINDOW_SIZE = 60


async def rate_limiter(request: Request, call_next):

    ip = request.client.host
    key = f"rate_limit:{ip}"

    current_time = time.time()
    window_start = current_time - WINDOW_SIZE

    pipe = redis_client.pipeline()

    pipe.zremrangebyscore(key, 0, window_start)

    pipe.zcard(key)

    results = pipe.execute()
    request_count = results[1]

    if request_count >= RATE_LIMIT:
        return JSONResponse(
            status_code=429,
            content={"error": "Too many requests"}
        )

    pipe = redis_client.pipeline()

    pipe.zadd(key, {current_time: current_time})
    pipe.expire(key, WINDOW_SIZE)

    pipe.execute()

    response = await call_next(request)
    remaining = RATE_LIMIT - request_count - 1

    response.headers["X-RateLimit-Limit"] = str(RATE_LIMIT)
    response.headers["X-RateLimit-Remaining"] = str(max(remaining, 0))
    response.headers["X-RateLimit-Reset"] = str(int(current_time + WINDOW_SIZE))
    return response