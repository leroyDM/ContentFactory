import json
import os
from pathlib import Path
import sys
from time import sleep

import pytest

from ai_software_company.errors import WorkspaceError
from ai_software_company.execution.files import ExecutionError, FileTransaction, ManagedWorkspace, digest
from ai_software_company.execution.local import Command, LocalExecutor


@pytest.fixture
def managed(tmp_path):
    root = tmp_path / 'managed'
    root.mkdir()
    (root / '.ai-company-project.json').write_text(json.dumps({'schema_version': 1, 'project_id': 'demo'}), encoding='utf-8')
    return ManagedWorkspace(root, tmp_path, 'demo')


def command(code, **kwargs):
    return Command((sys.executable, '-c', code), **kwargs)


def test_capture_exit_and_filtered_environment(managed, monkeypatch):
    monkeypatch.setenv('PRIVATE_API_KEY', 'secret-value')
    result = LocalExecutor(managed).run(command("import os,sys; print(os.getcwd()); print(os.getenv('PRIVATE_API_KEY')); print('error',file=sys.stderr); sys.exit(7)"))
    assert result.exit_code == 7 and not result.ok
    assert str(managed.root) in result.stdout and 'None' in result.stdout
    assert result.stderr.strip() == 'error' and 'secret-value' not in result.stdout


def test_arguments_are_not_shell_interpreted(managed):
    result = LocalExecutor(managed).run(Command((sys.executable, '-c', 'import sys; print(sys.argv[1])', 'hello & echo bad')))
    assert result.ok and result.stdout.strip() == 'hello & echo bad'


def test_timeout_and_cancellation(managed):
    executor = LocalExecutor(managed)
    result = executor.run(command('import time; time.sleep(10)', timeout_seconds=0.1))
    assert result.timed_out and not result.ok and result.elapsed_seconds < 3
    result = executor.run(command('import time; time.sleep(10)'), cancelled=lambda: True)
    assert result.cancelled and not result.ok


def test_output_limit_terminates_writer(managed):
    result = LocalExecutor(managed).run(command("import sys; sys.stdout.write('x'*1000000); sys.stdout.flush()", max_output_bytes=1024))
    assert result.output_limited and len(result.stdout) == 1024 and not result.ok


def test_descendant_cleanup_after_parent_exit(managed):
    child = "import time; from pathlib import Path; time.sleep(1); Path('leaked.txt').write_text('bad')"
    code = f"import subprocess,sys,time; time.sleep(.05); subprocess.Popen([sys.executable,'-c',{child!r}])"
    result = LocalExecutor(managed).run(command(code))
    assert result.ok
    sleep(1.1)
    assert not (managed.root / 'leaked.txt').exists()


def test_retry_count_and_success_short_circuit(managed):
    executor = LocalExecutor(managed)
    assert len(executor.run_with_retries(command('pass'), attempts=3)) == 1
    attempts = executor.run_with_retries(command('raise SystemExit(1)'), attempts=3)
    assert len(attempts) == 3 and all(not result.ok for result in attempts)


@pytest.mark.parametrize('argv', [('python', '-V'), (sys.executable, ''), (sys.executable, 'x\x00'), [], ()])
def test_bad_commands(argv):
    with pytest.raises(ExecutionError):
        Command(argv)


@pytest.mark.parametrize('path', ['../outside.txt', '.git/config', '.env', '.company/state.json', '.ai-company-project.json'])
def test_managed_boundary(managed, path):
    with pytest.raises(WorkspaceError):
        managed.checked_path(path, for_write=True)


def test_managed_identity_is_checked_each_time(managed):
    (managed.root / '.ai-company-project.json').write_text('{}', encoding='utf-8')
    with pytest.raises(WorkspaceError):
        LocalExecutor(managed).run(command('pass'))


def test_file_transaction_and_restart_recovery(managed, tmp_path):
    (managed.root / 'existing.txt').write_text('old', encoding='utf-8')
    journal = tmp_path / 'journal.json'
    expected = {'existing.txt': digest(b'old'), 'new.txt': None}
    transaction = FileTransaction(managed, journal)
    transaction.apply({'existing.txt': 'new', 'new.txt': 'created'}, expected)
    assert FileTransaction(managed, journal).recover() == 'applied'
    assert transaction.recover(rollback=True) == 'rolled_back'
    assert (managed.root / 'existing.txt').read_text() == 'old'
    assert not (managed.root / 'new.txt').exists()


def test_file_conflict_and_scope_preserve_user_data(managed, tmp_path):
    (managed.root / 'file.txt').write_text('user change', encoding='utf-8')
    transaction = FileTransaction(managed, tmp_path / 'journal.json')
    with pytest.raises(ExecutionError):
        transaction.apply({'file.txt': 'new'}, {'file.txt': digest(b'old')})
    with pytest.raises(ExecutionError):
        transaction.apply({'other.txt': 'new'}, {'file.txt': None})
    assert (managed.root / 'file.txt').read_text() == 'user change'
    assert not transaction.journal.exists()


def test_recovery_refuses_external_edits(managed, tmp_path):
    transaction = FileTransaction(managed, tmp_path / 'journal.json')
    transaction.apply({'new.txt': 'created'}, {'new.txt': None})
    (managed.root / 'new.txt').write_text('user change', encoding='utf-8')
    with pytest.raises(ExecutionError, match='external edits'):
        transaction.recover(rollback=True)
    assert (managed.root / 'new.txt').read_text() == 'user change'


def test_partial_write_failure_rolls_back(monkeypatch, managed, tmp_path):
    from ai_software_company.execution import files
    original = files.atomic_bytes
    def fail(path, data):
        if path.name == 'second.txt':
            raise OSError('disk full')
        original(path, data)
    monkeypatch.setattr(files, 'atomic_bytes', fail)
    with pytest.raises(ExecutionError, match='rolled back'):
        FileTransaction(managed, tmp_path / 'journal.json').apply({'first.txt': 'one', 'second.txt': 'two'}, {'first.txt': None, 'second.txt': None})
    assert not (managed.root / 'first.txt').exists()


def test_hardlinked_write_is_rejected(managed, tmp_path):
    outside = tmp_path / 'outside.txt'
    outside.write_text('original', encoding='utf-8')
    os.link(outside, managed.root / 'alias.txt')
    with pytest.raises(WorkspaceError):
        managed.checked_path('alias.txt', for_write=True)
    assert outside.read_text() == 'original'
