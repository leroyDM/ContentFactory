"""Sequential role state machine with durable checkpoints, bounded fixes, and recovery."""

from dataclasses import asdict, replace
from datetime import datetime, timezone

from ..errors import CompanyError
from ..execution.files import ExecutionError, FileTransaction, digest
from ..execution.local import LocalExecutor
from ..providers.errors import ProviderError
from ..state.models import MilestoneStatus, ProjectStatus, TaskStatus
from .agents import Agents
from .lock import exclusive
from .projects import Projects


class Orchestrator:
    def __init__(self, projects: Projects, agents: Agents, executor_factory=LocalExecutor) -> None:
        self.projects, self.agents, self.executor_factory = projects, agents, executor_factory

    def control(self, project_id: str, *, pause: bool) -> None:
        self.projects.managed(project_id)
        self.projects.save_json(project_id, 'control.json', {'paused': pause})

    def paused(self, project_id: str) -> bool:
        path = self.projects.artifact(project_id, 'control.json')
        if not path.exists():
            return False
        raw = self.projects.load_json(project_id, 'control.json')
        if set(raw) != {'paused'} or type(raw['paused']) is not bool:
            raise ExecutionError('Run control file is invalid.')
        return raw['paused']

    def status(self, project_id: str) -> dict:
        if not self.projects.artifact(project_id, 'run.json').exists():
            return {'status': self.projects.repository.load(project_id).project.status, 'tasks': {}}
        return self.projects.load_json(project_id, 'run.json')

    def _save(self, project_id: str, run: dict) -> None:
        run['updated_at'] = datetime.now(timezone.utc).isoformat()
        self.projects.save_json(project_id, 'run.json', run)
        # The run checkpoint is authoritative for recovery; the older snapshot is
        # a projection. A later invocation repairs a crash between the two writes.
        state = self.projects.repository.load(project_id)
        task_states = {key: TaskStatus.DONE if item['phase'] == 'DONE' else
                       TaskStatus.BLOCKED if item['phase'] == 'BLOCKED' else
                       TaskStatus.REVIEW if item['phase'] == 'REVIEW' else
                       TaskStatus.TESTING if item['phase'] in ('TEST_PLAN', 'TEST', 'ASSESS') else
                       TaskStatus.IN_PROGRESS if item['attempts'] else TaskStatus.TODO
                       for key, item in run['tasks'].items()}
        milestones = []
        for milestone in state.milestones:
            tasks = [task_states[item.id] for item in state.tasks if item.milestone_id == milestone.id]
            status = MilestoneStatus.COMPLETE if all(value == TaskStatus.DONE for value in tasks) else MilestoneStatus.IN_PROGRESS
            if any(value == TaskStatus.BLOCKED for value in tasks):
                status = MilestoneStatus.BLOCKED
            milestones.append(replace(milestone, status=status))
        status = ProjectStatus.MILESTONE_COMPLETE if run['status'] == 'COMPLETE' else ProjectStatus.BLOCKED if run['status'] == 'BLOCKED' else ProjectStatus.EXECUTING
        self.projects.repository.save(replace(state, project=replace(state.project, status=status),
            tasks=tuple(replace(task, status=task_states[task.id]) for task in state.tasks), milestones=tuple(milestones)))

    def run(self, project_id: str, *, max_steps: int = 1000, retry_blocked: bool = False, retry_feedback: str | None = None) -> dict:
        if retry_feedback is not None and (not retry_blocked or not isinstance(retry_feedback,str) or not 1 <= len(retry_feedback) <= 2000):
            raise ExecutionError('Operator feedback requires an explicit blocked retry and at most 2000 characters.')
        if type(max_steps) is not int or not 1 <= max_steps <= 1000:
            raise ExecutionError('Step limit must be 1–1000.')
        with exclusive(self.projects.artifact(project_id, 'run.lock')):
            plan = self.projects.plan(project_id)
            self.projects.require_approval(project_id, plan)
            managed = self.projects.managed(project_id)
            executor = self.executor_factory(managed)
            if self.projects.artifact(project_id, 'run.json').exists():
                run = self.projects.load_json(project_id, 'run.json')
                if run.get('version') != 1 or run.get('plan_digest') != plan.fingerprint or set(run.get('tasks', {})) != {item.task.id for item in plan.tasks}:
                    raise ExecutionError('Run checkpoint does not match the approved plan.')
                if (type(run.get('retry_generation',0)) is not int or not 0 <= run.get('retry_generation',0) < 10000
                    or run.get('evidence_prefix','attempts/plan-'+plan.fingerprint[:16]) != 'attempts/plan-'+plan.fingerprint[:16]):
                    raise ExecutionError('Run evidence namespace is invalid.')
                phases = {'ENGINEER', 'APPLY', 'REVIEW', 'TEST_PLAN', 'TEST', 'ASSESS', 'DONE', 'BLOCKED'}
                if any(not isinstance(item, dict) or item.get('phase') not in phases
                       or type(item.get('attempts')) is not int or not 0 <= item['attempts'] <= 3
                       or type(item.get('inflight')) is not bool or not isinstance(item.get('feedback'), list)
                       for item in run['tasks'].values()):
                    raise ExecutionError('Run checkpoint contains invalid task progress.')
            else:
                run = {'version': 1, 'plan_digest': plan.fingerprint, 'status': 'READY', 'active_task': None,
                       'tasks': {item.task.id: {'phase': 'ENGINEER', 'attempts': 0, 'feedback': [], 'inflight': False} for item in plan.tasks}}
                if self.projects.artifact(project_id,'history').exists():
                    run['evidence_prefix'] = 'attempts/plan-' + plan.fingerprint[:16]
            if retry_blocked:
                run['retry_generation'] = run.get('retry_generation', 0) + 1
                for item in run['tasks'].values():
                    if item['phase'] == 'BLOCKED':
                        item.update(phase='ENGINEER', attempts=0, inflight=False, model_errors=0)
                        if retry_feedback:
                            item['feedback'] = [retry_feedback]
                run['status'] = 'READY'
            for _ in range(max_steps):
                self.projects.require_approval(project_id, plan)
                if self.paused(project_id):
                    run['status'] = 'PAUSED'
                    self._save(project_id, run)
                    return run
                if all(item['phase'] == 'DONE' for item in run['tasks'].values()):
                    run.update(status='COMPLETE', active_task=None)
                    self._save(project_id, run)
                    self._report(project_id, run)
                    return run
                candidates = [item for item in plan.tasks if run['tasks'][item.task.id]['phase'] not in ('DONE', 'BLOCKED')
                              and all(run['tasks'][dep]['phase'] == 'DONE' for dep in item.task.dependencies)]
                if not candidates:
                    run['status'] = 'BLOCKED'
                    self._save(project_id, run)
                    self._report(project_id, run)
                    return run
                task = candidates[0]
                progress = run['tasks'][task.task.id]
                run.update(status='RUNNING', active_task=task.task.id)
                attempt_root = run.get('evidence_prefix','attempts') + (f"/retry-{run['retry_generation']}" if run.get('retry_generation') else '')
                directory = f"{attempt_root}/{task.task.id}/{progress['attempts']}"
                journal = self.projects.artifact(project_id, directory + '/files.json')
                if progress['inflight']:
                    if progress['phase'] == 'APPLY' and journal.exists():
                        result = FileTransaction(managed, journal).recover()
                        progress['phase'] = 'REVIEW' if result == 'applied' else 'ENGINEER'
                    elif progress['phase'] in ('TEST', 'ASSESS'):
                        progress.update(phase='BLOCKED', feedback=['Interrupted test run needs inspection; use explicit retry after checking side effects.'])
                    progress['inflight'] = False
                if progress['phase'] == 'BLOCKED':
                    self._save(project_id, run)
                    continue
                files = {name: managed.read(name) for name in task.files}
                context = {'task': asdict(task.task), 'files': files, 'feedback': progress['feedback'],
                    'validation': {'command_ids':list(task.commands),
                        'note':'Operator-approved prewritten tests exist outside this edit scope. The runner executes them; do not request adding tests to editable production files.'}}
                progress['inflight'] = True
                self._save(project_id, run)
                self.agents.last_response = None
                try:
                    phase = progress['phase']
                    if phase == 'ENGINEER':
                        if progress['attempts'] >= 3:
                            progress.update(phase='BLOCKED', feedback=['Three attempts exhausted; inspect evidence before explicit retry.'])
                        else:
                            progress['attempts'] += 1
                            self._save(project_id, run)
                            directory = f"{attempt_root}/{task.task.id}/{progress['attempts']}"
                            summary, changes = self.agents.engineer(context)
                            if set(changes) - set(task.files):
                                raise ExecutionError('Engineer proposal exceeded the approved file scope.')
                            expected = {name: None if content is None else digest(content.encode('utf-8')) for name, content in files.items()}
                            self.projects.save_json(project_id, directory + '/proposal.json', {'summary': summary, 'changes': changes, 'expected': expected})
                            progress['phase'] = 'APPLY'
                    elif phase == 'APPLY':
                        proposal = self.projects.load_json(project_id, directory + '/proposal.json')
                        FileTransaction(managed, journal).apply(proposal['changes'], proposal['expected'])
                        progress['phase'] = 'REVIEW'
                    elif phase == 'REVIEW':
                        result = self.agents.verdict('reviewer', context)
                        self.projects.save_json(project_id, directory + '/review.json', result)
                        progress['phase'] = 'TEST_PLAN' if result['verdict'] == 'PASS' else 'BLOCKED' if result['verdict'] == 'BLOCKED' else 'ENGINEER'
                        progress['feedback'] = result['findings']
                    elif phase == 'TEST_PLAN':
                        context['approved_commands'] = {name: list(plan.commands[name].argv) for name in task.commands}
                        result = self.agents.test_plan(context, task.commands)
                        self.projects.save_json(project_id, directory + '/test-plan.json', result)
                        progress['phase'] = 'TEST'
                    elif phase == 'TEST':
                        results = []
                        for name in task.commands:  # Every approved task check runs; model cannot skip one.
                            result = executor.run(plan.commands[name], cancelled=lambda: self.paused(project_id))
                            data = {'command_id': name, 'argv': list(plan.commands[name].argv), **asdict(result), 'ok': result.ok}
                            self.projects.save_json(project_id, directory + '/command-' + name + '.json', data)
                            results.append({**data, 'stdout': result.stdout[-1500:], 'stderr': result.stderr[-1500:]})
                            if not result.ok:
                                break
                        self.projects.save_json(project_id, directory + '/tests.json', {'results': results})
                        if results[-1]['cancelled']:
                            progress['phase'] = 'TEST'
                            run['status'] = 'PAUSED'
                        elif not all(item['ok'] for item in results):
                            progress.update(phase='ENGINEER', feedback=[json_summary(results)])
                        else:
                            progress['phase'] = 'ASSESS'
                    elif phase == 'ASSESS':
                        context['evidence'] = self.projects.load_json(project_id, directory + '/tests.json')
                        result = self.agents.verdict('tester', context)
                        self.projects.save_json(project_id, directory + '/assessment.json', result)
                        progress['phase'] = 'DONE' if result['verdict'] == 'PASS' else 'BLOCKED' if result['verdict'] == 'BLOCKED' else 'ENGINEER'
                        progress['feedback'] = result['findings']
                    else:
                        raise ExecutionError('Unknown persisted role phase.')
                except ProviderError as error:
                    progress['model_errors'] = progress.get('model_errors', 0) + 1
                    progress['feedback'] = [*progress['feedback'][-4:],str(error)]
                    if not error.retryable or progress['model_errors'] >= 3:
                        progress['phase'] = 'BLOCKED'
                except CompanyError as error:
                    progress['feedback'] = [str(error)]
                    # Scope, persistence and file failures are not retried blindly.
                    progress['phase'] = 'BLOCKED'
                if self.agents.last_response is not None:
                    self.projects.save_json(project_id,directory+'/response-'+self.agents.last_response['role']+'.json',self.agents.last_response)
                progress['inflight'] = False
                self._save(project_id, run)
                self._report(project_id, run)
            run['status'] = 'PAUSED' if self.paused(project_id) else 'READY'
            self._save(project_id, run)
            return run

    def _report(self, project_id: str, run: dict) -> None:
        from ..execution.files import atomic_bytes
        plan = self.projects.plan(project_id)
        tasks = {item.task.id:item for item in plan.tasks}
        lines = ['# Delivery checkpoint', '', f"Status: {run['status']}", f"Plan: {run['plan_digest']}", '',
                 '| Milestone | Task | Phase | Attempts |', '|---|---|---|---|']
        lines.extend(f"| {tasks[key].task.milestone_id} | {key} | {value['phase']} | {value['attempts']} |" for key, value in run['tasks'].items())
        lines += ['', '## Evidence and pending work', '']
        base = run.get('evidence_prefix','attempts') + (f"/retry-{run['retry_generation']}" if run.get('retry_generation') else '')
        for key,value in run['tasks'].items():
            lines += [f"### {key}", '', 'Approved file scope: '+', '.join(tasks[key].files),
                      'Required checks: '+', '.join(tasks[key].commands),
                      'Progress: '+('completed' if value['phase']=='DONE' else 'pending: '+value['phase'])]
            directory=f"{base}/{key}/{value['attempts']}"
            if self.projects.artifact(project_id,directory+'/files.json').exists():
                entries=self.projects.load_json(project_id,directory+'/files.json')['entries']
                lines += ['Journaled files: '+', '.join(item['path'] for item in entries)]
            if self.projects.artifact(project_id,directory+'/tests.json').exists():
                results=self.projects.load_json(project_id,directory+'/tests.json')['results']
                lines += [f"Test {item['command_id']}: exit {item['exit_code']}; passed={item['ok']}" for item in results]
            lines += ['Feedback/blockers: '+'; '.join(value['feedback']) if value['feedback'] else 'Feedback/blockers: none','']
        lines += ['', 'Detailed proposals, reviews, test commands and evidence are in the attempts directory.',
                  'Next: inspect blocked feedback, resume paused work, or review the completed milestone.']
        atomic_bytes(self.projects.artifact(project_id, 'CHECKPOINT.md'), ('\n'.join(lines) + '\n').encode('utf-8'))


def json_summary(results: list[dict]) -> str:
    import json
    return json.dumps(results, ensure_ascii=True)[-4000:]
