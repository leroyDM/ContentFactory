"""Local workspace identity and pre-write containment checks.

This is a cooperating-caller guard, not an operating-system sandbox. A caller
must use checked_path immediately before writing; hostile concurrent filesystem
changes require isolation in a future execution layer.
"""

from dataclasses import dataclass
import json
from pathlib import Path, PureWindowsPath
import tomllib

from .config import PROJECT_ID, MAX_CONFIG_BYTES
from .errors import WorkspaceError

MARKER_NAME = ".ai-company.json"


def _check_spelling(path: Path) -> None:
    """Reject traversal and Windows path aliases before resolving anything."""
    windows = PureWindowsPath(str(path))
    if windows.drive.startswith("\\\\") or (windows.drive and not windows.is_absolute()):
        raise WorkspaceError("Network, device, and drive-relative paths are not supported.")
    for part in path.parts:
        if part == path.anchor:
            continue
        if part == ".." or ":" in part or part.endswith((" ", ".")):
            raise WorkspaceError("Path contains traversal or ambiguous components.")
        if PureWindowsPath(part).is_reserved():
            raise WorkspaceError("Reserved device names are not supported.")


def _reject_links(path: Path) -> None:
    for component in (path, *path.parents):
        if component.is_symlink() or component.is_junction():
            raise WorkspaceError("Symbolic links and junctions are not allowed in guarded paths.")


def _read_identity_file(path: Path) -> str:
    _reject_links(path)
    with path.open("rb") as stream:
        data = stream.read(MAX_CONFIG_BYTES + 1)
    if len(data) > MAX_CONFIG_BYTES:
        raise WorkspaceError("Project identity metadata exceeds the size limit.")
    return data.decode("utf-8")


@dataclass(frozen=True)
class Workspace:
    """Explicit expected project root and the authorized parent workspace."""

    root: Path
    allowed_root: Path

    def validate(self) -> None:
        """Check roots, actual working directory, marker, and package identity."""
        try:
            for path in (self.root, self.allowed_root):
                if not isinstance(path, Path) or not path.is_absolute():
                    raise WorkspaceError("Workspace roots must be absolute paths.")
                _check_spelling(path)
                _reject_links(path)
                if not path.is_dir():
                    raise WorkspaceError("Workspace roots must be existing directories.")
            root = self.root.resolve(strict=True)
            allowed = self.allowed_root.resolve(strict=True)
            if root == allowed or not root.is_relative_to(allowed):
                raise WorkspaceError("Project root must be inside the authorized parent workspace.")
            cwd = Path.cwd()
            _reject_links(cwd)
            if not cwd.resolve(strict=True).is_relative_to(root):
                raise WorkspaceError("Working directory must be inside the expected project root.")

            marker = json.loads(_read_identity_file(root / MARKER_NAME))
            if (not isinstance(marker, dict)
                    or set(marker) != {"schema_version", "project_id"}
                    or type(marker["schema_version"]) is not int
                    or marker["schema_version"] != 1
                    or marker["project_id"] != PROJECT_ID):
                raise WorkspaceError("Project marker identity or schema is invalid.")
            metadata = tomllib.loads(_read_identity_file(root / "pyproject.toml"))
            project = metadata.get("project")
            if not isinstance(project, dict) or project.get("name") != PROJECT_ID:
                raise WorkspaceError("Package identity does not match AI Software Company.")
        except (OSError, ValueError, RuntimeError):
            raise WorkspaceError("Workspace or identity metadata is missing, unreadable, or invalid.") from None

    def checked_path(self, path: str | Path, *, for_write: bool = False) -> Path:
        """Return a contained, unaliased path after revalidating project identity."""
        self.validate()
        try:
            candidate = Path(path)
            _check_spelling(candidate)
            if not candidate.is_absolute():
                candidate = self.root / candidate
            _reject_links(candidate)
            resolved = candidate.resolve(strict=False)
            root = self.root.resolve(strict=True)
            if resolved == root or not resolved.is_relative_to(root):
                raise WorkspaceError("Target must be strictly inside the expected project root.")
            relative = resolved.relative_to(root)
            if for_write:
                if ".git" in {part.casefold() for part in relative.parts} or relative.parts[0].casefold() == MARKER_NAME:
                    raise WorkspaceError("Repository and identity metadata are protected from ordinary writes.")
                if resolved.is_file() and resolved.stat().st_nlink > 1:
                    raise WorkspaceError("Files with multiple hard links are not writable through this guard.")
            return resolved
        except (OSError, ValueError, RuntimeError):
            raise WorkspaceError("Target path cannot be safely resolved.") from None
