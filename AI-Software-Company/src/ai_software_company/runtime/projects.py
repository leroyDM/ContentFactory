"""Explicit registration, bounded inspection, and content-bound plan approvals."""

from dataclasses import replace
from datetime import datetime, timezone
import json
from pathlib import Path

from ..execution.files import MARKER, PROTECTED, ExecutionError, ManagedWorkspace, atomic_bytes
from ..state.models import Approval, ApprovalDecision, ApprovalTarget, MilestoneStatus, Project, ProjectState, ProjectStatus, validate_id
from ..state.repository import StateRepository
from ..workspace import Workspace, _check_spelling, _reject_links
from .plan import Plan, read_json
from .lock import exclusive


class Projects:
    def __init__(self, workspace: Workspace) -> None:
        self.workspace = workspace
        self.repository = StateRepository(workspace)

    def artifact(self, project_id: str, relative: str) -> Path:
        validate_id(project_id)
        return self.workspace.checked_path(Path('.company/projects') / project_id / relative, for_write=True)

    def save_json(self, project_id: str, relative: str, data: dict) -> None:
        atomic_bytes(self.artifact(project_id, relative), json.dumps(data, ensure_ascii=True, indent=2).encode('utf-8'))

    def load_json(self, project_id: str, relative: str) -> dict:
        path = self.artifact(project_id, relative)
        try:
            if path.stat().st_size > 12 * 1024 * 1024:
                raise ExecutionError('Project artifact exceeds its size limit.')
            return read_json(path.read_text(encoding='utf-8'),maximum=12*1024*1024)
        except OSError:
            raise ExecutionError('Project artifact is missing or unreadable.') from None

    def register(self, project_id: str, name: str, root: Path, objective: str) -> ProjectState:
        self.workspace.validate()
        root = root.absolute()
        _check_spelling(root)
        _reject_links(root)
        if (not root.is_dir() or root == self.workspace.allowed_root or not root.is_relative_to(self.workspace.allowed_root)
                or root.is_relative_to(self.workspace.root) or self.workspace.root.is_relative_to(root)):
            raise ExecutionError('Managed repository must be a separate existing directory inside the authorized workspace.')
        project = Project(project_id, name, str(root), objective)
        if any(state.project.id == project_id or Path(state.project.repository_path) == root for state in self.repository.list_states()):
            raise ExecutionError('Project ID or repository is already registered.')
        marker = root / MARKER
        if marker.exists():
            ManagedWorkspace(root, self.workspace.allowed_root, project_id).validate()
        else:
            # Exclusive creation never replaces an existing user marker.
            with marker.open('x', encoding='utf-8') as stream:
                json.dump({'schema_version': 1, 'project_id': project_id}, stream)
        return self.repository.save(ProjectState(project))

    def managed(self, project_id: str) -> ManagedWorkspace:
        state = self.repository.load(project_id)
        root = Path(state.project.repository_path)
        if root.is_relative_to(self.workspace.root) or self.workspace.root.is_relative_to(root):
            raise ExecutionError('Managed repository overlaps framework storage.')
        managed = ManagedWorkspace(root, self.workspace.allowed_root, project_id)
        managed.validate()
        return managed

    def inspect(self, project_id: str) -> dict:
        managed = self.managed(project_id)
        files = []
        skipped = 0
        pending = [managed.root]
        visited = 0
        while pending and len(files) < 300 and visited < 1000:
            directory = pending.pop()
            visited += 1
            for path in sorted(directory.iterdir()):
                name = path.name.casefold()
                if name in PROTECTED or name.startswith(('.env', '.company-write-')) or name in {'__pycache__', '.pytest_cache', 'node_modules', 'dist', 'build'} or path.is_symlink() or path.is_junction():
                    skipped += 1
                    continue
                if path.is_dir():
                    pending.append(path)
                elif path.is_file():
                    files.append({'path': path.relative_to(managed.root).as_posix(), 'bytes': path.stat().st_size})
                    if len(files) >= 300:
                        break
        report = {'project_id': project_id, 'files': files, 'skipped_entries': skipped,
                  'limited': bool(pending) or len(files) == 300}
        self.save_json(project_id, 'inspection.json', report)
        return report

    def set_plan(self, project_id: str, raw: dict) -> Plan:
        with exclusive(self.artifact(project_id,'run.lock')):
            return self._set_plan(project_id,raw)

    def _set_plan(self, project_id: str, raw: dict) -> Plan:
        state = self.repository.load(project_id)
        plan = Plan(raw, state.project)
        prior_run = None
        if self.artifact(project_id, 'run.json').exists():
            prior_run = self.load_json(project_id,'run.json')
            if prior_run.get('status') != 'COMPLETE':
                raise ExecutionError('Complete the active run before replacing its plan.')
            if prior_run.get('plan_digest') == plan.fingerprint:
                raise ExecutionError('This exact plan has already completed; propose new work.')
        managed = self.managed(project_id)
        for task in plan.tasks:
            for name in task.files:
                managed.checked_path(name, for_write=True)
        if prior_run is not None:
            archive = 'history/' + prior_run['plan_digest'] + '.json'
            if not self.artifact(project_id,archive).exists():
                self.save_json(project_id,archive,{'run':prior_run,'plan':self.load_json(project_id,'plan.json'),
                    'approval':self.load_json(project_id,'approval.json'),'snapshot':state.to_dict()})
        atomic_bytes(self.artifact(project_id, 'plan.json'), plan.to_json().encode('utf-8'))
        updated = replace(plan.state, project=replace(state.project, status=ProjectStatus.AWAITING_APPROVAL), revision=state.revision)
        self.repository.save(updated)
        self.save_json(project_id, 'approval.json', {'plan_digest': plan.fingerprint, 'approved': False})
        self.save_json(project_id, 'impact.json', {'plan_digest': plan.fingerprint,
            'files': sorted({path for task in plan.tasks for path in task.files}),
            'commands': sorted(plan.commands), 'milestones': len(plan.state.milestones), 'tasks': len(plan.tasks)})
        if prior_run is not None:
            self.artifact(project_id,'run.json').unlink()  # Completed checkpoint retained in history; evidence is never removed.
            self.save_json(project_id,'control.json',{'paused':False})
        return plan

    def plan(self, project_id: str) -> Plan:
        state = self.repository.load(project_id)
        return Plan(self.load_json(project_id, 'plan.json'), state.project)

    def approve(self, project_id: str, actor: str) -> dict:
        if not isinstance(actor, str) or not actor.strip() or len(actor) > 200:
            raise ExecutionError('Approval requires an actor label.')
        plan = self.plan(project_id)
        now = datetime.now(timezone.utc).isoformat()
        approval = {'approved': True, 'plan_digest': plan.fingerprint, 'actor': actor, 'at': now}
        state = self.repository.load(project_id)
        record = Approval('plan-' + plan.fingerprint[:16], ApprovalTarget.PROJECT, project_id, now,
                          ApprovalDecision.APPROVED, actor, now)
        self.repository.save(replace(state, project=replace(state.project, status=ProjectStatus.APPROVED),
            milestones=tuple(replace(item, status=MilestoneStatus.APPROVED) for item in state.milestones), approvals=(record,)))
        self.save_json(project_id, 'approval.json', approval)
        return approval

    def require_approval(self, project_id: str, plan: Plan) -> None:
        approval = self.load_json(project_id, 'approval.json')
        if approval.get('approved') is not True or approval.get('plan_digest') != plan.fingerprint:
            raise ExecutionError('The exact current plan needs approval before execution.')
