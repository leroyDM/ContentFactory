"""Run an actual local-model engineering task in the registered HistoryForge root."""

from dataclasses import replace
from datetime import datetime, timezone
import json
import argparse
from pathlib import Path
import sys

from ai_software_company.config import load_config
from ai_software_company.providers.ollama import OllamaProvider
from ai_software_company.runtime.agents import Agents
from ai_software_company.runtime.orchestrator import Orchestrator
from ai_software_company.runtime.projects import Projects
from ai_software_company.workspace import Workspace


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--retry-blocked',action='store_true')
    parser.add_argument('--feedback')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    workspace = Workspace(root, root.parent)
    projects = Projects(workspace)
    if not any(item.project.id == 'historyforge' for item in projects.repository.list_states()):
        projects.register('historyforge', 'HistoryForge', root.parent/'HistoryForge',
                          'Complete a tested Hindi documentary pipeline with English subtitles and verified sources.')
    if not projects.artifact('historyforge', 'plan.json').exists():
        projects.set_plan('historyforge', {
            'version': 1, 'project_id': 'historyforge',
            'commands': {'slug-tests': {'argv': [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_slugs.py', '-v'], 'timeout_seconds': 30}},
            'milestones': [{'id': 'HF-SAFETY', 'title': 'Safe series identifiers', 'objective': 'Prevent path traversal in series names', 'acceptance_criteria': ['All prewritten slug acceptance tests pass']}],
            'tasks': [{'id': 'HF-SLUG', 'milestone_id': 'HF-SAFETY',
                'objective': 'Create historyforge/slugs.py exposing slugify(value). Accept Unicode letters/marks/numbers, underscore, hyphen and whitespace; normalize whitespace runs to underscore and lowercase. Reject non-string, blank, more than 200 characters, slash, backslash, colon, NUL, dot, any other punctuation, and Windows reserved device names such as CON/NUL/LPT1. Raise ValueError for invalid input. Preserve Hindi combining marks. Do not write any other file.',
                'files': ['historyforge/slugs.py'], 'acceptance_criteria': ['Maratha Empire becomes maratha_empire', 'Hindi combining marks survive', 'Unsafe paths and reserved names raise ValueError', 'Prewritten unittest suite passes'],
                'definition_of_done': ['Reviewer passes', 'Actual acceptance command exits zero', 'Tester passes'], 'dependencies': [], 'commands': ['slug-tests']}],
        })
        projects.approve('historyforge', 'CEO blanket approval A-004; recorded by implementation engineer')
    config = load_config(workspace.checked_path('company.toml'))
    provider = OllamaProvider(replace(config.ollama, num_ctx=4096, num_predict=1536, temperature=0.7, keep_alive_seconds=300))
    report = {'started_at': datetime.now(timezone.utc).isoformat(), 'provider': 'local qwen3:8b'}
    try:
        print('Running registered HistoryForge task through local roles...', flush=True)
        report['run'] = Orchestrator(projects, Agents(provider)).run('historyforge',retry_blocked=args.retry_blocked,retry_feedback=args.feedback)
        report['status'] = report['run']['status']
        print(json.dumps(report['run'], indent=2), flush=True)
        return 0 if report['status'] == 'COMPLETE' else 1
    finally:
        report['finished_at'] = datetime.now(timezone.utc).isoformat()
        target = workspace.checked_path('instructions/evidence/historyforge-agent-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'.json', for_write=True)
        target.write_text(json.dumps(report, indent=2), encoding='utf-8')


if __name__ == '__main__':
    raise SystemExit(main())
