"""Install pinned FFmpeg; the approved Aman model uses config/voice.json."""

import hashlib
import json
from pathlib import Path
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FFMPEG_URL = 'https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.0.1-essentials_build.zip'
FFMPEG_SHA256 = 'fec81ae03971d9dd4be3ebe02e263bd2ec1d789483f931bdba5f5715e65da2e9'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def fetch(url, path, expected, maximum):
    if path.exists():
        if sha(path) != expected:
            raise RuntimeError(f'Existing asset checksum mismatch: {path.name}')
        return
    print(f'Downloading {path.name}...', flush=True)
    part = path.with_suffix(path.suffix + '.part')
    if part.is_symlink() or path.is_symlink():
        raise RuntimeError('Linked asset paths are not allowed.')
    request = urllib.request.Request(url, headers={'User-Agent': 'HistoryForge/0.1'})
    with urllib.request.urlopen(request, timeout=60) as source, part.open('wb') as target:
        total = 0
        while chunk := source.read(1024 * 1024):
            total += len(chunk)
            if total > maximum:
                raise RuntimeError('Download exceeded its size bound.')
            target.write(chunk)
    if sha(part) != expected:
        raise RuntimeError('Downloaded asset checksum mismatch; asset not activated.')
    part.replace(path)


def main():
    tools = ROOT / '.tools'
    tools.mkdir(exist_ok=True)
    archive = tools / 'ffmpeg-9.0.1.zip'
    if not archive.exists():
        print('Downloading pinned FFmpeg 9.0.1...', flush=True)
        request = urllib.request.Request(FFMPEG_URL, headers={'User-Agent': 'HistoryForge/0.1'})
        with urllib.request.urlopen(request, timeout=60) as source, archive.open('xb') as target:
            total = 0
            while chunk := source.read(1024 * 1024):
                total += len(chunk)
                if total > 200 * 1024 * 1024:
                    raise RuntimeError('FFmpeg archive exceeded expected size bound.')
                target.write(chunk)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != FFMPEG_SHA256:
        raise RuntimeError('FFmpeg archive checksum mismatch; no binaries extracted.')
    output = tools / 'ffmpeg'
    if output.is_symlink() or output.is_junction() or tools.is_symlink() or tools.is_junction():
        raise RuntimeError('Linked tool directories are not allowed.')
    output.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as source:
        for filename in ('ffmpeg.exe', 'ffprobe.exe', 'LICENSE'):
            matches = [name for name in source.namelist() if name.endswith('/' + filename)]
            if len(matches) != 1:
                raise RuntimeError('Unexpected FFmpeg archive layout.')
            path = output / filename
            if path.is_symlink() or (path.exists() and path.stat().st_nlink > 1):
                raise RuntimeError('Linked tool file is not allowed.')
            path.write_bytes(source.read(matches[0]))
    files = [output/'ffmpeg.exe', output/'ffprobe.exe']
    report = {'ffmpeg_url': FFMPEG_URL, 'archive_sha256': FFMPEG_SHA256, 'voice': 'Aman',
              'model_license': 'Apache-2.0', 'voice_configuration': 'config/voice.json',
              'files': {str(path.relative_to(ROOT)): sha(path) for path in files}}
    (tools/'media-manifest.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print('FFmpeg ready. Aman uses the approved installed runtime in config/voice.json; no voice download.', flush=True)


if __name__ == '__main__':
    main()
