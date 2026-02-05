from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from app.limiter import is_allowed
import anyio

app = FastAPI()

@app.middleware("http")
async def rate_limiter(request: Request, call_next):
    client_ip = request.client.host

    try:
        # Run blocking Redis call in a worker thread
        allowed = await anyio.to_thread.run_sync(is_allowed, client_ip)
    except Exception as e:
        print("Rate limiter error:", e)
        return await call_next(request)

    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Try again later."}
        )

    return await call_next(request)


@app.get("/")
def home():
    return {"message": "Rate-limited API is running!"}

@app.get("/secure-data")
def secure():
    return {"data": "You passed the rate limiter!"}


@app.get("/ping")
def ping(request: Request):
    client_id = request.client.host

    if not is_allowed(client_id):
        raise HTTPException(status_code=429, detail="Too many requests")

    return {"message": "pong"}
