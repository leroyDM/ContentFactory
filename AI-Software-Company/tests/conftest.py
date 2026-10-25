import json

import pytest

from ai_software_company.workspace import Workspace
from ai_software_company.state.models import Approval, ApprovalTarget, Milestone, Project, ProjectState, Task


def pytest_addoption(parser):
    parser.addoption("--run-live", action="store_true", default=False, help="Run tests against installed local Ollama/Qwen3")


def pytest_collection_modifyitems(config, items):
    if not config.getoption("--run-live"):
        for item in items:
            if "live" in item.keywords:
                item.add_marker(pytest.mark.skip(reason="Real-model test requires --run-live"))


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    root = tmp_path / "AI-Software-Company"
    root.mkdir()
    (root / ".ai-company.json").write_text(json.dumps({"schema_version": 1, "project_id": "ai-software-company"}), encoding="utf-8")
    (root / "pyproject.toml").write_text('[project]\nname="ai-software-company"', encoding="utf-8")
    (root / "company.toml").write_text('[project]\nid="ai-software-company"\n[logging]\nlevel="INFO"', encoding="utf-8")
    monkeypatch.chdir(root)
    return Workspace(root, tmp_path)


@pytest.fixture
def state(workspace):
    project = Project("demo", "Demo", str(workspace.allowed_root / "Managed"), "Demonstrate persisted state")
    milestone = Milestone("M1", "First milestone", "Deliver one capability", ("Acceptance passes",))
    task = Task("T1", "M1", "Create one result", ("One module",), ("Result is correct",), ("Tests pass",))
    approval = Approval("A1", ApprovalTarget.MILESTONE, "M1", "2026-09-19T12:00:00+00:00")
    return ProjectState(project, (milestone,), (task,), (approval,))
