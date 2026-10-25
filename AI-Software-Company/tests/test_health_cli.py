import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

import pytest

from ai_software_company import health
from ai_software_company.health import check_health


def run_cli(workspace, *args, cwd=None):
    return subprocess.run([sys.executable, "-B", "-m", "ai_software_company", *args],
                          cwd=cwd or workspace.root, capture_output=True, text=True, timeout=15)


def test_health_never_uses_network(workspace, monkeypatch):
    def reject_network(*args, **kwargs):
        raise AssertionError("Health attempted network access")
    monkeypatch.setattr(socket, "socket", reject_network)
    report = check_health(workspace)
    assert report.ok
    assert {check.name for check in report.checks} == {"python", "workspace", "configuration"}


def test_unsupported_python_fails_before_workspace_access(workspace, monkeypatch):
    monkeypatch.setattr(health.sys, "version_info", (3, 11, 9))
    (workspace.root / ".ai-company.json").unlink()
    report = check_health(workspace)
    assert not report.ok
    assert len(report.checks) == 1
    assert report.checks[0].name == "python"


@pytest.mark.integration
def test_cli_help_and_version(workspace):
    help_result = run_cli(workspace)
    assert help_result.returncode == 0
    assert "health" in help_result.stdout
    assert "Traceback" not in help_result.stderr
    version = run_cli(workspace, "--version")
    assert version.returncode == 0
    assert version.stdout.strip() == "0.1.0"


@pytest.mark.acceptance
def test_health_cli_json_is_read_only_and_successful(workspace):
    def snapshot():
        return {str(path.relative_to(workspace.root)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in workspace.root.rglob("*") if path.is_file()}
    before = snapshot()
    result = run_cli(workspace, "health", "--root", str(workspace.root),
                     "--workspace", str(workspace.allowed_root), "--json")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["status"] == "ok"
    assert result.stderr == "INFO health.ok\n"
    assert snapshot() == before


@pytest.mark.acceptance
def test_cli_rejects_wrong_working_directory(workspace):
    result = run_cli(workspace, "health", "--root", str(workspace.root),
                     "--workspace", str(workspace.allowed_root), "--json", cwd=workspace.allowed_root)
    assert result.returncode == 1
    data = json.loads(result.stdout)
    assert data["status"] == "failed"
    assert data["checks"][-1]["name"] == "workspace"
    assert "Traceback" not in result.stderr


@pytest.mark.acceptance
def test_invalid_configuration_does_not_leak_to_output(workspace, monkeypatch):
    monkeypatch.setenv("API_TOKEN", "sensitive-value")
    (workspace.root / "company.toml").write_text('[project]\nid="ai-software-company"\n[logging]\nlevel="sensitive-value"')
    result = run_cli(workspace, "health", "--root", str(workspace.root),
                     "--workspace", str(workspace.allowed_root), "--json")
    assert result.returncode == 1
    assert json.loads(result.stdout)["checks"][-1]["name"] == "configuration"
    assert "sensitive-value" not in result.stdout + result.stderr
    assert result.stderr == "ERROR health.failed\n"


@pytest.mark.integration
def test_cli_respects_configured_log_level(workspace):
    (workspace.root / "company.toml").write_text('[project]\nid="ai-software-company"\n[logging]\nlevel="ERROR"')
    result = run_cli(workspace, "health", "--root", ".", "--workspace", str(workspace.allowed_root))
    assert result.returncode == 0
    assert "Foundation health: OK" in result.stdout
    assert result.stderr == ""


@pytest.mark.integration
def test_cli_requires_explicit_authority(workspace):
    result = run_cli(workspace, "health", "--root", str(workspace.root))
    assert result.returncode == 2
    assert "--workspace" in result.stderr


@pytest.mark.integration
def test_installed_console_entry_point(workspace):
    entry = Path(sys.executable).parent / ("ai-company.exe" if os.name == "nt" else "ai-company")
    result = subprocess.run([str(entry), "health", "--root", str(workspace.root),
                             "--workspace", str(workspace.allowed_root), "--json"],
                            cwd=workspace.root, capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["status"] == "ok"
