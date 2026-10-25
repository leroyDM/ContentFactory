"""Content-addressed delivery plans; models cannot grant their own authority."""

from dataclasses import dataclass
import json
from pathlib import Path

from ..execution.files import ExecutionError, digest
from ..execution.local import Command
from ..state.models import Milestone, MilestoneStatus, Project, ProjectState, Task, validate_id


def read_json(text: str, *, maximum: int = 1048576) -> dict:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError
            result[key] = value
        return result
    try:
        if not isinstance(text, str) or len(text.encode('utf-8')) > maximum:
            raise ValueError
        def reject_constant(_):
            raise ValueError
        value = json.loads(text, object_pairs_hook=unique,parse_constant=reject_constant)
        if not isinstance(value, dict):
            raise ValueError
        return value
    except (ValueError, UnicodeError, RecursionError):
        raise ExecutionError('Expected a bounded JSON object without duplicate keys.') from None


@dataclass(frozen=True)
class WorkTask:
    task: Task
    files: tuple[str, ...]
    commands: tuple[str, ...]


class Plan:
    def __init__(self, raw: dict, project: Project) -> None:
        try:
            if set(raw) != {'version', 'project_id', 'milestones', 'tasks', 'commands'} or type(raw['version']) is not int or raw['version'] != 1 or raw['project_id'] != project.id:
                raise ValueError
            if not isinstance(raw['milestones'], list) or not 1 <= len(raw['milestones']) <= 32 or not isinstance(raw['tasks'], list) or not 1 <= len(raw['tasks']) <= 64:
                raise ValueError
            if not isinstance(raw['commands'], dict) or not 1 <= len(raw['commands']) <= 10:
                raise ValueError
            commands = {}
            for name, spec in raw['commands'].items():
                validate_id(name)
                if not isinstance(spec, dict) or set(spec) != {'argv', 'timeout_seconds'} or not isinstance(spec['argv'], list):
                    raise ValueError
                commands[name] = Command(tuple(spec['argv']), spec['timeout_seconds'])
            milestones = []
            for item in raw['milestones']:
                if not isinstance(item, dict) or set(item) != {'id', 'title', 'objective', 'acceptance_criteria'} or not isinstance(item['acceptance_criteria'], list):
                    raise ValueError
                milestones.append(Milestone(item['id'], item['title'], item['objective'], tuple(item['acceptance_criteria']), MilestoneStatus.AWAITING_APPROVAL))
            tasks = []
            for item in raw['tasks']:
                if not isinstance(item, dict) or set(item) != {'id', 'milestone_id', 'objective', 'files', 'acceptance_criteria', 'definition_of_done', 'dependencies', 'commands'}:
                    raise ValueError
                if any(not isinstance(item[key], list) for key in ('files', 'acceptance_criteria', 'definition_of_done', 'dependencies', 'commands')):
                    raise ValueError
                if not 1 <= len(item['files']) <= 10 or not 1 <= len(item['commands']) <= 10:
                    raise ValueError
                if any(not isinstance(path, str) or Path(path).is_absolute() or '\\' in path or '..' in Path(path).parts or str(Path(path).as_posix()) != path for path in item['files']):
                    raise ValueError
                if any(name not in commands for name in item['commands']) or len(set(item['commands'])) != len(item['commands']):
                    raise ValueError
                task = Task(item['id'], item['milestone_id'], item['objective'], tuple(item['files']),
                            tuple(item['acceptance_criteria']), tuple(item['definition_of_done']), tuple(item['dependencies']))
                tasks.append(WorkTask(task, tuple(item['files']), tuple(item['commands'])))
            if any(not any(task.task.milestone_id == milestone.id for task in tasks) for milestone in milestones):
                raise ValueError
            self.state = ProjectState(project, tuple(milestones), tuple(item.task for item in tasks))
            self.tasks, self.commands = tuple(tasks), commands
            self._text = json.dumps(raw, sort_keys=True, ensure_ascii=True, separators=(',', ':'), allow_nan=False)
            if len(self._text) > 1048576:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            raise ExecutionError('Delivery plan violates the required schema or scope limits.') from None

    @property
    def fingerprint(self) -> str:
        return digest(self._text.encode('utf-8'))

    def to_json(self) -> str:
        return json.dumps(json.loads(self._text), ensure_ascii=True, indent=2) + '\n'
