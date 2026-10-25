"""Export reviewed source only; flatten nested local repositories without changing them."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

DENIED_DIRS = {'.git', '.tools', '.setup', '.maintenance', '.publish', '.company', '__pycache__',
               '.pytest_cache', 'node_modules', 'build', 'dist', 'evidence', 'Output', 'Models'}
DENIED_SUFFIXES = {'.exe', '.dll', '.pyd', '.whl', '.safetensors', '.onnx', '.pt', '.pth', '.bin',
                   '.zip', '.7z', '.tar', '.gz', '.pyc', '.log', '.pid', '.mp4'}
SECRET = re.compile(rb'(?:gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{30,}|hf_[A-Za-z0-9]{25,}|sk-(?:proj-)?[A-Za-z0-9_-]{40,}|-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----)')


def allowed_files(root, project):
    common = ['setup', 'README.md' if project == 'contentfactory' else 'ReadMe.md', 'RESTORE.md', 'DEPENDENCIES.md', 'INSTRUCTIONS.md',
              'Setup.ps1', 'Setup.cmd', 'Check-System.ps1', '.gitignore', '.gitattributes']
    if project == 'contentfactory':
        common += ['Start-HistoryForge.ps1', 'Start-LocalAI.ps1', 'Export-GitHub.ps1', 'CLEANUP_REPORT.md']
        for folder in ['AI-Software-Company', 'HistoryForge']:
            for name in ['src', 'tests', 'scripts', 'examples', 'instructions', 'AGENTS.md', 'README.md',
                         'pyproject.toml', 'uv.lock', '.gitignore', '.gitattributes', '.python-version',
                         'MANIFEST.in', 'ENGINEER_BOOTSTRAP.md', 'company.toml', '.ai-company.json']:
                common.append(folder + '/' + name)
        common += ['HistoryForge/historyforge', 'HistoryForge/Prompts', 'HistoryForge/Series',
                   'HistoryForge/assets', 'HistoryForge/config', 'HistoryForge/USAGE.md']
    else:
        common += ['src', 'tests', 'tools', 'Docs', 'assets', 'Start-NewsStudio.ps1', 'Open News Studio.vbs',
                   'requirements.txt', 'requirements-news-voice.txt', 'requirements-voice.txt', 'Export-GitHub.ps1']
    files = set()
    for relative in common:
        path = root / relative
        if path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction()):
            raise ValueError(f'Linked source path: {path}')
        if path.is_file(): files.add(path)
        elif path.is_dir():
            for directory, folders, names in os.walk(path, followlinks=False):
                folders[:] = [name for name in folders if name not in DENIED_DIRS and not name.startswith('.venv') and not name.endswith('.egg-info')]
                for name in folders:
                    child = Path(directory) / name
                    if child.is_symlink() or (hasattr(child, 'is_junction') and child.is_junction()):
                        raise ValueError(f'Linked source directory: {child}')
                for name in names: files.add(Path(directory) / name)
    result = []
    for path in sorted(files):
        relative = path.relative_to(root)
        if path.suffix.lower() in DENIED_SUFFIXES or path.name.startswith('.env') or path.name == '.runtime.json': continue
        if relative.as_posix() == 'HistoryForge/config/voice.json': continue
        if path.is_symlink() or path.stat().st_size > 25 * 1024**2:
            raise ValueError(f'Unexpected link or large source file; review before upload: {relative}')
        if SECRET.search(path.read_bytes()):
            raise ValueError(f'Possible credential/private key found; export stopped: {relative}')
        result.append(path)
    return result


def export(root, destination, project):
    root, destination = Path(root).resolve(), Path(destination).absolute()
    if destination.exists():
        raise ValueError('Use a NEW export directory; existing exports/repositories are never overwritten.')
    files = allowed_files(root, project)
    if not files: raise ValueError('No project source found')
    destination.mkdir(parents=True)
    manifest = []
    for source in files:
        relative = source.relative_to(root)
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        manifest.append({'file': relative.as_posix(), 'bytes': target.stat().st_size,
                         'sha256': hashlib.sha256(target.read_bytes()).hexdigest()})
    (destination / 'SOURCE_MANIFEST.json').write_text(json.dumps({'project': project, 'files': manifest}, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'project': project, 'files': len(manifest), 'bytes': sum(row['bytes'] for row in manifest), 'destination': str(destination)}))
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--project', choices=['contentfactory', 'news'], required=True)
    args = parser.parse_args()
    export(args.root, args.destination, args.project)
