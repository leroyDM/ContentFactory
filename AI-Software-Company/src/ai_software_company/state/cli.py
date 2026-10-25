"""State inspection and explicit snapshot persistence; no task execution."""

import argparse
import json
from pathlib import Path

from ..config import load_config
from ..errors import CompanyError, StateValidationError
from ..logging import EventLogger, LogEvent
from ..workspace import Workspace
from .models import MAX_STATE_BYTES, ProjectState
from .repository import StateRepository


def add_state_parser(parser: argparse.ArgumentParser) -> None:
    commands = parser.add_subparsers(dest="state_command", required=True)
    for action, help_text in (("validate", "Validate a snapshot without saving it"),
                              ("save", "Save a snapshot with revision protection"),
                              ("show", "Read a saved project snapshot"),
                              ("list", "List saved project statuses")):
        command = commands.add_parser(action, help=help_text)
        command.add_argument("--root", required=True, type=Path, help="Expected standalone framework root")
        command.add_argument("--workspace", required=True, type=Path, help="Authorized parent workspace")
        if action in ("validate", "save"):
            command.add_argument("--file", required=True, type=Path, help="UTF-8 snapshot JSON inside the framework root")
        if action == "show":
            command.add_argument("--id", required=True, help="Saved project identifier")


def _read_snapshot(workspace: Workspace, path: Path) -> ProjectState:
    target = workspace.checked_path(path)
    try:
        with target.open("rb") as stream:
            payload = stream.read(MAX_STATE_BYTES + 1)
        if len(payload) > MAX_STATE_BYTES:
            raise StateValidationError("Project state exceeds the 1 MiB limit.")
        return ProjectState.from_json(payload.decode("utf-8-sig"))
    except (OSError, UnicodeError):
        raise StateValidationError("State file must be readable UTF-8 JSON.") from None


def run_state_command(args: argparse.Namespace, workspace: Workspace) -> int:
    logger = EventLogger()
    try:
        config = load_config(workspace.checked_path("company.toml"))
        logger = EventLogger(config.log_level)
        repository = StateRepository(workspace)
        if args.state_command in ("validate", "save"):
            snapshot = _read_snapshot(workspace, args.file)
            if args.state_command == "validate":
                output = {"status": "valid", "project_id": snapshot.project.id, "revision": snapshot.revision}
                event = LogEvent.STATE_VALID
            else:
                output = repository.save(snapshot).to_dict()
                event = LogEvent.STATE_SAVED
        elif args.state_command == "show":
            output = repository.load(args.id).to_dict()
            event = LogEvent.STATE_READ
        else:
            output = {"projects": [{"id": item.project.id, "name": item.project.name,
                                     "status": item.project.status, "revision": item.revision}
                                    for item in repository.list_states()]}
            event = LogEvent.STATE_READ
        # Escaped JSON round-trips Unicode even on legacy Windows stdout encodings.
        print(json.dumps(output, ensure_ascii=True, indent=2))
        logger.emit(event)
        return 0
    except CompanyError as error:
        print(json.dumps({"status": "failed", "error": str(error)}))
        logger.emit(LogEvent.STATE_FAILED)
        return 1
