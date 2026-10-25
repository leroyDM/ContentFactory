"""Command-line entry point for foundation checks and project state."""

import argparse
from collections.abc import Sequence
import json
from pathlib import Path

from . import __version__
from .health import check_health
from .logging import EventLogger, LogEvent
from .workspace import Workspace
from .state.cli import add_state_parser, run_state_command
from .providers.cli import add_provider_parser, run_provider_command
from .runtime.cli import add_project_parser, run_project_command


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ai-company", description="AI Software Company local framework")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command")
    health = commands.add_parser("health", help="Check the local foundation without model calls or writes")
    health.add_argument("--root", required=True, type=Path, help="Expected standalone project root")
    health.add_argument("--workspace", required=True, type=Path, help="Authorized parent workspace")
    health.add_argument("--json", action="store_true", help="Write machine-readable results to stdout")
    add_state_parser(commands.add_parser("state", help="Validate, persist, and inspect project state"))
    add_provider_parser(commands.add_parser("provider", help="Inspect or call the configured local text model"))
    add_project_parser(commands.add_parser("project", help="Register, plan, approve, and run sequential project delivery"))
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0

    workspace = Workspace(args.root.absolute(), args.workspace.absolute())
    if args.command == "state":
        return run_state_command(args, workspace)
    if args.command == "provider":
        return run_provider_command(args, workspace)
    if args.command == "project":
        return run_project_command(args, workspace)
    report = check_health(workspace)
    EventLogger(report.log_level).emit(LogEvent.HEALTH_OK if report.ok else LogEvent.HEALTH_FAILED)
    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(f"Foundation health: {'OK' if report.ok else 'FAILED'}")
        for check in report.checks:
            print(f"  {'PASS' if check.passed else 'FAIL'} {check.name}: {check.detail}")
    return 0 if report.ok else 1
