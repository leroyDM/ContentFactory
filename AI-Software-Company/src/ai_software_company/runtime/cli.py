"""Human-facing project lifecycle commands; every mutation is explicit."""

import argparse
from dataclasses import replace
import json
from pathlib import Path

from ..config import load_config
from ..errors import CompanyError
from ..execution.files import ExecutionError
from ..providers.ollama import OllamaProvider
from ..workspace import Workspace
from .agents import Agents
from .orchestrator import Orchestrator
from .plan import read_json
from .projects import Projects


def add_project_parser(parser: argparse.ArgumentParser) -> None:
    commands = parser.add_subparsers(dest='project_command', required=True)
    for action in ('register', 'inspect', 'plan', 'approve', 'run', 'next', 'status', 'pause', 'resume', 'review'):
        command = commands.add_parser(action)
        command.add_argument('--root', required=True, type=Path)
        command.add_argument('--workspace', required=True, type=Path)
        command.add_argument('--id', required=True)
        if action == 'register':
            command.add_argument('--name', required=True)
            command.add_argument('--repo', required=True, type=Path)
            command.add_argument('--objective', required=True)
        if action == 'plan':
            source = command.add_mutually_exclusive_group(required=True)
            source.add_argument('--file', type=Path, help='Import a prepared plan inside the framework workspace')
            source.add_argument('--commands-file', type=Path, help='Generate a PM plan using this explicit command registry')
        if action == 'approve':
            command.add_argument('--actor', required=True)
        if action in ('run', 'resume'):
            command.add_argument('--steps', type=int, default=1000)
        if action == 'resume':
            command.add_argument('--retry-blocked', action='store_true', help='Explicitly authorize another bounded attempt after inspection')
            command.add_argument('--feedback', help='Inspected corrective guidance for an explicit blocked retry')


def run_project_command(args: argparse.Namespace, workspace: Workspace) -> int:
    try:
        config = load_config(workspace.checked_path('company.toml'))
        projects = Projects(workspace)
        # Role outputs need more than the tiny provider smoke budget. Sequential
        # roles reuse the same model for up to five minutes between requests.
        provider = OllamaProvider(replace(config.ollama, num_ctx=4096, num_predict=1536, temperature=0.7, keep_alive_seconds=300))
        agents = Agents(provider)
        orchestrator = Orchestrator(projects, agents)
        action = args.project_command
        if action == 'register':
            output = projects.register(args.id, args.name, args.repo, args.objective).to_dict()
        elif action == 'inspect':
            output = projects.inspect(args.id)
        elif action == 'plan':
            path = workspace.checked_path(args.file or args.commands_file)
            if path.stat().st_size > 1048576:
                raise ExecutionError('Plan input exceeds its size limit.')
            raw = read_json(path.read_text(encoding='utf-8-sig'))
            if args.commands_file:
                project = projects.repository.load(args.id).project
                proposed = agents.ask('manager', {'objective': project.objective,
                    'inspection': projects.inspect(args.id), 'command_ids': list(raw)})
                if set(proposed) != {'milestones', 'tasks'}:
                    raise ExecutionError('Manager returned an invalid roadmap schema.')
                raw = {'version': 1, 'project_id': args.id, 'commands': raw, **proposed}
            plan = projects.set_plan(args.id, raw)
            output = {'status': 'AWAITING_APPROVAL', 'plan_digest': plan.fingerprint,
                      'plan_file': str(projects.artifact(args.id, 'plan.json')),
                      'impact': projects.load_json(args.id, 'impact.json')}
        elif action == 'approve':
            output = projects.approve(args.id, args.actor)
        elif action in ('run', 'resume', 'next'):
            if action == 'resume':
                orchestrator.control(args.id, pause=False)
            output = orchestrator.run(args.id, max_steps=1 if action == 'next' else args.steps,
                                       retry_blocked=getattr(args, 'retry_blocked', False), retry_feedback=getattr(args,'feedback',None))
        elif action == 'pause':
            orchestrator.control(args.id, pause=True)
            output = {'status': 'PAUSE_REQUESTED', 'detail': 'Observed at role boundaries and during command execution.'}
        elif action == 'review':
            output = {'checkpoint': orchestrator.status(args.id),
                      'evidence_directory': str(projects.artifact(args.id, 'attempts'))}
        else:
            output = orchestrator.status(args.id)
        print(json.dumps(output, ensure_ascii=True, indent=2))
        return 1 if output.get('status') == 'BLOCKED' else 0
    except (CompanyError, OSError, UnicodeError) as error:
        message = str(error) if isinstance(error, CompanyError) else 'Project operation could not read or write its guarded artifacts.'
        print(json.dumps({'status': 'failed', 'error': message}, ensure_ascii=True))
        return 1
