from pathlib import Path
import sys
import pytest
from historyforge.runtime import media_tool, media_manifest, windows_font
from historyforge.storage import save, sha
from historyforge.research import ValidationError
from historyforge.chatterbox_voice import configuration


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
    import shutil
    root = tmp_path / 'Checkout' / 'HistoryForge'
    (root / 'config').mkdir(parents=True)
    (root.parent/'setup').mkdir()
    engine = root.parent/'setup/voice_engine.py'
    shutil.copyfile(Path(__file__).resolve().parents[2]/'setup/voice_engine.py', engine)
    model = tmp_path / 'Installed models'
    model.mkdir()
    reference = tmp_path/'reference.wav'
    reference.write_bytes(b'approved reference')
    save(root/'approval.json', {'speaker':'Aman', 'voice_approved':True,
         'voice_identity':{'engine':'chatterbox-hindi-v1', 'runtime':{}, 'source_files':[],
                           'assets':{'files':[]}, 'reference_sha256':sha(reference)}})
    save(root/'config/voice.template.json', {'speaker':'Aman', 'engine':'chatterbox-hindi-v1', 'approval':'approval.json'})
    save(root.parent/'.runtime.json', {'schema':1, 'project':'contentfactory',
         'voice_python':sys.executable, 'chatterbox_model':str(model), 'voice_backend':str(engine), 'voice_reference':str(reference)})
    config, approval = configuration(root, verify=True)
    assert config['python'] == sys.executable
    assert config['model_dir'] == str(model)
    assert approval['voice_approved'] is True
