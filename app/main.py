from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api import auth, tickets, websocket
from app.core.rate_limit import limiter

app = FastAPI(title="Support System")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.include_router(auth.router, prefix="/auth")
app.include_router(tickets.router, prefix="/tickets")
app.include_router(websocket.router)


@app.get("/")
def health():
    return {"status": "ok"}
