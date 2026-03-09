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

    current = redis_client.get(key)

    if current and int(current) >= RATE_LIMIT:
        return JSONResponse(
            status_code=429,
            content={"error": "Too many requests. Try again later."}
        )

    pipe = redis_client.pipeline()
    pipe.incr(key, 1)
    pipe.expire(key, WINDOW_SIZE)
    pipe.execute()

    response = await call_next(request)
    return response