"""Local output ownership, link rejection and atomic JSON checkpoints."""
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from .research import ValidationError


def guarded(root, relative):
    root = Path(root).absolute()
    path = root / relative
    if not path.is_relative_to(root) or '..' in path.parts:
        raise ValidationError('Path escapes its declared root.')
    for part in (path, *path.parents):
        if part.is_symlink() or part.is_junction():
            raise ValidationError('Linked paths are not allowed.')
    if path.exists() and path.is_file() and path.stat().st_nlink != 1:
        raise ValidationError('Hard-linked files are not allowed.')
    return path


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def load(path):
    path = Path(path)
    if path.stat().st_size > 1024*1024:
        raise ValidationError('JSON input exceeds 1 MiB.')
    def pairs(items):
        result = {}
        for key,value in items:
            if key in result:
                raise ValidationError('Duplicate JSON key.')
            result[key] = value
        return result
    def bad(_):
        raise ValidationError('Non-finite JSON numbers are not allowed.')
    return json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=bad)


def save(path, value):
    path = Path(path)
    guarded(path.parent,path.name)
    payload = json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)
    with NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as stream:
        stream.write(payload)
        temporary = Path(stream.name)
    temporary.replace(path)
