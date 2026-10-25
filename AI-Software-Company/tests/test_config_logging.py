from dataclasses import FrozenInstanceError
import io
import logging

import pytest

from ai_software_company.config import CompanyConfig, load_config
from ai_software_company.errors import ConfigurationError
from ai_software_company.logging import EventLogger, LogEvent


def test_config_is_typed_and_immutable(tmp_path):
    path = tmp_path / "company.toml"
    path.write_text('[project]\nid="ai-software-company"\n[logging]\nlevel="DEBUG"', encoding="utf-8")
    config = load_config(path)
    assert config.log_level == "DEBUG"
    with pytest.raises(FrozenInstanceError):
        config.log_level = "ERROR"


def test_default_log_level(tmp_path):
    path = tmp_path / "company.toml"
    path.write_text('[project]\nid="ai-software-company"', encoding="utf-8")
    assert load_config(path).log_level == "INFO"


@pytest.mark.parametrize("content", [
    b"", b"\xff", b"password=\"sensitive-value\"\n[malformed",
    b'[project]\nid="HistoryForge"', b'[project]\nid=true',
    b'[project]\nid="ai-software-company"\n[credentials]\ntoken="sensitive-value"',
    b'[project]\nid="ai-software-company"\ntoken="sensitive-value"',
    b'[project]\nid="ai-software-company"\n[logging]\nlevel=42',
    b'[project]\nid="ai-software-company"\n[logging]\nlevel="sensitive-value"',
    b'[project]\nid="ai-software-company"\n[logging]\npassword="sensitive-value"',
    b'logging="sensitive-value"\n[project]\nid="ai-software-company"',
    b'x' * 65537,
], ids=["empty", "encoding", "syntax", "identity", "boolean-id", "unknown-section",
        "unknown-project-key", "numeric-level", "unknown-level", "unknown-log-key",
        "wrong-table-type", "oversized"])
def test_invalid_config_is_rejected_without_echoing_values(tmp_path, content):
    path = tmp_path / "company.toml"
    path.write_bytes(content)
    with pytest.raises(ConfigurationError) as error:
        load_config(path)
    assert "sensitive-value" not in str(error.value)


def test_missing_config_is_actionable(tmp_path):
    with pytest.raises(ConfigurationError, match="readable UTF-8 TOML"):
        load_config(tmp_path / "absent.toml")


@pytest.mark.parametrize("kwargs", [{"project_id": "wrong"}, {"log_level": "secret"}, {"log_level": []}])
def test_direct_config_construction_is_validated(kwargs):
    with pytest.raises(ConfigurationError):
        CompanyConfig(**kwargs)


def test_logging_is_isolated_and_filters_by_level():
    root_handlers = list(logging.getLogger().handlers)
    output = io.StringIO()
    logger = EventLogger("ERROR", output)
    logger.emit(LogEvent.HEALTH_OK)
    logger.emit(LogEvent.HEALTH_FAILED)
    assert output.getvalue() == "ERROR health.failed\n"
    assert logging.getLogger().handlers == root_handlers


def test_logger_rejects_untrusted_text_and_ignores_environment(monkeypatch):
    monkeypatch.setenv("API_TOKEN", "sensitive-value")
    output = io.StringIO()
    logger = EventLogger(stream=output)
    with pytest.raises(TypeError) as error:
        logger.emit("password=sensitive-value")
    logger.emit(LogEvent.HEALTH_OK)
    assert "sensitive-value" not in str(error.value)
    assert output.getvalue() == "INFO health.ok\n"


def test_new_loggers_do_not_duplicate_messages():
    output = io.StringIO()
    EventLogger(stream=output).emit(LogEvent.HEALTH_OK)
    EventLogger(stream=output).emit(LogEvent.HEALTH_OK)
    assert output.getvalue().count("health.ok") == 2


def test_logger_rejects_invalid_level():
    with pytest.raises(ConfigurationError):
        EventLogger("sensitive-value")
