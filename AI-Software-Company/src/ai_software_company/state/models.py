"""Immutable, versioned project-state records with structural task validation."""

from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass, fields
from datetime import datetime
from enum import StrEnum
import json
from pathlib import Path
import re
from typing import Any

from ..errors import StateValidationError

MAX_STATE_BYTES = 1_048_576
SCHEMA_VERSION = 1


class ProjectStatus(StrEnum):
    NEW = "NEW"
    PLANNING = "PLANNING"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    APPROVED = "APPROVED"
    EXECUTING = "EXECUTING"
    REVIEW = "REVIEW"
    TESTING = "TESTING"
    MILESTONE_COMPLETE = "MILESTONE_COMPLETE"
    PLANNING_NEXT = "PLANNING_NEXT"
    RETRY = "RETRY"
    FIX_REQUIRED = "FIX_REQUIRED"
    BLOCKED = "BLOCKED"
    AWAITING_CEO = "AWAITING_CEO"


class MilestoneStatus(StrEnum):
    PLANNED = "PLANNED"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    APPROVED = "APPROVED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETE = "COMPLETE"
    BLOCKED = "BLOCKED"


class TaskStatus(StrEnum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    REVIEW = "REVIEW"
    TESTING = "TESTING"
    DONE = "DONE"
    FIX_REQUIRED = "FIX_REQUIRED"
    BLOCKED = "BLOCKED"


class ApprovalTarget(StrEnum):
    PROJECT = "PROJECT"
    MILESTONE = "MILESTONE"
    TASK = "TASK"


class ApprovalDecision(StrEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


def validate_id(value: str) -> None:
    if not isinstance(value, str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", value) is None:
        raise StateValidationError("Identifiers must be 1-64 letters, digits, dots, underscores, or hyphens, starting with a letter or digit.")


def _text(value: str) -> None:
    if not isinstance(value, str) or not value.strip() or len(value) > 4000 or "\x00" in value:
        raise StateValidationError("Text fields must contain 1-4000 characters and cannot contain NUL.")
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise StateValidationError("Text must be valid UTF-8.") from None


def _strings(values: tuple[str, ...], *, required: bool = True, identifiers: bool = False) -> None:
    if not isinstance(values, tuple) or len(values) > 1000 or (required and not values):
        raise StateValidationError("List fields must be immutable tuples with the required entries (maximum 1000).")
    for value in values:
        validate_id(value) if identifiers else _text(value)
    if len(set(values)) != len(values):
        raise StateValidationError("List fields cannot contain duplicate entries.")


def _timestamp(value: str) -> datetime:
    if not isinstance(value, str):
        raise StateValidationError("Approval times must be timezone-aware ISO 8601 strings.")
    try:
        result = datetime.fromisoformat(value)
        if result.tzinfo is None or result.utcoffset() is None:
            raise ValueError
        return result
    except ValueError:
        raise StateValidationError("Approval times must be timezone-aware ISO 8601 strings.") from None


@dataclass(frozen=True)
class Project:
    id: str
    name: str
    repository_path: str
    objective: str
    status: ProjectStatus = ProjectStatus.NEW

    def __post_init__(self) -> None:
        validate_id(self.id)
        for value in (self.name, self.repository_path, self.objective):
            _text(value)
        if not Path(self.repository_path).is_absolute() or ".." in Path(self.repository_path).parts:
            raise StateValidationError("Project repository path must be absolute without parent traversal.")
        if not isinstance(self.status, ProjectStatus):
            raise StateValidationError("Project status is invalid.")


@dataclass(frozen=True)
class Milestone:
    id: str
    title: str
    objective: str
    acceptance_criteria: tuple[str, ...]
    status: MilestoneStatus = MilestoneStatus.PLANNED

    def __post_init__(self) -> None:
        validate_id(self.id)
        _text(self.title)
        _text(self.objective)
        _strings(self.acceptance_criteria)
        if not isinstance(self.status, MilestoneStatus):
            raise StateValidationError("Milestone status is invalid.")


@dataclass(frozen=True)
class Task:
    id: str
    milestone_id: str
    objective: str
    scope: tuple[str, ...]
    acceptance_criteria: tuple[str, ...]
    definition_of_done: tuple[str, ...]
    dependencies: tuple[str, ...] = ()
    status: TaskStatus = TaskStatus.TODO

    def __post_init__(self) -> None:
        validate_id(self.id)
        validate_id(self.milestone_id)
        _text(self.objective)
        for values in (self.scope, self.acceptance_criteria, self.definition_of_done):
            _strings(values)
        _strings(self.dependencies, required=False, identifiers=True)
        if self.id in self.dependencies:
            raise StateValidationError("A task cannot depend on itself.")
        if not isinstance(self.status, TaskStatus):
            raise StateValidationError("Task status is invalid.")


@dataclass(frozen=True)
class Approval:
    id: str
    target_type: ApprovalTarget
    target_id: str
    requested_at: str
    decision: ApprovalDecision = ApprovalDecision.PENDING
    decided_by: str | None = None
    decided_at: str | None = None

    def __post_init__(self) -> None:
        validate_id(self.id)
        validate_id(self.target_id)
        if not isinstance(self.target_type, ApprovalTarget) or not isinstance(self.decision, ApprovalDecision):
            raise StateValidationError("Approval target or decision is invalid.")
        requested = _timestamp(self.requested_at)
        if self.decision is ApprovalDecision.PENDING:
            if self.decided_by is not None or self.decided_at is not None:
                raise StateValidationError("Pending approvals cannot have decision metadata.")
        else:
            _text(self.decided_by)
            if _timestamp(self.decided_at) < requested:
                raise StateValidationError("An approval decision cannot precede its request.")


@dataclass(frozen=True)
class ProjectState:
    project: Project
    milestones: tuple[Milestone, ...] = ()
    tasks: tuple[Task, ...] = ()
    approvals: tuple[Approval, ...] = ()
    revision: int = 0
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self) -> None:
        if type(self.schema_version) is not int or self.schema_version != SCHEMA_VERSION:
            raise StateValidationError("Unsupported project state schema version.")
        if type(self.revision) is not int or not 0 <= self.revision < 2**63 - 1:
            raise StateValidationError("State revision must be a nonnegative signed 64-bit integer.")
        if not isinstance(self.project, Project):
            raise StateValidationError("State requires a Project record.")
        for entries, kind in ((self.milestones, Milestone), (self.tasks, Task), (self.approvals, Approval)):
            if not isinstance(entries, tuple) or len(entries) > 1000 or any(not isinstance(item, kind) for item in entries):
                raise StateValidationError("State collections must contain at most 1000 typed immutable records.")
            if len({item.id for item in entries}) != len(entries):
                raise StateValidationError("Record identifiers must be unique within their collection.")
        milestones = {item.id for item in self.milestones}
        tasks = {item.id: item for item in self.tasks}
        for task in self.tasks:
            if task.milestone_id not in milestones or any(dep not in tasks for dep in task.dependencies):
                raise StateValidationError("Task references an unknown milestone or dependency.")
        incoming = {task.id: len(task.dependencies) for task in self.tasks}
        followers: dict[str, list[str]] = {task.id: [] for task in self.tasks}
        for task in self.tasks:
            for dependency in task.dependencies:
                followers[dependency].append(task.id)
        ready = deque(key for key, count in incoming.items() if count == 0)
        visited = 0
        while ready:
            visited += 1
            for follower in followers[ready.popleft()]:
                incoming[follower] -= 1
                if incoming[follower] == 0:
                    ready.append(follower)
        if visited != len(tasks):
            raise StateValidationError("Task dependencies contain a cycle.")
        targets = {ApprovalTarget.PROJECT: {self.project.id}, ApprovalTarget.MILESTONE: milestones,
                   ApprovalTarget.TASK: set(tasks)}
        if any(item.target_id not in targets[item.target_type] for item in self.approvals):
            raise StateValidationError("Approval references an unknown target.")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        payload = json.dumps(self.to_dict(), ensure_ascii=False, indent=2) + "\n"
        if len(payload.encode("utf-8")) > MAX_STATE_BYTES:
            raise StateValidationError("Project state exceeds the 1 MiB limit.")
        return payload

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> ProjectState:
        """Decode the exact schema; reject unknown/missing keys and coercion."""
        def record(kind: type, data: object, enums: dict[str, type[StrEnum]] | None = None,
                   arrays: tuple[str, ...] = ()) -> Any:
            if not isinstance(data, dict) or set(data) != {field.name for field in fields(kind)}:
                raise StateValidationError("State record contains missing or unsupported fields.")
            values = data.copy()
            for name, enum in (enums or {}).items():
                if not isinstance(values[name], str):
                    raise StateValidationError("State enum fields must be strings.")
                values[name] = enum(values[name])
            for name in arrays:
                if not isinstance(values[name], (list, tuple)):
                    raise StateValidationError("State list fields must be arrays.")
                values[name] = tuple(values[name])
            return kind(**values)

        try:
            if not isinstance(value, dict) or set(value) != {field.name for field in fields(cls)}:
                raise StateValidationError("State envelope contains missing or unsupported fields.")
            collections = (value["milestones"], value["tasks"], value["approvals"])
            if any(not isinstance(items, (list, tuple)) or len(items) > 1000 for items in collections):
                raise StateValidationError("State collections must be bounded arrays.")
            return cls(
                project=record(Project, value["project"], {"status": ProjectStatus}),
                milestones=tuple(record(Milestone, item, {"status": MilestoneStatus}, ("acceptance_criteria",)) for item in value["milestones"]),
                tasks=tuple(record(Task, item, {"status": TaskStatus}, ("scope", "acceptance_criteria", "definition_of_done", "dependencies")) for item in value["tasks"]),
                approvals=tuple(record(Approval, item, {"target_type": ApprovalTarget, "decision": ApprovalDecision}) for item in value["approvals"]),
                revision=value["revision"], schema_version=value["schema_version"],
            )
        except (TypeError, ValueError, OverflowError):
            raise StateValidationError("State contains invalid field values or types.") from None

    @classmethod
    def from_json(cls, payload: str) -> ProjectState:
        def unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
            result: dict[str, Any] = {}
            for key, value in pairs:
                if key in result:
                    raise StateValidationError("State JSON contains duplicate keys.")
                result[key] = value
            return result

        try:
            if not isinstance(payload, str) or len(payload.encode("utf-8")) > MAX_STATE_BYTES:
                raise StateValidationError("Project state must be UTF-8 JSON of at most 1 MiB.")
            return cls.from_dict(json.loads(payload, object_pairs_hook=unique_pairs))
        except (ValueError, UnicodeError, RecursionError):
            raise StateValidationError("Project state must contain valid UTF-8 JSON.") from None
