"""Reads settings from environment variables and the .env file."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from app.errors import ConfigError

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VALID_ENVIRONMENTS = ("development", "production")
VALID_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


@dataclass(frozen=True)
class Settings:
    """All application settings in one read-only object."""

    app_name: str
    environment: str
    log_level: str
    database_path: Path
    log_dir: Path


def load_settings(values=None):
    """Build and validate Settings. Tests pass their own dictionary."""
    if values is None:
        load_dotenv(PROJECT_ROOT / ".env")
        values = os.environ

    environment = values.get("APP_ENV", "development").strip().lower()
    if environment not in VALID_ENVIRONMENTS:
        raise ConfigError(f"APP_ENV must be one of {VALID_ENVIRONMENTS}, not '{environment}'")

    log_level = values.get("LOG_LEVEL", "INFO").strip().upper()
    if log_level not in VALID_LOG_LEVELS:
        raise ConfigError(f"LOG_LEVEL must be one of {VALID_LOG_LEVELS}, not '{log_level}'")

    database = values.get("DATABASE_PATH", "data/tax_collector.db").strip()
    if not database:
        raise ConfigError("DATABASE_PATH must not be empty")

    return Settings(
        app_name=values.get("APP_NAME", "Tax Collector System").strip(),
        environment=environment,
        log_level=log_level,
        # A relative path is measured from the project folder, not the terminal's folder.
        database_path=PROJECT_ROOT / database,
        log_dir=PROJECT_ROOT / "logs",
    )
