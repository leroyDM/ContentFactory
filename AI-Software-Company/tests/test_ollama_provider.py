from http.server import BaseHTTPRequestHandler
import json
import socket
from time import monotonic, sleep

import pytest

from ai_software_company.providers import ChatMessage, ChatRequest, Provider, ProviderError
from ai_software_company.providers.ollama import MAX_RESPONSE_BYTES, OllamaProvider
from ai_software_company.providers.settings import OllamaConfig
from provider_stub import default_reply, provider_server

REQUEST = ChatRequest((ChatMessage("user", "sensitive-value"),))


@pytest.mark.integration
def test_wire_contract_and_capabilities(monkeypatch):
    monkeypatch.setenv("HTTP_PROXY", "http://bad-proxy.invalid:9999")
    with provider_server() as (url, calls):
        provider = OllamaProvider(OllamaConfig(base_url=url))
        assert isinstance(provider, Provider)
        capability = provider.capabilities()
        assert capability.text_chat and capability.thinking
        assert "tools" in capability.model_capabilities
        assert not capability.tool_calls and not capability.streaming and not capability.images
        result = provider.chat(REQUEST)
    assert result.content == "READY"
    assert result.input_tokens == 12 and result.output_tokens == 2
    assert not result.truncated
    assert [path for path, _ in calls] == ["/api/show", "/api/show", "/api/chat"]
    assert calls[-1][1] == {
        "model": "qwen3:8b", "messages": [{"role": "user", "content": "sensitive-value"}],
        "stream": False, "think": False, "truncate": False, "shift": False, "keep_alive": 0,
        "options": {"num_ctx": 4096, "num_predict": 512, "temperature": 0.0},
    }


@pytest.mark.parametrize("status,code,retryable", [
    (301, "rejected", False), (307, "rejected", False), (400, "rejected", False), (401, "rejected", False),
    (404, "model_not_found", False), (408, "timeout", True), (429, "busy", True),
    (500, "server_error", True), (502, "server_error", True), (503, "busy", True), (504, "timeout", True)])
def test_http_errors_are_safe_and_not_retried(status, code, retryable):
    with provider_server(lambda *_: (status, {"error": "sensitive-value"})) as (url, calls):
        with pytest.raises(ProviderError) as caught:
            OllamaProvider(OllamaConfig(base_url=url)).chat(REQUEST)
    assert caught.value.code == code and caught.value.retryable is retryable
    assert "sensitive-value" not in str(caught.value)
    assert len(calls) == 1


def test_connection_refused_is_safe():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        with pytest.raises(ProviderError) as caught:
            OllamaProvider(OllamaConfig(base_url=url, timeout_seconds=0.2)).capabilities()
    assert caught.value.code in {"unavailable", "timeout"}


@pytest.mark.parametrize("body", [b"not json sensitive-value", b"\xff", b"[]", b'{"capabilities":NaN}',
    b'{"capabilities":[],"capabilities":[]}', b"[" * 1100, b"x" * (MAX_RESPONSE_BYTES + 1),
    {"error": "sensitive-value"}, {}, {"capabilities": "completion"}, {"capabilities": [[]]},
    {"capabilities": ["completion", "completion"]}],
    ids=["json", "encoding", "root", "nan", "duplicate", "depth", "size", "error-200", "missing",
         "capability-type", "capability-item", "duplicate-capabilities"])
def test_bad_responses_fail_safely(body):
    with provider_server(lambda *_: (200, body)) as (url, _):
        with pytest.raises(ProviderError) as caught:
            OllamaProvider(OllamaConfig(base_url=url)).capabilities()
    assert caught.value.code == "invalid_response"
    assert "sensitive-value" not in str(caught.value)


@pytest.mark.parametrize("metadata,think", [({"capabilities": ["embedding"]}, False),
    ({"capabilities": ["completion"]}, True),
    ({"capabilities": ["completion"], "remote_model": "remote"}, False),
    ({"capabilities": ["completion"], "remote_host": "https://example.com"}, False)])
def test_unsupported_chat_stops_before_sending_prompt(metadata, think):
    with provider_server(lambda *_: (200, metadata)) as (url, calls):
        with pytest.raises(ProviderError) as caught:
            OllamaProvider(OllamaConfig(base_url=url)).chat(ChatRequest(REQUEST.messages, think))
    assert caught.value.code == "unsupported"
    assert len(calls) == 1 and calls[0][0] == "/api/show"


@pytest.mark.parametrize("change", [
    {"done": False}, {"done": 1}, {"model": "wrong:8b"}, {"model": []}, {"message": []},
    {"done_reason": "unexpected"}, {"prompt_eval_count": True}, {"eval_count": -1},
    {"message": {"role": "user", "content": "bad"}}, {"message": {"role": "assistant", "content": ""}},
    {"message": {"role": "assistant", "content": "\ud800"}},
    {"message": {"role": "assistant", "content": "ok", "thinking": 1}}],
    ids=["unfinished", "bool-done", "wrong-model", "model-type", "message-type", "finish", "bool-usage",
         "negative-usage", "role", "empty", "surrogate", "thinking-type"])
