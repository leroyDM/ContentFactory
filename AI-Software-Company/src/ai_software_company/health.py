"""Offline, read-only foundation checks. No provider is loaded or contacted."""

from dataclasses import asdict, dataclass
import sys

from . import __version__
from .config import load_config
from .errors import CompanyError
from .workspace import Workspace


@dataclass(frozen=True)
class HealthCheck:
    name: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class HealthReport:
    checks: tuple[HealthCheck, ...]
    log_level: str = "INFO"

    @property
    def ok(self) -> bool:
        return bool(self.checks) and all(check.passed for check in self.checks)

    def to_dict(self) -> dict[str, object]:
        return {"status": "ok" if self.ok else "failed", "version": __version__,
                "checks": [asdict(check) for check in self.checks]}


def check_health(workspace: Workspace) -> HealthReport:
    """Check only implemented foundation capabilities, stopping at unsafe inputs."""
    supported = sys.version_info >= (3, 12)
    version = ".".join(str(part) for part in sys.version_info[:3])
    checks = [HealthCheck("python", supported, f"Python {version}; requires 3.12+.")]
    if not supported:
        return HealthReport(tuple(checks))
    try:
        workspace.validate()
    except CompanyError as error:
        checks.append(HealthCheck("workspace", False, str(error)))
        return HealthReport(tuple(checks))
    checks.append(HealthCheck("workspace", True, "Project identity, working directory, and root boundaries verified."))
    try:
        config = load_config(workspace.checked_path("company.toml"))
    except CompanyError as error:
        checks.append(HealthCheck("configuration", False, str(error)))
        return HealthReport(tuple(checks))
    checks.append(HealthCheck("configuration", True, "Configuration schema and logging level verified."))
    return HealthReport(tuple(checks), log_level=config.log_level)
