"""Custom errors, so expected problems can be told apart from bugs."""


class TaxAppError(Exception):
    """Base class for all errors raised on purpose by this application."""


class ConfigError(TaxAppError):
    """A setting is missing or invalid."""


class ValidationError(TaxAppError):
    """Data entered by a user is not acceptable."""
