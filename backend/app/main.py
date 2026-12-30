from contextlib import asynccontextmanager
import logging
import os

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import FRONTEND_URL
import app.config  # noqa: F401 - ensure .env is loaded before configuring logging
from app.logging_config import (
    DEFAULT_LOG_FILE,
    DEFAULT_LOG_LEVEL,
    configure_logging,
    resolve_log_file,
    resolve_log_level,
)

configure_logging()
logger = logging.getLogger(__name__)

from app.database.connection import engine, Base
from app.routers import tickets
from app.routers import routing_rules
from app.routers import auth
from app.routers import users
from app.routers import messages
from app.routers import ticket_status
from app.routers import reports
from app.database.models import ClassificationFeedback
from app.routers import model_settings
from app.routers import public_tickets
from app.routers import queues
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.rate_limiter import limiter


try:
    Base.metadata.create_all(bind=engine)
except Exception:
    logger.exception("Database initialization failed during startup")
    raise


@asynccontextmanager
async def lifespan(app: FastAPI):
    _, level_name, _ = resolve_log_level(os.getenv("LOG_LEVEL", DEFAULT_LOG_LEVEL))
    log_file = resolve_log_file(os.getenv("LOG_FILE", DEFAULT_LOG_FILE))
    logger.info(
        "Starting Multilingual AI Helpdesk API (log_level=%s, log_file=%s)",
        level_name,
        log_file,
    )
    try:
        yield
    finally:
        logger.info("Shutting down Multilingual AI Helpdesk API")


app = FastAPI(
    title="Multilingual AI Helpdesk",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        FRONTEND_URL,
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "Unhandled exception on %s %s",
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


app.add_middleware(SlowAPIMiddleware)

app.include_router(tickets.router)
app.include_router(queues.router)
app.include_router(routing_rules.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(messages.router)
app.include_router(reports.router)
app.include_router(model_settings.router)
app.include_router(ticket_status.router)
app.include_router(public_tickets.router)
@app.get("/")
def home():
    return {
        "message": "Multilingual AI Helpdesk is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }