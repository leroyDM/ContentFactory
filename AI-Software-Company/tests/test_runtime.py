from dataclasses import replace
import json
import subprocess
import sys

import pytest

from ai_software_company.execution.files import ExecutionError
from ai_software_company.providers import ChatResponse
from ai_software_company.runtime.agents import Agents
from ai_software_company.runtime.lock import exclusive
from ai_software_company.runtime.orchestrator import Orchestrator
from ai_software_company.runtime.projects import Projects


class ScriptedProvider:
    def __init__(self, *, wrong=0, review_fix=0, outside=False):
        self.calls = []
        self.wrong, self.review_fix, self.outside = wrong, review_fix, outside

    def chat(self, request):
        assert request.json_mode
        system = request.messages[0].content
        context = json.loads(request.messages[1].content)
        if 'Implement exactly' in system:
            role = 'engineer'
            value = 0 if self.wrong else 4
            self.wrong = max(0, self.wrong - 1)
            result = {'summary': 'Implement answer', 'files': [{'path': '../outside.py' if self.outside else 'answer.py', 'content': f'answer = {value}\n'}]}
        elif 'Review the supplied' in system:
            role = 'reviewer'
            result = {'verdict': 'FIX_REQUIRED' if self.review_fix else 'PASS', 'findings': ['Fix acceptance.'] if self.review_fix else []}
            self.review_fix = max(0, self.review_fix - 1)
        elif 'Plan acceptance' in system:
            role = 'test_planner'
            result = {'commands': ['test'], 'checks': ['Answer equals 4']}
        else:
            role = 'tester'
            assert all(item['ok'] for item in context['evidence']['results'])
            result = {'verdict': 'PASS', 'findings': []}
        self.calls.append(role)
        return ChatResponse('scripted', 'fixture', json.dumps(result))


@pytest.fixture
def registered(workspace):
    root = workspace.allowed_root / 'Managed'
    root.mkdir()
    projects = Projects(workspace)
    projects.register('demo', 'Demo', root, 'Implement a verifiable answer')
    return projects, root


def raw_plan():
    return {'version': 1, 'project_id': 'demo',
        'commands': {'test': {'argv': [sys.executable, '-c', 'import answer; assert answer.answer == 4'], 'timeout_seconds': 10}},
        'milestones': [{'id': 'M1', 'title': 'Answer', 'objective': 'Working answer', 'acceptance_criteria': ['Answer equals 4']}],
        'tasks': [{'id': 'T1', 'milestone_id': 'M1', 'objective': 'Implement answer', 'files': ['answer.py'],
                   'acceptance_criteria': ['Answer equals 4'], 'definition_of_done': ['Approved tests pass'], 'dependencies': [], 'commands': ['test']}]}


def prepare(registered, provider=None):
    projects, root = registered
    plan = projects.set_plan('demo', raw_plan())
    projects.approve('demo', 'test owner')
    provider = provider or ScriptedProvider()
    return projects, root, provider, Orchestrator(projects, Agents(provider))


@pytest.mark.acceptance
def test_approved_delivery_runs_real_command_and_persists_evidence(registered):
    projects, root, provider, runner = prepare(registered)
    result = runner.run('demo')
    assert result['status'] == 'COMPLETE' and result['tasks']['T1']['phase'] == 'DONE'
    assert (root / 'answer.py').read_text() == 'answer = 4\n'
    assert provider.calls == ['engineer', 'reviewer', 'test_planner', 'tester']
    evidence = projects.load_json('demo', 'attempts/T1/1/command-test.json')
    assert evidence['exit_code'] == 0 and evidence['ok'] is True
    state = projects.repository.load('demo')
    assert state.tasks[0].status == 'DONE' and state.milestones[0].status == 'COMPLETE'
    assert runner.run('demo')['status'] == 'COMPLETE' and len(provider.calls) == 4


def test_failed_test_causes_bounded_real_fix_loop(registered):
    projects, root, provider, runner = prepare(registered, ScriptedProvider(wrong=1))
    result = runner.run('demo')
    assert result['status'] == 'COMPLETE' and result['tasks']['T1']['attempts'] == 2
    assert projects.load_json('demo', 'attempts/T1/1/command-test.json')['exit_code'] != 0
    assert projects.load_json('demo', 'attempts/T1/2/command-test.json')['exit_code'] == 0


def test_review_fix_happens_before_testing(registered):
    projects, _, provider, runner = prepare(registered, ScriptedProvider(review_fix=1))
    assert runner.run('demo')['status'] == 'COMPLETE'
    assert provider.calls[:4] == ['engineer', 'reviewer', 'engineer', 'reviewer']
    assert not projects.artifact('demo', 'attempts/T1/1/command-test.json').exists()


def test_three_failures_escalate_without_false_completion(registered):
    projects, _, provider, runner = prepare(registered, ScriptedProvider(wrong=20))
    result = runner.run('demo')
    assert result['status'] == 'BLOCKED' and result['tasks']['T1']['attempts'] == 3
    assert provider.calls.count('engineer') == 3
    assert projects.repository.load('demo').tasks[0].status == 'BLOCKED'


