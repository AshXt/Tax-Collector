"""Sends log messages to both the terminal and a file."""

import logging
from logging.handlers import RotatingFileHandler


def setup_logging(log_level, log_dir):
    log_dir.mkdir(parents=True, exist_ok=True)

    # Start a new file at about 1 MB and keep three old ones.
    file_handler = RotatingFileHandler(
        log_dir / "app.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(), file_handler],
        force=True,  # replace old handlers so messages are not printed twice
    )
