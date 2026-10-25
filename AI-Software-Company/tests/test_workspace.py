import json
import os
from pathlib import Path
import subprocess

import pytest

from ai_software_company.errors import WorkspaceError
from ai_software_company.workspace import Workspace


def test_valid_workspace_and_new_nested_write(workspace):
    workspace.validate()
    target = workspace.checked_path("output/check.txt", for_write=True)
    target.parent.mkdir()
    target.write_text("ok", encoding="utf-8")
    assert target.read_text() == "ok"


def test_wrong_working_directory_is_rejected(workspace, monkeypatch):
    monkeypatch.chdir(workspace.allowed_root)
    with pytest.raises(WorkspaceError, match="Working directory"):
        workspace.checked_path("bad.txt", for_write=True).write_text("bad")
    assert not (workspace.root / "bad.txt").exists()


def test_descendant_working_directory_is_allowed(workspace, monkeypatch):
    nested = workspace.root / "src"
    nested.mkdir()
    monkeypatch.chdir(nested)
    assert workspace.checked_path("company.toml") == workspace.root / "company.toml"


@pytest.mark.parametrize("name", ["../escape.txt", "output/../../escape.txt", ".git/config", ".GIT/config",
                                  ".ai-company.json", "NUL", "CON.txt", "file:stream", "name.", "name ", "C:relative", "."],
                         ids=["parent", "nested-parent", "git", "git-case", "identity", "device", "device-extension", "stream", "dot", "space", "drive-relative", "root"])
def test_unsafe_targets_are_rejected_before_write(workspace, name):
    with pytest.raises(WorkspaceError):
        workspace.checked_path(name, for_write=True).write_text("bad")
    assert not (workspace.allowed_root / "escape.txt").exists()


def test_absolute_sibling_and_prefix_collision_rejected(workspace):
    sibling = workspace.allowed_root / "AI-Software-Company-other"
    sibling.mkdir()
    with pytest.raises(WorkspaceError):
        workspace.checked_path(sibling / "bad.txt", for_write=True).write_text("bad")
    assert list(sibling.iterdir()) == []


@pytest.mark.parametrize("marker", [{"schema_version": True, "project_id": "ai-software-company"},
                                   {"schema_version": 1, "project_id": "HistoryForge"},
                                   {"schema_version": 2, "project_id": "ai-software-company"},
                                   {}, [], {"schema_version": 1, "project_id": "ai-software-company", "token": "sensitive-value"}])
def test_invalid_identity_markers(workspace, marker):
    (workspace.root / ".ai-company.json").write_text(json.dumps(marker))
    with pytest.raises(WorkspaceError) as error:
        workspace.validate()
    assert "sensitive-value" not in str(error.value)


@pytest.mark.parametrize("name,content", [(".ai-company.json", b"broken sensitive-value"),
                                          (".ai-company.json", b"x" * 65537),
                                          ("pyproject.toml", b'[project]\nname="wrong"'),
                                          ("pyproject.toml", b'project="wrong"'),
                                          ("pyproject.toml", b"\xff")],
                         ids=["json", "large", "package-id", "package-table", "encoding"])
def test_bad_metadata_is_rejected_without_echo(workspace, name, content):
    (workspace.root / name).write_bytes(content)
    with pytest.raises(WorkspaceError) as error:
        workspace.validate()
    assert "sensitive-value" not in str(error.value)


def test_missing_marker(workspace):
    (workspace.root / ".ai-company.json").unlink()
    with pytest.raises(WorkspaceError):
        workspace.validate()


def test_root_must_be_absolute_and_within_allowed_parent(workspace):
    with pytest.raises(WorkspaceError):
        Workspace(Path("."), workspace.allowed_root).validate()
    with pytest.raises(WorkspaceError):
        Workspace(workspace.root, workspace.root).validate()
    outside = workspace.allowed_root / "other"
    outside.mkdir()
    with pytest.raises(WorkspaceError):
        Workspace(workspace.root, outside).validate()


def test_identity_is_rechecked_before_each_write(workspace):
    workspace.validate()
    (workspace.root / ".ai-company.json").write_text("{}")
    with pytest.raises(WorkspaceError):
        workspace.checked_path("bad.txt", for_write=True).write_text("bad")
    assert not (workspace.root / "bad.txt").exists()


def test_hard_link_to_sibling_cannot_be_overwritten(workspace):
    outside = workspace.allowed_root / "outside.txt"
    outside.write_text("retain")
    alias = workspace.root / "alias.txt"
    os.link(outside, alias)
    with pytest.raises(WorkspaceError, match="hard links"):
        workspace.checked_path(alias, for_write=True).write_text("bad")
    assert outside.read_text() == "retain"


@pytest.mark.integration
def test_directory_link_escape_is_rejected(workspace):
    outside = workspace.allowed_root / "outside"
    outside.mkdir()
    alias = workspace.root / "alias"
    if os.name == "nt":
        # All paths are pytest-owned temporary paths. Never remove through the link.
        result = subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(alias), str(outside)],
                                capture_output=True, text=True, timeout=10)
        assert result.returncode == 0, result.stderr
    else:
        alias.symlink_to(outside, target_is_directory=True)
    try:
        with pytest.raises(WorkspaceError, match="links and junctions"):
            workspace.checked_path(alias / "bad.txt", for_write=True).write_text("bad")
        assert list(outside.iterdir()) == []
    finally:
        # rmdir on a Windows junction removes only the link, not its target.
        if os.name == "nt":
            alias.rmdir()
        else:
            alias.unlink()