def test_explicit_retry_preserves_failed_evidence(registered):
    projects, _, provider, runner = prepare(registered, ScriptedProvider(wrong=20))
    assert runner.run('demo')['status']=='BLOCKED'
    old=projects.artifact('demo','attempts/T1/1/command-test.json').read_bytes()
    provider.wrong=0
    assert runner.run('demo',retry_blocked=True,retry_feedback='Inspected command failure; correct the result.')['status']=='COMPLETE'
    assert projects.artifact('demo','attempts/T1/1/command-test.json').read_bytes()==old
    assert projects.load_json('demo','attempts/retry-1/T1/1/command-test.json')['ok']


def test_new_plan_after_completion_archives_history_and_requires_new_approval(registered):
    projects, _, provider, runner = prepare(registered)
    assert runner.run('demo')['status']=='COMPLETE'
    old_plan=projects.plan('demo')
    old=projects.artifact('demo','attempts/T1/1/command-test.json').read_bytes()
    raw=raw_plan()
    raw['tasks'][0]['objective']='Verify the answer in a new approved milestone'
    plan=projects.set_plan('demo',raw)
    assert projects.load_json('demo','history/'+old_plan.fingerprint+'.json')['run']['status']=='COMPLETE'
    with pytest.raises(ExecutionError,match='approval'):
        runner.run('demo')
    projects.approve('demo','Owner')
    assert runner.run('demo')['status']=='COMPLETE'
    assert projects.load_json('demo','attempts/plan-'+plan.fingerprint[:16]+'/T1/1/command-test.json')['ok']
    assert projects.artifact('demo','attempts/T1/1/command-test.json').read_bytes()==old


def test_active_run_plan_cannot_be_replaced(registered):
    projects, _, _, runner=prepare(registered)
    runner.run('demo',max_steps=1)
    with pytest.raises(ExecutionError,match='active run'):
        projects.set_plan('demo',raw_plan())


def test_unapproved_and_modified_plans_never_execute(registered):
    projects, root = registered
    provider = ScriptedProvider()
    runner = Orchestrator(projects, Agents(provider))
    projects.set_plan('demo', raw_plan())
    with pytest.raises(ExecutionError, match='approval'):
        runner.run('demo')
    projects.approve('demo', 'owner')
    changed = raw_plan()
    changed['tasks'][0]['objective'] = 'Different objective'
    projects.save_json('demo', 'plan.json', changed)
    with pytest.raises(ExecutionError, match='approval'):
        runner.run('demo')
    assert not provider.calls and not (root / 'answer.py').exists()


def test_outside_proposal_blocks_without_writes(registered):
    projects, root, _, runner = prepare(registered, ScriptedProvider(outside=True))
    result = runner.run('demo')
    assert result['status'] == 'BLOCKED'
    assert not (root.parent / 'outside.py').exists() and not (root / 'answer.py').exists()


def test_pause_next_resume_survive_new_instances(registered):
    projects, root, provider, runner = prepare(registered)
    runner.control('demo', pause=True)
    assert runner.run('demo')['status'] == 'PAUSED' and not provider.calls
    runner.control('demo', pause=False)
    result = runner.run('demo', max_steps=1)
    assert result['tasks']['T1']['phase'] == 'APPLY' and not (root / 'answer.py').exists()
    assert Orchestrator(projects, Agents(provider)).run('demo')['status'] == 'COMPLETE'


def test_file_changes_between_roles_are_not_overwritten(registered):
    projects, root, _, runner = prepare(registered)
    runner.run('demo', max_steps=1)
    (root / 'answer.py').write_text('user edit', encoding='utf-8')
    assert runner.run('demo')['status'] == 'BLOCKED'
    assert (root / 'answer.py').read_text() == 'user edit'


def test_crash_after_apply_recovers_journal_without_regenerating(registered):
    projects, root, provider, runner = prepare(registered)
    result = runner.run('demo', max_steps=2)
    assert result['tasks']['T1']['phase'] == 'REVIEW'
    result['tasks']['T1'].update(phase='APPLY', inflight=True)
    projects.save_json('demo', 'run.json', result)
    assert Orchestrator(projects, Agents(provider)).run('demo')['status'] == 'COMPLETE'
    assert provider.calls.count('engineer') == 1


def test_interrupted_command_requires_explicit_inspection(registered):
    projects, _, provider, runner = prepare(registered)
    result = runner.run('demo', max_steps=4)
    assert result['tasks']['T1']['phase'] == 'TEST'
    result['tasks']['T1']['inflight'] = True
    projects.save_json('demo', 'run.json', result)
    assert runner.run('demo')['status'] == 'BLOCKED'
    assert not projects.artifact('demo', 'attempts/T1/1/command-test.json').exists()


def test_lock_rejects_concurrent_runner(registered):
    projects, _, _, runner = prepare(registered)
    with exclusive(projects.artifact('demo', 'run.lock')):
        with pytest.raises(ExecutionError, match='Another process'):
            runner.run('demo')


