"""Approved local Aman narration, isolated from the application's Python runtime."""
from pathlib import Path
import re
import subprocess
import sys
import wave

# The approved external interpreter executes this file directly.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from historyforge.research import ValidationError, digest
from historyforge.storage import guarded, load, save, sha
from historyforge.runtime import configured_path, media_tool


def backend(config):
    import importlib.util
    spec = importlib.util.spec_from_file_location('shared_aman_voice', config['backend'])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def configuration(root, verify=False):
    root = Path(root).absolute()
    source = 'config/voice.json' if (root / 'config/voice.json').is_file() else 'config/voice.template.json'
    config = load(guarded(root, source))
    if config.get('engine') != 'chatterbox-hindi-v1':
        raise ValidationError('Aman now uses the shared News Chatterbox voice; rerun Setup.ps1.')
    for field, key in (('python', 'voice_python'), ('model_dir', 'chatterbox_model'),
                       ('backend', 'voice_backend'), ('reference', 'voice_reference')):
        config[field] = str(configured_path(root, key, config.get(field, '')))
        if not Path(config[field]).is_absolute():
            raise ValidationError('Shared Aman paths are missing; rerun Setup.ps1.')
    approval = load(guarded(root, config['approval']))
    if config.get('speaker') != 'Aman' or approval.get('voice_approved') is not True or approval.get('speaker') != 'Aman':
        raise ValidationError('Aman requires the recorded user voice approval.')
    if approval['voice_identity'].get('engine') != config['engine']:
        raise ValidationError('Aman engine differs from the approved reference.')
    if not Path(config['python']).is_file():
        raise ValidationError('Shared Aman Python runtime is missing; rerun Setup.ps1.')
    bundled = guarded(root.parent / 'setup', 'voice_engine.py')
    if not Path(config['backend']).is_file() or sha(config['backend']) != sha(bundled):
        raise ValidationError('Shared Aman engine is missing or changed; rerun Setup.ps1.')
    if verify:
        try:
            backend(config).verify_assets(approval['voice_identity'], config['model_dir'], config['reference'], runtime=False)
        except (OSError, ValueError) as exc:
            raise ValidationError(str(exc)) from exc
    return config, approval


def configuration_digest(root):
    path = Path(root) / 'config/voice.json'
    if not path.is_file() and not (Path(root) / 'config/voice.template.json').is_file():
        return None  # doctor reports missing setup after creating a resumable checkpoint
    config, approval = configuration(root)
    return digest({'config': config, 'approval': approval, 'adapter': 'aman-historyforge-chatterbox-v1'})


def spoken_text(beat, approval):
    # Retain the reviewed pack's Devanagari spelling; Kokoro-specific IPA is not text.
    text = beat.get('spoken_hi', beat['hi'])
    if not isinstance(text, str) or not text.strip() or len(text.split()) > 70:
        raise ValidationError('Aman needs nonempty narration beats of at most 70 words.')
    for acronym, entry in approval.get('speech_conventions', {}).items():
        target = entry['spoken_text']
        alternatives = (acronym, target.replace(' ', ''))
        for source in alternatives:
            text = re.sub(r'(?<![\w\u0900-\u097f])' + re.escape(source) + r'(?![\w\u0900-\u097f])',
                          lambda _: target, text)
    return text


def write_scenes(script, output, approval, synthesize):
    """Keep each spoken beat intact and derive all timings from final PCM frames."""
    measured = []
    for index, scene in enumerate(script['scenes'], 1):
        fallback = {'hi': scene['hi'], 'en': scene['en'], 'label': scene['title']}
        if 'spoken_hi' in scene:
            fallback['spoken_hi'] = scene['spoken_hi']
        chunks, beats, frames = [], [], 0
        for beat in scene.get('beats', [fallback]):
            text = spoken_text(beat, approval)
            pcm, details = synthesize(text)
            if not pcm or len(pcm) % 2:
                raise ValidationError('Aman returned invalid PCM frames.')
            duration = len(pcm) / 48000
            beats.append({**beat, 'start': frames/24000, 'duration': duration,
                          'synthesis_text': text, 'synthesis': details})
            chunks.append(pcm)
            frames += len(pcm)//2
        with wave.open(str(guarded(output, f'scene-{index:02}.wav')), 'wb') as stream:
            stream.setparams((1, 2, 24000, 0, 'NONE', 'not compressed'))
            stream.writeframes(b''.join(chunks))
        measured.append({'scene': scene['id'], 'beats': beats, 'duration': frames/24000})
        print(f'Aman scene {index} ready.', flush=True)
    return measured


class AmanEngine:
    def __init__(self, root, config, approval):
        import tempfile
        self.voice = backend(config).Voice(approval['voice_identity'], config['model_dir'], config['reference'])
        self.temporary = tempfile.TemporaryDirectory(prefix='historyforge-chatterbox-')
        self.ffmpeg = media_tool(root, 'ffmpeg.exe')

    def __call__(self, text):
        path = Path(self.temporary.name) / 'beat.wav'
        details = self.voice.synthesize(text, path)
        with wave.open(str(path), 'rb') as stream:
            if (stream.getnchannels(), stream.getsampwidth(), stream.getframerate()) == (1, 2, 24000):
                return stream.readframes(stream.getnframes()), details
        result = subprocess.run([str(self.ffmpeg), '-hide_banner', '-loglevel', 'error',
            '-i', str(path), '-f', 's16le', '-ar', '24000', '-ac', '1', 'pipe:1'],
            capture_output=True, timeout=60,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
        if result.returncode:
            raise ValidationError('Aman audio resampling failed: '+result.stderr.decode(errors='replace')[-500:])
        return result.stdout, details

    def close(self):
        self.voice.close()
        self.temporary.cleanup()


def main(argv=None):
    args = argv or sys.argv[1:]
    root, job, output = map(Path, args[:3])
    speed, voice, pause_style = float(args[3]), args[4], args[5]
    if speed != 1.0 or voice != 'Aman' or pause_style not in ('standard', 'compact'):
        raise ValidationError('Aman keeps the approved pace: use --voice Aman --speed 1.0.')
    output = guarded(root.absolute(), output.absolute())
    script = load(job)
    config, approval = configuration(root, verify=True)
    # Preflight every beat before loading the large model.
    for scene in script['scenes']:
        for beat in scene.get('beats', [scene]):
            spoken_text(beat, approval)
    engine = AmanEngine(root, config, approval)
    try:
        scenes = write_scenes(script, output, approval, engine)
    finally:
        engine.close()
    save(guarded(output, 'speech-timing.json'), {'speed': 1.0, 'voice': 'Aman', 'scenes': scenes,
        **({'pause_style': pause_style} if pause_style != 'standard' else {}),
        'pause_handling': 'Natural model pauses; no added silence, trimming or time stretching.',
        'voice_configuration_digest': configuration_digest(root),
        'pronunciation_note': 'Uses reviewed spoken Hindi text. Historical Kokoro IPA overrides do not apply to Chatterbox; review new full narration.'})


if __name__ == '__main__':
    main()
