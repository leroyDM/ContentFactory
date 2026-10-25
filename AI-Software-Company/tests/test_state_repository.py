from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
import os
import sqlite3
import subprocess
import sys

import pytest

from ai_software_company.errors import StateConflictError, StateCorruptionError, StateNotFoundError, StateStorageError, StateValidationError, WorkspaceError
from ai_software_company.state.models import ProjectStatus, TaskStatus
from ai_software_company.state.repository import StateRepository


def test_missing_reads_create_nothing(workspace):
    repository = StateRepository(workspace)
    assert repository.list_states() == ()
    with pytest.raises(StateNotFoundError):
        repository.load("missing")
    assert not (workspace.root / ".company").exists()


def test_create_reload_update_and_stale_write(workspace, state):
    repository = StateRepository(workspace)
    first = repository.save(state)
    assert first.revision == 1
    assert state.revision == 0
    assert StateRepository(workspace).load("demo") == first
    updated = repository.save(replace(first, project=replace(first.project, status=ProjectStatus.EXECUTING),
                                      tasks=(replace(first.tasks[0], status=TaskStatus.DONE),)))
    assert updated.revision == 2
    with pytest.raises(StateConflictError):
        repository.save(first)
    assert repository.load("demo") == updated
    assert repository.list_states() == (updated,)


def test_multiple_projects_are_isolated_and_sorted(workspace, state):
    repository = StateRepository(workspace)
    second = replace(state, project=replace(state.project, id="z-project"))
    repository.save(second)
    repository.save(state)
    assert [item.project.id for item in repository.list_states()] == ["demo", "z-project"]
    assert repository.load("z-project").revision == 1


def test_nonzero_revision_cannot_create_project(workspace, state):
    repository = StateRepository(workspace)
    with pytest.raises(StateConflictError):
        repository.save(replace(state, revision=4))
    assert not (workspace.root / ".company").exists()
    assert repository.save(state).revision == 1


def test_invalid_save_does_not_create_storage(workspace):
    with pytest.raises(StateValidationError):
        StateRepository(workspace).save({"bad": "input"})
    assert not (workspace.root / ".company").exists()


@pytest.mark.parametrize("path", ["../outside.sqlite3", ".git/state.sqlite3", ".ai-company.json"])
def test_database_write_paths_are_guarded(workspace, state, path):
    with pytest.raises(WorkspaceError):
        StateRepository(workspace, path).save(state)
    assert not (workspace.allowed_root / "outside.sqlite3").exists()


def test_replaced_identity_prevents_state_changes(workspace, state):
    repository = StateRepository(workspace)
    repository.save(state)
    path = repository._path()
    before = path.read_bytes()
    (workspace.root / ".ai-company.json").write_text("{}")
    with pytest.raises(WorkspaceError):
        repository.save(state)
    assert path.read_bytes() == before


@pytest.mark.parametrize("suffix", ["", "-journal", "-wal", "-shm"])
def test_database_and_sidecar_hardlinks_are_rejected(workspace, state, suffix):
    outside = workspace.allowed_root / "retain.txt"
    outside.write_text("retain")
    directory = workspace.root / ".company"
    directory.mkdir()
    os.link(outside, directory / ("state.sqlite3" + suffix))
    with pytest.raises(WorkspaceError):
        StateRepository(workspace).save(state)
    assert outside.read_text() == "retain"


@pytest.mark.parametrize("content", [b"", b"not a database sensitive-value"])
def test_existing_empty_or_corrupt_storage_is_not_reset(workspace, state, content):
    path = workspace.root / ".company/state.sqlite3"
    path.parent.mkdir()
    path.write_bytes(content)
    with pytest.raises(StateCorruptionError) as error:
        StateRepository(workspace).save(state)
    assert "sensitive-value" not in str(error.value)
    assert path.read_bytes() == content


@pytest.mark.parametrize("damage", ["schema-version", "identity", "payload", "row-revision", "payload-project", "oversized", "table", "trigger"])
def test_damaged_saved_state_fails_closed(workspace, state, damage):
    repository = StateRepository(workspace)
    first = repository.save(state)
    path = repository._path()
    with sqlite3.connect(path) as connection:
        if damage == "schema-version":
            connection.execute("PRAGMA user_version=99")
        elif damage == "identity":
            connection.execute("PRAGMA application_id=0")
        elif damage == "payload":
            connection.execute("UPDATE projects SET payload='sensitive-value'")
        elif damage == "row-revision":
            connection.execute("UPDATE projects SET revision=7")
        elif damage == "payload-project":
            wrong = replace(first, project=replace(first.project, id="other"))
            connection.execute("UPDATE projects SET payload=?", (wrong.to_json(),))
        elif damage == "oversized":
            connection.execute("UPDATE projects SET payload=?", ("x" * 1048577,))
        elif damage == "table":
            connection.execute("ALTER TABLE projects ADD COLUMN unexpected TEXT")
        else:
            connection.execute("CREATE TRIGGER unexpected AFTER UPDATE ON projects BEGIN DELETE FROM projects; END")
    before = path.read_bytes()
    with pytest.raises(StateCorruptionError):
        repository.load("demo")
    with pytest.raises(StateCorruptionError):
        repository.save(first)
    assert path.read_bytes() == before


def test_failed_commit_rolls_back_previous_snapshot(workspace, state, monkeypatch):
    repository = StateRepository(workspace)
    first = repository.save(state)
    real_connect = sqlite3.connect

    class FailingCommit(sqlite3.Connection):
        def commit(self):
            raise sqlite3.OperationalError("injected sensitive-value")

    with monkeypatch.context() as patch:
        patch.setattr(sqlite3, "connect", lambda *args, **kwargs: real_connect(*args, **kwargs, factory=FailingCommit))
        with pytest.raises(StateStorageError) as error:
            repository.save(replace(first, project=replace(first.project, name="changed")))
        assert "sensitive-value" not in str(error.value)
    assert repository.load("demo") == first


@pytest.mark.integration
def test_concurrent_writers_cannot_lose_updates(workspace, state):
    first = StateRepository(workspace).save(state)

    def update(name):
        try:
            return StateRepository(workspace).save(replace(first, project=replace(first.project, name=name)))
        except StateConflictError:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(update, ["writer-one", "writer-two"]))
    assert sum(result is not None for result in results) == 1
    saved = StateRepository(workspace).load("demo")
    assert saved.revision == 2
    assert saved.project.name in {"writer-one", "writer-two"}


@pytest.mark.integration
def test_busy_database_reports_explicit_retry_error(workspace, state):
    repository = StateRepository(workspace)
    first = repository.save(state)
    connection = sqlite3.connect(repository._path(), isolation_level=None)
    try:
        connection.execute("BEGIN IMMEDIATE")
        with pytest.raises(StateStorageError, match="busy"):
            repository.save(first)
    finally:
        connection.close()
    assert repository.load("demo") == first


@pytest.mark.acceptance
def test_fresh_process_recovers_saved_state(workspace, state):
    saved = StateRepository(workspace).save(state)
    code = (
        "from pathlib import Path; from ai_software_company.workspace import Workspace; "
        "from ai_software_company.state.repository import StateRepository; "
        "p=Path.cwd(); print(StateRepository(Workspace(p,p.parent)).load('demo').to_json())"
    )
    result = subprocess.run([sys.executable, "-B", "-c", code], cwd=workspace.root,
                            capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == json.loads(saved.to_json())
