import logging
import os
from pathlib import Path
from dotenv import load_dotenv

# Locate backend/.env
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL")

if not GROQ_API_KEY:
    logger.error("Configuration error: GROQ_API_KEY is missing from .env")
    raise ValueError("GROQ_API_KEY is missing from .env")

if not GROQ_MODEL:
    logger.error("Configuration error: GROQ_MODEL is missing from .env")
    raise ValueError("GROQ_MODEL is missing from .env")

SETTINGS_ENCRYPTION_KEY = os.getenv("SETTINGS_ENCRYPTION_KEY")

if not SETTINGS_ENCRYPTION_KEY:
    logger.error("Configuration error: SETTINGS_ENCRYPTION_KEY is missing from .env")
    raise ValueError("SETTINGS_ENCRYPTION_KEY is missing from .env")


COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() in (
    "true", "1", "yes"
)

FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "http://localhost:3000"
).rstrip("/")