"""Strict, typed TOML configuration with no environment or provider side effects."""

from dataclasses import dataclass, field, fields
from pathlib import Path
import tomllib

from .errors import ConfigurationError
from .providers.settings import OllamaConfig

PROJECT_ID = "ai-software-company"
LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})
MAX_CONFIG_BYTES = 65536


@dataclass(frozen=True)
class CompanyConfig:
    """Validated foundation settings; credentials do not belong in this schema."""

    project_id: str = PROJECT_ID
    log_level: str = "INFO"
    ollama: OllamaConfig = field(default_factory=OllamaConfig)

    def __post_init__(self) -> None:
        if not isinstance(self.ollama, OllamaConfig):
            raise ConfigurationError("Provider configuration must be validated Ollama settings.")
        if self.project_id != PROJECT_ID:
            raise ConfigurationError("Configuration project identity is invalid.")
        if not isinstance(self.log_level, str) or self.log_level not in LOG_LEVELS:
            raise ConfigurationError("Logging level must be DEBUG, INFO, WARNING, ERROR, or CRITICAL.")


def load_config(path: Path) -> CompanyConfig:
    """Read a validated workspace path; errors deliberately omit source contents."""
    try:
        with path.open("rb") as stream:
            data = stream.read(MAX_CONFIG_BYTES + 1)
        if len(data) > MAX_CONFIG_BYTES:
            raise ConfigurationError("Configuration exceeds the size limit.")
        raw = tomllib.loads(data.decode("utf-8"))
    except (OSError, UnicodeError, tomllib.TOMLDecodeError):
        raise ConfigurationError("Configuration must be a readable UTF-8 TOML file.") from None

    if set(raw) - {"project", "logging", "ollama"}:
        raise ConfigurationError("Configuration contains unsupported sections.")
    project = raw.get("project")
    logging = raw.get("logging", {})
    ollama = raw.get("ollama", {})
    if not isinstance(ollama, dict) or set(ollama) - {item.name for item in fields(OllamaConfig)}:
        raise ConfigurationError("Ollama configuration contains unsupported settings.")
    if not isinstance(project, dict) or set(project) != {"id"}:
        raise ConfigurationError("Configuration requires a project table with only an id.")
    if not isinstance(logging, dict) or set(logging) - {"level"}:
        raise ConfigurationError("Logging configuration supports only level.")
    return CompanyConfig(project_id=project["id"], log_level=logging.get("level", "INFO"),
                         ollama=OllamaConfig(**ollama))
