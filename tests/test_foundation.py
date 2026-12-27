import logging

import pytest

from app.config import PROJECT_ROOT, load_settings
from app.errors import ConfigError
from app.logger import setup_logging


def test_defaults():
    settings = load_settings({})
    assert settings.environment == "development"
    assert settings.log_level == "INFO"
    assert settings.database_path == PROJECT_ROOT / "data" / "tax_collector.db"


@pytest.mark.parametrize(
    "bad_values",
    [{"APP_ENV": "staging"}, {"LOG_LEVEL": "LOUD"}, {"DATABASE_PATH": "  "}],
)
def test_invalid_settings_are_rejected(bad_values):
    with pytest.raises(ConfigError):
        load_settings(bad_values)


def test_log_message_reaches_file(tmp_path):
    setup_logging("INFO", tmp_path)
    logging.getLogger("test").info("hello log")
    assert "hello log" in (tmp_path / "app.log").read_text(encoding="utf-8")
