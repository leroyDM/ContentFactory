"""Transactional, versioned snapshots in a workspace-contained SQLite database."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
import sqlite3

from ..errors import (
    StateConflictError, StateCorruptionError, StateNotFoundError, StateStorageError,
    StateValidationError,
)
from ..workspace import Workspace
from .models import MAX_STATE_BYTES, ProjectState, validate_id

APPLICATION_ID = 0x41495343  # AISC, identifies databases owned by this application.
DATABASE_VERSION = 1


class StateRepository:
    """A new connection/transaction per operation; no cached or global state."""

    def __init__(self, workspace: Workspace, database: str | Path = ".company/state.sqlite3") -> None:
        self.workspace = workspace
        self.database = Path(database)

    def _path(self) -> Path:
        # Guard sidecars too: SQLite may use these even though application code
        # only names the main database. Recheck on every operation.
        path = self.workspace.checked_path(self.database, for_write=True)
        for suffix in ("-journal", "-wal", "-shm"):
            self.workspace.checked_path(str(path) + suffix, for_write=True)
        return path

    @staticmethod
    def _schema(connection: sqlite3.Connection, *, initialize: bool) -> None:
        application = connection.execute("PRAGMA application_id").fetchone()[0]
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        objects = set(connection.execute("SELECT type, name FROM sqlite_master WHERE type IN ('table', 'view', 'trigger') AND name NOT LIKE 'sqlite_%'"))
        if initialize and application == 0 and version == 0 and not objects:
            connection.execute("CREATE TABLE projects (id TEXT PRIMARY KEY NOT NULL, revision INTEGER NOT NULL CHECK(revision > 0), payload TEXT NOT NULL)")
            connection.execute(f"PRAGMA application_id={APPLICATION_ID}")
            connection.execute(f"PRAGMA user_version={DATABASE_VERSION}")
            return
        if application != APPLICATION_ID or version != DATABASE_VERSION or objects != {("table", "projects")}:
            raise StateCorruptionError("State database identity or schema is unsupported; no reset was performed.")
        columns = [(row[1], row[2], row[3], row[5]) for row in connection.execute("PRAGMA table_info(projects)")]
        if columns != [("id", "TEXT", 1, 1), ("revision", "INTEGER", 1, 0), ("payload", "TEXT", 1, 0)]:
            raise StateCorruptionError("State database table schema is invalid.")

    @contextmanager
    def _connection(self, *, write: bool) -> Iterator[sqlite3.Connection]:
        connection = None
        try:
            path = self._path()
            initialize = not path.exists()
            if not write and initialize:
                raise StateNotFoundError("No saved project state exists.")
            if write:
                path.parent.mkdir(parents=True, exist_ok=True)
                path = self._path()
            mode = "rwc" if write else "ro"
            connection = sqlite3.connect(f"{path.as_uri()}?mode={mode}", uri=True, timeout=2, isolation_level=None)
            connection.execute("PRAGMA trusted_schema=OFF")
            connection.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            self._schema(connection, initialize=write and initialize)
            yield connection
            if write:
                connection.commit()
        except sqlite3.Error as error:
            code = getattr(error, "sqlite_errorcode", 0) & 0xFF
            if code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise StateStorageError("State database is busy; retry after the other writer finishes.") from None
            if code in (sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB):
                raise StateCorruptionError("State database is corrupt or unreadable; no reset was performed.") from None
            raise StateStorageError("State database operation failed; the transaction was not committed.") from None
        except OSError:
            raise StateStorageError("State database path is unavailable.") from None
        finally:
            if connection is not None:
                # close rolls back any uncommitted transaction, including domain
                # validation errors, stale writers, and failed commits.
                connection.close()

    @staticmethod
    def _read(connection: sqlite3.Connection, project_id: str) -> ProjectState:
        row = connection.execute("SELECT revision, length(CAST(payload AS BLOB)) FROM projects WHERE id=?", (project_id,)).fetchone()
        if row is None:
            raise StateNotFoundError("Project state was not found.")
        revision, size = row
        if type(revision) is not int or revision < 1 or type(size) is not int or size > MAX_STATE_BYTES:
            raise StateCorruptionError("Stored project state exceeds its schema or size bounds.")
        payload = connection.execute("SELECT payload FROM projects WHERE id=?", (project_id,)).fetchone()[0]
        try:
            state = ProjectState.from_json(payload)
        except StateValidationError:
            raise StateCorruptionError("Stored project state is invalid; no reset was performed.") from None
        if state.project.id != project_id or state.revision != revision:
            raise StateCorruptionError("Stored project identity or revision is inconsistent.")
        return state

    def load(self, project_id: str) -> ProjectState:
        """Read one snapshot without creating storage or changing its revision."""
        validate_id(project_id)
        with self._connection(write=False) as connection:
            return self._read(connection, project_id)

    def list_states(self) -> tuple[ProjectState, ...]:
        """Read all snapshots in ID order within one consistent read transaction."""
        if not self._path().exists():
            return ()
        with self._connection(write=False) as connection:
            ids = connection.execute("SELECT id FROM projects ORDER BY id").fetchall()
            return tuple(self._read(connection, row[0]) for row in ids)

    def save(self, state: ProjectState) -> ProjectState:
        """Create at revision 0, or compare-and-swap an existing saved revision."""
        if not isinstance(state, ProjectState):
            raise StateValidationError("Saving requires a validated ProjectState.")
        # Revalidate the whole snapshot before any directory/database writes.
        state = ProjectState.from_json(state.to_json())
        if state.revision != 0 and not self._path().exists():
            raise StateConflictError("A new project requires revision 0; no storage was created.")
        with self._connection(write=True) as connection:
            try:
                current = self._read(connection, state.project.id)
            except StateNotFoundError:
                current = None
            expected = current.revision if current is not None else 0
            if state.revision != expected:
                raise StateConflictError("State revision is stale; load the current snapshot before saving.")
            saved = replace(state, revision=expected + 1)
            payload = saved.to_json()
            if current is None:
                connection.execute("INSERT INTO projects(id, revision, payload) VALUES (?, ?, ?)",
                                   (saved.project.id, saved.revision, payload))
            else:
                cursor = connection.execute("UPDATE projects SET revision=?, payload=? WHERE id=? AND revision=?",
                                            (saved.revision, payload, saved.project.id, expected))
                if cursor.rowcount != 1:
                    raise StateConflictError("State revision changed before saving.")
        return saved
