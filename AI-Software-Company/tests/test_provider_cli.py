import json
import os
import subprocess
import sys

import pytest

from provider_stub import default_reply, provider_server


def configure(workspace, url):
    (workspace.root / "company.toml").write_text(
        '[project]\nid="ai-software-company"\n[ollama]\nbase_url=' + json.dumps(url), encoding="utf-8")


def invoke(workspace, action, *args):
    environment = os.environ.copy()
    environment["PYTHONIOENCODING"] = "ascii"
    return subprocess.run([sys.executable, "-B", "-m", "ai_software_company", "provider", action,
                           "--root", str(workspace.root), "--workspace", str(workspace.allowed_root), *args],
                          capture_output=True, text=True, encoding="ascii", env=environment, timeout=15)


@pytest.mark.acceptance
def test_check_and_chat_across_processes(workspace):
    (workspace.root / "prompt.txt").write_text("इतिहास sensitive-value", encoding="utf-8-sig")
    with provider_server() as (url, calls):
        configure(workspace, url)
        check = invoke(workspace, "check")
        assert check.returncode == 0 and json.loads(check.stdout)["status"] == "available"
        assert check.stderr == "INFO provider.checked\n"
        assert len(calls) == 1
        result = invoke(workspace, "chat", "--file", "prompt.txt")
        assert result.returncode == 0 and json.loads(result.stdout)["content"] == "READY"
        assert result.stderr == "INFO provider.completed\n"
        assert calls[-1][1]["messages"][0]["content"] == "इतिहास sensitive-value"
        assert "sensitive-value" not in result.stdout + result.stderr
    assert not (workspace.root / ".company").exists()


@pytest.mark.parametrize("content", [b" ", b"\xff", b"x" * 16385], ids=["empty", "encoding", "size"])
def test_invalid_prompt_does_not_contact_provider(workspace, content):
    (workspace.root / "prompt.txt").write_bytes(content)
    with provider_server() as (url, calls):
        configure(workspace, url)
        result = invoke(workspace, "chat", "--file", "prompt.txt")
        assert result.returncode == 1
        assert json.loads(result.stdout)["code"] == "invalid_request"
        assert not calls


def test_external_prompt_is_rejected_before_network(workspace):
    outside = workspace.allowed_root / "secret.txt"
    outside.write_text("sensitive-value", encoding="utf-8")
    with provider_server() as (url, calls):
        configure(workspace, url)
        result = invoke(workspace, "chat", "--file", str(outside))
        assert result.returncode == 1 and not calls
    assert "sensitive-value" not in result.stdout + result.stderr


def test_wrong_workspace_prevents_network(workspace):
    (workspace.root / ".ai-company.json").write_text("{}", encoding="utf-8")
    with provider_server() as (url, calls):
        configure(workspace, url)
        result = invoke(workspace, "check")
        assert result.returncode == 1 and not calls


def test_provider_failure_is_machine_readable_and_safe(workspace):
    with provider_server(lambda *_: (500, {"error": "sensitive-value"})) as (url, calls):
        configure(workspace, url)
        result = invoke(workspace, "check")
    assert result.returncode == 1
    output = json.loads(result.stdout)
    assert output["code"] == "server_error" and output["retryable"] is True
    assert "sensitive-value" not in result.stdout + result.stderr
    assert result.stderr == "ERROR provider.failed\n" and len(calls) == 1


def test_truncated_cli_output_is_not_claimed_complete(workspace):
    def reply(path, payload):
        status, body = default_reply(path, payload)
        if path == "/api/chat":
            body["done_reason"] = "length"
        return status, body
    (workspace.root / "prompt.txt").write_text("hello", encoding="utf-8")
    with provider_server(reply) as (url, _):
        configure(workspace, url)
        result = invoke(workspace, "chat", "--file", "prompt.txt")
    assert result.returncode == 0 and json.loads(result.stdout)["status"] == "truncated"


def test_missing_prompt_has_safe_failure(workspace):
    result = invoke(workspace, "chat", "--file", "absent.txt")
    assert result.returncode == 1 and json.loads(result.stdout)["code"] == "invalid_request"
