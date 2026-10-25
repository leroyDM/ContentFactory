from pathlib import Path
import sys
import pytest
from historyforge.runtime import media_tool, media_manifest, windows_font
from historyforge.storage import save, sha
from historyforge.research import ValidationError
from historyforge.parler_voice import configuration


def test_media_tools_can_live_on_an_explicit_external_root(tmp_path):
    workspace = tmp_path / 'Checkout with spaces'
    project = workspace / 'HistoryForge'
    project.mkdir(parents=True)
    external = tmp_path / 'Shared tools'
    external.mkdir()
    (external / 'ffmpeg.exe').write_bytes(b'test encoder')
    save(external / 'manifest.json', {'files': {'ffmpeg.exe': sha(external / 'ffmpeg.exe')}})
    save(workspace / '.runtime.json', {'schema': 1, 'project': 'contentfactory',
         'ffmpeg_dir': str(external), 'ffmpeg_manifest': str(external / 'manifest.json')})
    assert media_tool(project, 'ffmpeg.exe') == external / 'ffmpeg.exe'
    assert media_manifest(project)['files']['ffmpeg.exe'] == sha(external / 'ffmpeg.exe')


def test_machine_paths_must_be_absolute(tmp_path):
    save(tmp_path / '.runtime.json', {'schema': 1, 'project': 'contentfactory', 'ffmpeg_dir': '../outside'})
    with pytest.raises(ValidationError, match='absolute'):
        media_tool(tmp_path, 'ffmpeg.exe')


def test_font_uses_actual_windows_directory(monkeypatch):
    monkeypatch.setenv('WINDIR', 'D:/Windows')
    assert windows_font('arialbd.ttf') == Path('D:/Windows/Fonts/arialbd.ttf')


def test_fresh_clone_uses_template_and_local_voice_paths(tmp_path):
    root = tmp_path / 'Checkout' / 'HistoryForge'
    (root / 'config').mkdir(parents=True)
    model = tmp_path / 'Installed models'
    (model / 'DescriptionTokenizer').mkdir(parents=True)
    manifest = {'revision': 'pinned', 'assets': []}
    tokenizer = {'assets': []}
    save(model / 'manifest.json', manifest)
    save(model / 'DescriptionTokenizer/manifest.json', tokenizer)
    save(root / 'approval.json', {'speaker': 'Aman', 'voice_approved': True, 'audio_sha256': {},
         'voice_identity': {'model': manifest, 'description_tokenizer': tokenizer, 'runtime': {}}})
    save(root / 'config/voice.template.json', {'speaker': 'Aman', 'approval': 'approval.json',
         'python': '', 'model_dir': '', 'model_revision': 'pinned', 'runtime': {}})
    save(root.parent / '.runtime.json', {'schema': 1, 'project': 'contentfactory',
         'parler_python': sys.executable, 'parler_model': str(model)})
    config, approval = configuration(root, verify=True)
    assert config['python'] == sys.executable
    assert config['model_dir'] == str(model)
    assert approval['voice_approved'] is True