def test_inspection_does_not_read_private_configuration(registered):
    projects, root = registered
    (root / '.env').write_text('secret', encoding='utf-8')
    (root / 'app.py').write_text('pass', encoding='utf-8')
    report = projects.inspect('demo')
    assert [item['path'] for item in report['files']] == ['app.py']


@pytest.mark.parametrize('change', ['cycle', 'unknown-command', 'traversal', 'empty-tests', 'empty-criteria'])
def test_invalid_plans_rejected(registered, change):
    projects, _ = registered
    plan = raw_plan()
    task = plan['tasks'][0]
    if change == 'cycle': task['dependencies'] = ['T1']
    if change == 'unknown-command': task['commands'] = ['evil']
    if change == 'traversal': task['files'] = ['../evil.py']
    if change == 'empty-tests': task['commands'] = []
    if change == 'empty-criteria': task['acceptance_criteria'] = []
    from ai_software_company.errors import CompanyError
    with pytest.raises(CompanyError):
        projects.set_plan('demo', plan)


def test_registration_rejects_framework_and_duplicate_paths(registered):
    projects, root = registered
    with pytest.raises(ExecutionError):
        projects.register('other', 'Other', root, 'Do work')
    with pytest.raises(ExecutionError):
        projects.register('framework', 'Framework', projects.workspace.root, 'Do work')


def test_project_cli_reads_persisted_status(registered):
    projects, _, _, runner = prepare(registered)
    runner.run('demo')
    result = subprocess.run([sys.executable, '-B', '-m', 'ai_software_company', 'project', 'status',
        '--root', str(projects.workspace.root), '--workspace', str(projects.workspace.allowed_root), '--id', 'demo'],
        capture_output=True, text=True, timeout=15)
    assert result.returncode == 0 and json.loads(result.stdout)['status'] == 'COMPLETE'


def test_corrupt_checkpoint_fails_without_model_calls(registered):
    projects, _, provider, runner = prepare(registered)
    run = runner.run('demo', max_steps=1)
    run['tasks']['T1']['attempts'] = 'bad'
    projects.save_json('demo', 'run.json', run)
    with pytest.raises(ExecutionError, match='invalid task'):
        runner.run('demo')
    assert len(provider.calls) == 1


def test_transient_provider_failures_are_bounded(registered):
    from ai_software_company.providers.errors import ProviderError, ProviderErrorCode
    class Failing(ScriptedProvider):
        def chat(self, request):
            self.calls.append('failed')
            raise ProviderError(ProviderErrorCode.UNAVAILABLE)
    _, _, provider, runner = prepare(registered, Failing())
    result = runner.run('demo')
    assert result['status'] == 'BLOCKED' and len(provider.calls) == 3


def test_manager_plan_cli_imports_only_validated_command_registry(registered):
    projects, _ = registered
    path = projects.workspace.root / 'approved-plan.json'
    path.write_text(json.dumps(raw_plan()), encoding='utf-8')
    result = subprocess.run([sys.executable, '-B', '-m', 'ai_software_company', 'project', 'plan',
        '--root', str(projects.workspace.root), '--workspace', str(projects.workspace.allowed_root),
        '--id', 'demo', '--file', str(path)], capture_output=True, text=True, timeout=15)
    assert result.returncode == 0
    assert json.loads(result.stdout)['status'] == 'AWAITING_APPROVAL'
    assert projects.load_json('demo', 'approval.json')['approved'] is False


def test_manager_generation_uses_role_and_retains_approval_gate(registered,monkeypatch):
    from argparse import Namespace
    from ai_software_company.runtime import cli
    projects,_=registered
    registry=projects.workspace.root/'commands.json'
    registry.write_text(json.dumps(raw_plan()['commands']))
    class Manager:
        def chat(self,request):
            assert 'Plan atomic software tasks' in request.messages[0].content
            context=json.loads(request.messages[1].content)
            assert context['command_ids']==['test'] and context['inspection']['project_id']=='demo'
            raw=raw_plan()
            return ChatResponse('fixture','fixture',json.dumps({'milestones':raw['milestones'],'tasks':raw['tasks']}))
    monkeypatch.setattr(cli,'OllamaProvider',lambda _:Manager())
    args=Namespace(project_command='plan',id='demo',file=None,commands_file=registry)
    assert cli.run_project_command(args,projects.workspace)==0
    assert projects.plan('demo').tasks[0].task.id=='T1'
    with pytest.raises(ExecutionError,match='approval'):
        projects.require_approval('demo',projects.plan('demo'))


@pytest.mark.parametrize('verdict,findings,valid',[
    ('PASS',[],True),('PASS',['Tests passed'],False),('FIX_REQUIRED',['Actual defect'],True),('BLOCKED',[],False)])
def test_verdict_distinguishes_defects_from_successes(verdict,findings,valid):
    class Response:
        def chat(self,request):
            return ChatResponse('fixture','fixture',json.dumps({'verdict':verdict,'findings':findings}))
    agents=Agents(Response())
    if valid:
        assert agents.verdict('tester',{})['verdict']==verdict
    else:
        with pytest.raises(ExecutionError,match='verdict schema'):
            agents.verdict('tester',{})
