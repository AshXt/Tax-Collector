"""Application entry point. Run with: python -m app.main"""

import logging
import sys

from app.config import load_settings
from app.database.connection import initialise_database
from app.errors import ConfigError
from app.logger import setup_logging

logger = logging.getLogger(__name__)


def main():
    """Start the application. Returns 0 on success, another number on failure."""
    try:
        settings = load_settings()
    except ConfigError as error:
        # Logging is not set up yet, so print the message.
        print(f"Configuration error: {error}", file=sys.stderr)
        return 2

    try:
        setup_logging(settings.log_level, settings.log_dir)
        settings.database_path.parent.mkdir(parents=True, exist_ok=True)
        logger.info("%s started (%s mode)", settings.app_name, settings.environment)
        initialise_database(settings.database_path)
        logger.info("Database ready at %s", settings.database_path)
    except Exception:
        logger.exception("The application could not start")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
