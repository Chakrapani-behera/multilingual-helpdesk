import logging
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

logger = logging.getLogger(__name__)

# Optional fallback provider configuration.
# Reviewers can configure OpenRouter or NVIDIA NIM through the UI.
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL")

# Required for encrypting API keys stored in the database.
SETTINGS_ENCRYPTION_KEY = os.getenv("SETTINGS_ENCRYPTION_KEY")

if not SETTINGS_ENCRYPTION_KEY:
    logger.error("Configuration error: SETTINGS_ENCRYPTION_KEY is missing")
    raise ValueError("SETTINGS_ENCRYPTION_KEY is missing from .env")


COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() in (
    "true", "1", "yes"
)

FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "http://localhost:3000"
).rstrip("/")