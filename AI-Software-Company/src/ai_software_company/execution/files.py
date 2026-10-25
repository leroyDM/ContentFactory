"""Managed repository identity and recoverable, optimistic text transactions."""

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from ..errors import CompanyError, WorkspaceError
from ..state.models import validate_id
from ..workspace import _check_spelling, _reject_links

MARKER = ".ai-company-project.json"
PROTECTED = frozenset({".git", ".company", ".venv", ".tools", ".agents", ".codex", MARKER})
MAX_FILE_BYTES = 262144


class ExecutionError(CompanyError):
    """Safe execution/file failure; no untrusted payload is included."""


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def atomic_bytes(path: Path, data: bytes) -> None:
    """Caller must guard the target immediately before calling."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix=".company-write-", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


@dataclass(frozen=True)
class ManagedWorkspace:
    root: Path
    allowed_root: Path
    project_id: str

    def validate(self) -> None:
        validate_id(self.project_id)
        try:
            for path in (self.root, self.allowed_root):
                if not path.is_absolute() or not path.is_dir():
                    raise WorkspaceError("Managed roots must be existing absolute directories.")
                _check_spelling(path)
                _reject_links(path)
            if self.root == self.allowed_root or not self.root.resolve().is_relative_to(self.allowed_root.resolve()):
                raise WorkspaceError("Managed root is outside the authorized parent.")
            marker = self.root / MARKER
            _reject_links(marker)
            if marker.stat().st_size > 4096 or marker.stat().st_nlink != 1:
                raise WorkspaceError("Managed identity marker is invalid.")
            if json.loads(marker.read_text(encoding="utf-8")) != {"schema_version": 1, "project_id": self.project_id}:
                raise WorkspaceError("Managed project identity does not match registration.")
        except (OSError, ValueError):
            raise WorkspaceError("Managed project identity is missing or unreadable.") from None

    def checked_path(self, value: str | Path, *, for_write: bool = False) -> Path:
        self.validate()
        try:
            path = Path(value)
            _check_spelling(path)
            path = path if path.is_absolute() else self.root / path
            _reject_links(path)
            resolved = path.resolve()
            if resolved == self.root.resolve() or not resolved.is_relative_to(self.root.resolve()):
                raise WorkspaceError("Managed target must stay inside its registered repository.")
            parts = resolved.relative_to(self.root.resolve()).parts
            if any(part.casefold() in PROTECTED or part.casefold().startswith('.env') for part in parts):
                raise WorkspaceError("Managed target is protected metadata or private configuration.")
            if for_write and resolved.exists() and (not resolved.is_file() or resolved.stat().st_nlink != 1):
                raise WorkspaceError("Managed write target must be an ordinary unlinked file.")
            return resolved
        except (OSError, ValueError, RuntimeError):
            raise WorkspaceError("Managed target cannot be safely resolved.") from None

    def read(self, value: str) -> str | None:
        path = self.checked_path(value)
        if not path.exists():
            return None
        try:
            with path.open('rb') as stream:
                data = stream.read(MAX_FILE_BYTES + 1)
            if len(data) > MAX_FILE_BYTES:
                raise ExecutionError("Managed text file exceeds its size limit.")
            return data.decode('utf-8')
        except (OSError, UnicodeError):
            raise ExecutionError("Managed text file is not readable UTF-8.") from None


class FileTransaction:
    """Durable before/after journal supplied in guarded framework storage.

    Recovery never overwrites an unknown third-party edit. New files are removed
    on rollback only when their current bytes equal this transaction's bytes.
    """

    def __init__(self, workspace: ManagedWorkspace, journal: Path) -> None:
        self.workspace, self.journal = workspace, journal

    def apply(self, changes: dict[str, str], expected: dict[str, str | None]) -> None:
        if not isinstance(changes, dict) or not 1 <= len(changes) <= 20 or set(changes) - set(expected):
            raise ExecutionError("File proposal is outside its approved scope.")
        entries = []
        paths = set()
        for name, content in changes.items():
            path = self.workspace.checked_path(name, for_write=True)
            if path in paths or not isinstance(content, str):
                raise ExecutionError("File proposal contains duplicate paths or invalid content.")
            paths.add(path)
            try:
                after = content.encode('utf-8')
            except UnicodeError:
                raise ExecutionError("File proposal must be valid UTF-8.") from None
            if len(after) > MAX_FILE_BYTES or '\x00' in content:
                raise ExecutionError("File proposal exceeds supported text limits.")
            before = self.workspace.read(name)
            before_hash = None if before is None else digest(before.encode('utf-8'))
            if before_hash != expected[name]:
                raise ExecutionError("File changed since inspection; proposal was not applied.")
            entries.append({'path': name, 'before': before, 'after': content})
        if self.journal.exists():
            raise ExecutionError("A file journal already exists; recover before applying again.")
        atomic_bytes(self.journal, json.dumps({'version': 1, 'entries': entries}).encode('utf-8'))
        try:
            for entry in entries:
                path = self.workspace.checked_path(entry['path'], for_write=True)
                current = self.workspace.read(entry['path'])
                if current != entry['before']:
                    raise ExecutionError("File changed during application; recovery is required.")
                atomic_bytes(path, entry['after'].encode('utf-8'))
        except (OSError, CompanyError):
            self.recover(rollback=True)
            raise ExecutionError("File application failed and was rolled back.") from None

    def recover(self, *, rollback: bool = False) -> str:
        try:
            if self.journal.stat().st_size > 12 * 1024 * 1024:
                raise ValueError
            payload = json.loads(self.journal.read_text(encoding='utf-8'))
            if payload.get('version') != 1 or not isinstance(payload.get('entries'), list) or not 1 <= len(payload['entries']) <= 20:
                raise ValueError
            entries = payload['entries']
            for entry in entries:
                if set(entry) != {'path', 'before', 'after'} or not isinstance(entry['after'], str) or not isinstance(entry['before'], (str, type(None))):
                    raise ValueError
                self.workspace.checked_path(entry['path'], for_write=True)
            current = [self.workspace.read(entry['path']) for entry in entries]
            if any(value not in (entry['before'], entry['after']) for entry, value in zip(entries, current)):
                raise ExecutionError("Recovery found external edits; inspect the preserved journal.")
            if not rollback and all(value == entry['after'] for entry, value in zip(entries, current)):
                return 'applied'
            for entry, value in zip(entries, current):
                path = self.workspace.checked_path(entry['path'], for_write=True)
                if value != entry['before']:
                    if entry['before'] is None:
                        path.unlink()
                    else:
                        atomic_bytes(path, entry['before'].encode('utf-8'))
            return 'rolled_back'
        except (OSError, ValueError, TypeError, KeyError):
            raise ExecutionError("File journal cannot be safely recovered.") from None
