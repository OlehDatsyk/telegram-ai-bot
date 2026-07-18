"""Centralized logging configuration for the whole application.

Logs are written both to the console (human readable) and to a rotating
file under ``logs/app.log`` (machine friendly, kept small automatically).
"""

from __future__ import annotations

import logging
import logging.config

from app.core.config import BASE_DIR, get_settings


def setup_logging() -> None:
    """Configure root logging handlers. Safe to call multiple times."""
    settings = get_settings()
    log_dir = BASE_DIR / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "app.log"

    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {
                "format": "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "standard",
                "level": settings.log_level,
            },
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "formatter": "standard",
                "filename": str(log_file),
                "maxBytes": 2_000_000,
                "backupCount": 3,
                "encoding": "utf-8",
                "level": "DEBUG",
            },
        },
        "root": {
            "handlers": ["console", "file"],
            "level": settings.log_level,
        },
        "loggers": {
            "httpx": {"level": "WARNING"},
            "httpcore": {"level": "WARNING"},
            "telegram": {"level": "INFO"},
            "openai": {"level": "WARNING"},
            "uvicorn.access": {"level": "WARNING"},
        },
    }
    logging.config.dictConfig(config)


def get_logger(name: str) -> logging.Logger:
    """Convenience helper to fetch a module-level logger."""
    return logging.getLogger(name)
