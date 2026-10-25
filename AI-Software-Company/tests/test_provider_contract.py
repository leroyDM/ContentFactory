from dataclasses import FrozenInstanceError

import pytest

from ai_software_company.config import CompanyConfig, load_config
from ai_software_company.errors import ConfigurationError
from ai_software_company.providers import ChatMessage, ChatRequest, ChatResponse, Provider, ProviderCapabilities, ProviderError
from ai_software_company.providers.settings import OllamaConfig


def test_alternate_provider_uses_no_ollama_types():
    class Echo:
        def capabilities(self):
            return ProviderCapabilities("echo", "test", ("completion",), True, False)

        def chat(self, request):
            return ChatResponse("echo", "test", request.messages[-1].content)

    provider: Provider = Echo()
    assert isinstance(provider, Provider)
    request = ChatRequest((ChatMessage("user", "sensitive-value"),))
    response = provider.chat(request)
    assert response.content == "sensitive-value"
    assert "sensitive-value" not in repr(request) + repr(response) + repr(request.messages[0])
    with pytest.raises(FrozenInstanceError):
        request.think = True


@pytest.mark.parametrize("messages", [(), [], ("bad",), (ChatMessage("assistant", "answer"),),
    (ChatMessage("user", "question"), ChatMessage("system", "late"), ChatMessage("user", "question")),
    (ChatMessage("user", "x" * 9000),) * 2, (ChatMessage("user", "x"),) * 65],
    ids=["empty", "mutable", "wrong-type", "no-user", "late-system", "total-size", "count"])
def test_invalid_conversations(messages):
    with pytest.raises(ProviderError) as caught:
        ChatRequest(messages)
    assert caught.value.code == "invalid_request"


@pytest.mark.parametrize("role,content", [("tool", "x"), ([], "x"), ("user", " "), ("user", b"x"),
    ("user", "x" * 16385), ("user", "\ud800"), ("user", "sensitive-value\x00")],
    ids=["tool", "role-type", "empty", "content-type", "size", "surrogate", "nul"])
def test_invalid_messages_are_safe(role, content):
    with pytest.raises(ProviderError) as caught:
        ChatMessage(role, content)
    assert "sensitive-value" not in str(caught.value)


def test_thinking_is_strict_and_unicode_supported():
    messages = (ChatMessage("system", "Be brief"), ChatMessage("user", "इतिहास"))
    assert ChatRequest(messages, True).think is True
    with pytest.raises(ProviderError):
        ChatRequest(messages, 1)


@pytest.mark.parametrize("kwargs", [
    {"base_url": "https://example.com:443"}, {"base_url": "http://127.0.0.1:11434/api"},
    {"base_url": "http://user:sensitive-value@127.0.0.1:11434"}, {"base_url": "http://localhost:0"},
    {"base_url": "http://localhost:65536"}, {"base_url": "http://localhost:11434?token=secret"},
    {"base_url": "http://localhost:11434#x"}, {"base_url": "http://localhost"},
    {"base_url": "http://localhost:11434\n"}, {"base_url": []},
    {"model": ""}, {"model": "../bad"}, {"model": "secret\n"}, {"model": True},
    {"timeout_seconds": 0}, {"timeout_seconds": True}, {"timeout_seconds": float("nan")},
    {"timeout_seconds": float("inf")}, {"timeout_seconds": 10**1000},
    {"num_predict": -1}, {"num_predict": True}, {"num_ctx": 400}, {"num_ctx": 4096.0},
    {"num_ctx": 512, "num_predict": 512}, {"temperature": -0.1}, {"temperature": "0"},
    {"think": "false"}, {"keep_alive_seconds": -1}, {"keep_alive_seconds": 301}],
    ids=["remote", "path", "credentials", "zero-port", "port-range", "query", "fragment", "port-missing",
         "url-control", "url-type", "empty-model", "model-traversal", "model-control", "model-type",
         "zero-timeout", "bool-timeout", "nan", "inf", "huge", "negative-output", "bool-output",
         "context-range", "context-type", "output-context", "temperature-range", "temperature-type",
         "think-type", "negative-keep-alive", "keep-alive-range"])
def test_invalid_settings_do_not_expose_values(kwargs):
    with pytest.raises(ConfigurationError) as caught:
        OllamaConfig(**kwargs)
    assert "sensitive-value" not in str(caught.value)


def test_settings_defaults_and_localhost_pin():
    assert CompanyConfig().ollama.model == "qwen3:8b"
    assert OllamaConfig(base_url="http://localhost:11434/").address == ("127.0.0.1", 11434)
    assert OllamaConfig(base_url="http://[::1]:11434").address == ("::1", 11434)
    with pytest.raises(ConfigurationError):
        CompanyConfig(ollama={})


@pytest.mark.parametrize("section", ['[ollama]\nunknown="sensitive-value"', 'ollama="sensitive-value"',
                                     '[ollama]\nthink="false"'])
def test_config_rejects_bad_provider_table(tmp_path, section):
    path = tmp_path / "company.toml"
    path.write_text(section + '\n[project]\nid="ai-software-company"', encoding="utf-8")
    with pytest.raises(ConfigurationError) as caught:
        load_config(path)
    assert "sensitive-value" not in str(caught.value)


def test_explicit_settings_load_without_network(tmp_path, monkeypatch):
    monkeypatch.setenv("OLLAMA_HOST", "https://external.invalid")
    path = tmp_path / "company.toml"
    path.write_text('[project]\nid="ai-software-company"\n[ollama]\nmodel="other:8b"\nnum_predict=12\nthink=true', encoding="utf-8")
    config = load_config(path)
    assert config.ollama.model == "other:8b"
    assert config.ollama.num_predict == 12
    assert config.ollama.think is True
    assert config.ollama.base_url == "http://127.0.0.1:11434"
