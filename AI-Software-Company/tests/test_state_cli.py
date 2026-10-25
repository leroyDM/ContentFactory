import json
import os
import subprocess
import sys

import pytest


def invoke(workspace, action, *args):
    return subprocess.run([sys.executable, "-B", "-m", "ai_software_company", "state", action,
                           "--root", str(workspace.root), "--workspace", str(workspace.allowed_root), *args],
                          cwd=workspace.root, capture_output=True, text=True, encoding="utf-8", timeout=15)


@pytest.mark.acceptance
def test_state_lifecycle_across_cli_processes(workspace, state):
    snapshot = workspace.root / "snapshot.json"
    snapshot.write_text(state.to_json(), encoding="utf-8")
    validated = invoke(workspace, "validate", "--file", "snapshot.json")
    assert validated.returncode == 0, validated.stderr
    assert json.loads(validated.stdout)["status"] == "valid"
    assert not (workspace.root / ".company").exists()
    saved = invoke(workspace, "save", "--file", "snapshot.json")
    assert saved.returncode == 0, saved.stderr
    assert saved.stderr == "INFO state.saved\n"
    first = json.loads(saved.stdout)
    assert first["revision"] == 1
    listed = invoke(workspace, "list")
    assert listed.returncode == 0
    assert json.loads(listed.stdout)["projects"][0]["status"] == "NEW"
    shown = invoke(workspace, "show", "--id", "demo")
    assert shown.returncode == 0
    assert json.loads(shown.stdout) == first
    conflict = invoke(workspace, "save", "--file", "snapshot.json")
    assert conflict.returncode == 1
    assert "revision" in json.loads(conflict.stdout)["error"]
    first["tasks"][0]["status"] = "IN_PROGRESS"
    snapshot.write_text(json.dumps(first), encoding="utf-8")
    updated = invoke(workspace, "save", "--file", "snapshot.json")
    assert updated.returncode == 0
    assert json.loads(updated.stdout)["revision"] == 2
    assert json.loads(invoke(workspace, "show", "--id", "demo").stdout)["tasks"][0]["status"] == "IN_PROGRESS"


@pytest.mark.integration
def test_empty_list_and_missing_project_are_read_only(workspace):
    listed = invoke(workspace, "list")
    assert listed.returncode == 0
    assert json.loads(listed.stdout) == {"projects": []}
    missing = invoke(workspace, "show", "--id", "missing")
    assert missing.returncode == 1
    assert "Traceback" not in missing.stderr
    assert not (workspace.root / ".company").exists()


@pytest.mark.parametrize("content", [b'{"secret":"sensitive-value",', b"\xff", b"x" * 1048577],
                         ids=["json", "encoding", "oversized"])
def test_invalid_files_fail_without_creating_storage_or_exposing_values(workspace, content):
    (workspace.root / "invalid.json").write_bytes(content)
    result = invoke(workspace, "save", "--file", "invalid.json")
    assert result.returncode == 1
    assert "sensitive-value" not in result.stdout + result.stderr
    assert result.stderr == "ERROR state.failed\n"
    assert not (workspace.root / ".company").exists()


def test_utf8_bom_is_accepted_for_powershell_exports(workspace, state):
    (workspace.root / "snapshot.json").write_text(state.to_json(), encoding="utf-8-sig")
    assert invoke(workspace, "validate", "--file", "snapshot.json").returncode == 0


def test_external_input_file_is_rejected(workspace, state):
    outside = workspace.allowed_root / "external.json"
    outside.write_text(state.to_json(), encoding="utf-8")
    result = invoke(workspace, "save", "--file", str(outside))
    assert result.returncode == 1
    assert not (workspace.root / ".company").exists()


def test_missing_file_reports_domain_error(workspace):
    result = invoke(workspace, "validate", "--file", "missing.json")
    assert result.returncode == 1
    assert "readable UTF-8" in result.stdout
    assert "Traceback" not in result.stderr


def test_unicode_state_roundtrips_through_restricted_terminal(workspace, state):
    payload = json.loads(state.to_json())
    payload["project"]["name"] = "इतिहास परियोजना"
    (workspace.root / "snapshot.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    environment = os.environ.copy()
    environment["PYTHONIOENCODING"] = "ascii"
    result = subprocess.run([sys.executable, "-B", "-m", "ai_software_company", "state", "save",
                             "--root", str(workspace.root), "--workspace", str(workspace.allowed_root),
                             "--file", "snapshot.json"], cwd=workspace.root, env=environment,
                            capture_output=True, text=True, encoding="ascii", timeout=15)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["project"]["name"] == payload["project"]["name"]
