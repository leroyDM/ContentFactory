"""Machine-local install paths, separate from portable project configuration."""
import os
from pathlib import Path
from .storage import guarded, load
from .research import ValidationError


def settings(root):
    root = Path(root).absolute()
    for folder in (root, root.parent):
        path = folder / '.runtime.json'
        if path.is_file():
            value = load(guarded(folder, '.runtime.json'))
            if value.get('project') == 'contentfactory' and value.get('schema') == 1:
                return value
    return {}


def configured_path(root, key, fallback):
    value = settings(root).get(key)
    if not value:
        return Path(fallback)
    path = Path(value)
    if not path.is_absolute():
        raise ValidationError(f'Machine setting {key} must be an absolute path; rerun Setup.ps1.')
    return guarded(path.parent, path.name)


def media_tool(root, filename):
    if filename not in ('ffmpeg.exe', 'ffprobe.exe'):
        raise ValidationError('Unknown media tool')
    folder = configured_path(root, 'ffmpeg_dir', Path(root) / '.tools/ffmpeg')
    return guarded(folder, filename)


def media_manifest(root):
    path = configured_path(root, 'ffmpeg_manifest', Path(root) / '.tools/media-manifest.json')
    return load(guarded(path.parent, path.name))


def windows_font(filename='arial.ttf'):
    if filename not in ('arial.ttf', 'arialbd.ttf', 'arialbi.ttf', 'ariali.ttf'):
        raise ValidationError('Unknown project font')
    return Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / filename
