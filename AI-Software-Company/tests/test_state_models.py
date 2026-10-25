from dataclasses import FrozenInstanceError, replace
import json

import pytest

from ai_software_company.errors import StateValidationError
from ai_software_company.state.models import (
    Approval, ApprovalDecision, ApprovalTarget, Milestone, MilestoneStatus,
    Project, ProjectState, ProjectStatus, Task, TaskStatus,
)


def test_roundtrip_all_models_and_statuses(state):
    approved = replace(state.approvals[0], decision=ApprovalDecision.APPROVED,
                       decided_by="CEO", decided_at="2026-09-19T13:00:00+00:00")
    updated = replace(state, project=replace(state.project, status=ProjectStatus.EXECUTING),
                      milestones=(replace(state.milestones[0], status=MilestoneStatus.IN_PROGRESS),),
                      tasks=(replace(state.tasks[0], status=TaskStatus.REVIEW),), approvals=(approved,))
    assert ProjectState.from_json(updated.to_json()) == updated
    assert ProjectState.from_dict(updated.to_dict()) == updated
    with pytest.raises(FrozenInstanceError):
        updated.project.name = "mutate"


@pytest.mark.parametrize("changes", [
    {"objective": " "}, {"scope": ()}, {"acceptance_criteria": ()}, {"definition_of_done": ()},
    {"scope": ["mutable"]}, {"scope": ("duplicate", "duplicate")}, {"objective": "x" * 4001},
    {"dependencies": ("T1",)}, {"id": "../escape"}, {"id": ""}, {"id": "a" * 65},
    {"objective": "bad\x00text"}, {"objective": "bad\ud800text"}, {"status": "TODO"},
], ids=["objective", "scope", "criteria", "done", "mutable", "duplicate", "large", "self-dependency", "path-id", "empty-id", "large-id", "nul", "unicode", "enum"])
def test_incomplete_or_invalid_atomic_tasks_are_rejected(state, changes):
    with pytest.raises(StateValidationError):
        replace(state.tasks[0], **changes)


@pytest.mark.parametrize("field", ["milestones", "tasks", "approvals"])
def test_duplicate_record_ids_rejected(state, field):
    with pytest.raises(StateValidationError):
        replace(state, **{field: getattr(state, field) * 2})


def test_dependency_order_is_not_required_but_cycles_are_rejected(state):
    second = replace(state.tasks[0], id="T2", dependencies=("T1",))
    assert replace(state, tasks=(second, state.tasks[0])).tasks[0].id == "T2"
    first = replace(state.tasks[0], dependencies=("T2",))
    with pytest.raises(StateValidationError, match="cycle"):
        replace(state, tasks=(first, second))


@pytest.mark.parametrize("changes", [{"milestone_id": "unknown"}, {"dependencies": ("unknown",)}])
def test_unknown_task_references_rejected(state, changes):
    with pytest.raises(StateValidationError, match="unknown"):
        replace(state, tasks=(replace(state.tasks[0], **changes),))


@pytest.mark.parametrize("target,identifier", [(ApprovalTarget.PROJECT, "unknown"),
                                             (ApprovalTarget.MILESTONE, "unknown"),
                                             (ApprovalTarget.TASK, "unknown")])
def test_approval_targets_must_exist(state, target, identifier):
    with pytest.raises(StateValidationError, match="unknown"):
        replace(state, approvals=(replace(state.approvals[0], target_type=target, target_id=identifier),))


@pytest.mark.parametrize("changes", [
    {"requested_at": "2026-09-19"}, {"requested_at": "bad"},
    {"decision": ApprovalDecision.APPROVED}, {"decided_by": "CEO"},
    {"decision": ApprovalDecision.REJECTED, "decided_by": "CEO", "decided_at": "2026-09-18T12:00:00Z"},
    {"target_type": "TASK"},
], ids=["naive-time", "bad-time", "missing-decision", "pending-metadata", "time-order", "enum"])
def test_approval_decision_metadata(state, changes):
    with pytest.raises(StateValidationError):
        replace(state.approvals[0], **changes)


@pytest.mark.parametrize("field,value", [("revision", True), ("revision", -1), ("revision", 1.5),
                                       ("revision", 2**63), ("schema_version", True), ("schema_version", 2)])
def test_envelope_numbers_are_strict(state, field, value):
    with pytest.raises(StateValidationError):
        replace(state, **{field: value})


def test_project_repository_is_metadata_and_must_be_absolute(state):
    with pytest.raises(StateValidationError):
        replace(state.project, repository_path="relative/path")
    # A planned project need not exist yet; parsing grants it no filesystem access.
    assert ProjectState.from_json(state.to_json()).project.repository_path == state.project.repository_path


@pytest.mark.parametrize("mutation", ["unknown", "missing", "wrong-status", "wrong-list", "wrong-project"])
def test_exact_schema_rejects_unknown_missing_or_mistyped_fields(state, mutation):
    payload = json.loads(state.to_json())
    if mutation == "unknown":
        payload["secret"] = "sensitive-value"
    elif mutation == "missing":
        del payload["tasks"][0]["scope"]
    elif mutation == "wrong-status":
        payload["project"]["status"] = "sensitive-value"
    elif mutation == "wrong-list":
        payload["tasks"][0]["dependencies"] = "T2"
    else:
        payload["project"] = []
    with pytest.raises(StateValidationError) as error:
        ProjectState.from_dict(payload)
    assert "sensitive-value" not in str(error.value)


@pytest.mark.parametrize("payload", ['{"revision":0,"revision":1}', '{"bad":', '[]', '"secret"', 'x' * 1048577],
                         ids=["duplicate-keys", "malformed", "array", "string", "large"])
def test_json_envelope_rejection(payload):
    with pytest.raises(StateValidationError):
        ProjectState.from_json(payload)


def test_total_serialized_size_is_bounded(state):
    tasks = tuple(replace(state.tasks[0], id=f"T{index}", objective="x" * 4000) for index in range(300))
    with pytest.raises(StateValidationError, match="1 MiB"):
        replace(state, tasks=tasks).to_json()
