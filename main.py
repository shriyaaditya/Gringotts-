from fastapi import FastAPI
from limiter import rate_limiter

app = FastAPI()

app.middleware("http")(rate_limiter)


@app.get("/")
def home():
    return {"message": "Gringotts API running"}


@app.get("/test")
def test():
    return {"status": "success"}