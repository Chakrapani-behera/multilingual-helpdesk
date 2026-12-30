import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_LOG_FILE = "logs/backend.log"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

VALID_LOG_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}

_CONFIGURED_ATTR = "_helpdesk_logging_handler"


def resolve_log_level(raw_level: str | None) -> tuple[int, str, bool]:
    """Return (numeric_level, normalized_name, is_valid)."""
    if not raw_level:
        return VALID_LOG_LEVELS[DEFAULT_LOG_LEVEL], DEFAULT_LOG_LEVEL, True

    normalized = raw_level.strip().upper()
    if normalized in VALID_LOG_LEVELS:
        return VALID_LOG_LEVELS[normalized], normalized, True

    return VALID_LOG_LEVELS[DEFAULT_LOG_LEVEL], DEFAULT_LOG_LEVEL, False


def resolve_log_file(raw_path: str | None) -> Path:
    """Resolve the log file path relative to backend/ when not absolute."""
    target = Path(raw_path.strip()) if raw_path and raw_path.strip() else Path(DEFAULT_LOG_FILE)
    if not target.is_absolute():
        target = BASE_DIR / target
    return target


def configure_logging() -> logging.Logger:
    """Configure root logging with console and rotating file handlers."""
    raw_level = os.getenv("LOG_LEVEL", DEFAULT_LOG_LEVEL)
    level_value, level_name, is_valid_level = resolve_log_level(raw_level)
    log_file_path = resolve_log_file(os.getenv("LOG_FILE", DEFAULT_LOG_FILE))

    root_logger = logging.getLogger()
    root_logger.setLevel(level_value)

    # Remove only handlers previously added by this module to avoid duplicates on reload
    # while preserving external handlers such as pytest's caplog.
    for existing in list(root_logger.handlers):
        if getattr(existing, _CONFIGURED_ATTR, False):
            root_logger.removeHandler(existing)
            existing.close()

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(level_value)
    console_handler.setFormatter(formatter)
    setattr(console_handler, _CONFIGURED_ATTR, True)
    root_logger.addHandler(console_handler)

    file_error: Exception | None = None
    try:
        log_file_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            filename=str(log_file_path),
            maxBytes=5 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8",
        )
        file_handler.setLevel(level_value)
        file_handler.setFormatter(formatter)
        setattr(file_handler, _CONFIGURED_ATTR, True)
        root_logger.addHandler(file_handler)
    except Exception as exc:
        file_error = exc

    app_logger = logging.getLogger("app.logging_config")
    if not is_valid_level:
        app_logger.warning(
            "Invalid LOG_LEVEL '%s'; falling back to %s",
            raw_level,
            level_name,
        )
    if file_error is not None:
        app_logger.error(
            "Failed to initialize file logging at %s: %s",
            log_file_path,
            file_error,
        )

    return root_logger