def test_invalid_chat_response(change):
    def reply(path, payload):
        status, body = default_reply(path, payload)
        if path == "/api/chat":
            body.update(change)
        return status, body
    with provider_server(reply) as (url, _):
        with pytest.raises(ProviderError) as caught:
            OllamaProvider(OllamaConfig(base_url=url)).chat(REQUEST)
    assert caught.value.code == "invalid_response"


def test_truncation_and_thinking_are_returned_explicitly():
    def reply(path, payload):
        status, body = default_reply(path, payload)
        if path == "/api/chat":
            body.update(done_reason="length", message={"role": "assistant", "content": "", "thinking": "partial"})
        return status, body
    with provider_server(reply) as (url, calls):
        provider = OllamaProvider(OllamaConfig(base_url=url, think=True))
        result = provider.chat(REQUEST)
        assert result.truncated and result.thinking == "partial" and result.content == ""
        assert calls[-1][1]["think"] is True
        provider.chat(ChatRequest(REQUEST.messages, False))
        assert calls[-1][1]["think"] is False


@pytest.mark.parametrize("feature", ["tool_calls", "images"])
def test_no_tool_or_image_response_is_silently_dropped(feature):
    def reply(path, payload):
        status, body = default_reply(path, payload)
        if path == "/api/chat":
            body["message"][feature] = ["untrusted-output"]
        return status, body
    with provider_server(reply) as (url, _):
        with pytest.raises(ProviderError) as caught:
            OllamaProvider(OllamaConfig(base_url=url)).chat(REQUEST)
    assert caught.value.code == "unsupported"


@pytest.mark.parametrize("mode", ["headers", "body"])
def test_deadline_interrupts_slow_dripping_peer(mode):
    class SlowHandler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            try:
                if mode == "body":
                    self.send_response(200)
                    self.send_header("Content-Length", "1000")
                    self.end_headers()
                for _ in range(50):
                    self.wfile.write(b" ")
                    self.wfile.flush()
                    sleep(0.02)
            except OSError:
                pass

    with provider_server(handler_type=SlowHandler) as (url, _):
        start = monotonic()
        with pytest.raises(ProviderError) as caught:
            OllamaProvider(OllamaConfig(base_url=url, timeout_seconds=0.15)).capabilities()
        elapsed = monotonic() - start
    assert caught.value.code == "timeout"
    assert elapsed < 0.8


def test_invalid_request_never_contacts_service():
    with provider_server() as (url, calls):
        with pytest.raises(ProviderError):
            OllamaProvider(OllamaConfig(base_url=url)).chat("sensitive-value")
        assert not calls


def test_json_role_output_requests_structured_format():
    with provider_server() as (url, calls):
        OllamaProvider(OllamaConfig(base_url=url)).chat(ChatRequest(REQUEST.messages, json_mode=True))
    assert calls[-1][1]['format'] == 'json'


def test_request_output_budget_can_only_lower_provider_limit():
    with provider_server() as (url,calls):
        provider=OllamaProvider(OllamaConfig(base_url=url,num_predict=512))
        provider.chat(ChatRequest(REQUEST.messages,max_output_tokens=256))
        assert calls[-1][1]['options']['num_predict']==256
        provider.chat(ChatRequest(REQUEST.messages,max_output_tokens=1024))
        assert calls[-1][1]['options']['num_predict']==512


def test_structured_output_schema_is_sent_exactly():
    import json
    schema={'type':'object','properties':{'verdict':{'type':'string','enum':['PASS','BLOCKED']}},'required':['verdict']}
    with provider_server() as (url,calls):
        OllamaProvider(OllamaConfig(base_url=url)).chat(ChatRequest(REQUEST.messages,json_schema=json.dumps(schema)))
    assert calls[-1][1]['format']==schema


@pytest.mark.parametrize('schema',['[]','null','{"type":"array"}','bad'])
def test_invalid_output_schema_is_rejected(schema):
    with pytest.raises(ProviderError):
        ChatRequest(REQUEST.messages,json_schema=schema)


def test_implicit_latest_tag_is_accepted():
    def reply(path, payload):
        status, body = default_reply(path, payload)
        if path == "/api/chat":
            body["model"] += ":latest"
            body.pop("eval_count")
        return status, body
    with provider_server(reply) as (url, _):
        result = OllamaProvider(OllamaConfig(base_url=url, model="example")).chat(REQUEST)
    assert result.model == "example:latest" and result.output_tokens is None
