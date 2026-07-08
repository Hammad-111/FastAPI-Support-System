from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from starlette.staticfiles import StaticFiles

from app.api import auth, tickets, websocket
from app.core.rate_limit import limiter
from app.web.ui import router as ui_router

app = FastAPI(title="Support System")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router, prefix="/auth")
app.include_router(tickets.router, prefix="/tickets")
app.include_router(websocket.router)
app.include_router(ui_router)


@app.get("/")
def health():
    return {"status": "ok"}
