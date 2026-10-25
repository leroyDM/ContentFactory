"""Event-only logging: untrusted text, config, environment and exceptions stay out."""

from enum import Enum
import logging
from typing import TextIO

from .config import LOG_LEVELS
from .errors import ConfigurationError


class LogEvent(Enum):
    HEALTH_OK = (logging.INFO, "health.ok")
    HEALTH_FAILED = (logging.ERROR, "health.failed")
    STATE_READ = (logging.INFO, "state.read")
    STATE_VALID = (logging.INFO, "state.valid")
    STATE_SAVED = (logging.INFO, "state.saved")
    STATE_FAILED = (logging.ERROR, "state.failed")
    PROVIDER_CHECKED = (logging.INFO, "provider.checked")
    PROVIDER_COMPLETED = (logging.INFO, "provider.completed")
    PROVIDER_FAILED = (logging.ERROR, "provider.failed")


class EventLogger:
    """A per-caller logger with fixed messages, no root handlers or global state."""

    def __init__(self, level: str = "INFO", stream: TextIO | None = None) -> None:
        if not isinstance(level, str) or level not in LOG_LEVELS:
            raise ConfigurationError("Invalid logging level.")
        self._logger = logging.Logger("ai_software_company", level=level)
        self._logger.propagate = False
        handler = logging.StreamHandler(stream)
        handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
        self._logger.addHandler(handler)

    def emit(self, event: LogEvent) -> None:
        """Log one allowlisted event; free-form messages are deliberately unsupported."""
        if not isinstance(event, LogEvent):
            raise TypeError("Logging requires a LogEvent.")
        level, message = event.value
        self._logger.log(level, message)
