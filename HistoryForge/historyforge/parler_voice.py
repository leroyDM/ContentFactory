"""Approved local Aman narration, isolated from the application's Python runtime."""
import importlib.metadata
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import wave

# The approved external interpreter executes this file directly.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from historyforge.research import ValidationError, digest
from historyforge.storage import guarded, load, save, sha
from historyforge.runtime import configured_path, media_tool


def configuration(root, verify=False):
    root = Path(root).absolute()
    source = 'config/voice.json' if (root / 'config/voice.json').is_file() else 'config/voice.template.json'
    config = load(guarded(root, source))
    config['python'] = str(configured_path(root, 'parler_python', config['python']))
    config['model_dir'] = str(configured_path(root, 'parler_model', config['model_dir']))
    approval = load(guarded(root, config['approval']))
    if config.get('speaker') != 'Aman' or approval.get('voice_approved') is not True or approval.get('speaker') != 'Aman':
        raise ValidationError('Aman requires the recorded user voice approval.')
    if not Path(config['python']).is_file():
        raise ValidationError('Approved Aman Python runtime is missing; restore config/voice.json paths.')
    model = Path(config['model_dir'])
    manifest = load(model / 'manifest.json')
    tokenizer = load(model / 'DescriptionTokenizer/manifest.json')
    identity = approval['voice_identity']
    if manifest != identity['model'] or tokenizer != identity['description_tokenizer']:
        raise ValidationError('Aman model/tokenizer differs from the approved reference.')
    if config['model_revision'] != manifest['revision'] or config['runtime'] != identity['runtime']:
        raise ValidationError('Aman runtime/revision configuration differs from approval.')
    if verify:
        for directory, assets in ((model, manifest), (model/'DescriptionTokenizer', tokenizer)):
            for asset in assets['assets']:
                path = guarded(directory, asset['file'])
                if not path.is_file() or path.stat().st_size != asset['bytes'] or sha(path) != asset['sha256']:
                    raise ValidationError(f'Approved voice asset missing or changed: {path.name}')
        folder = guarded(root, config['approval']).parent
        for filename, expected in approval['audio_sha256'].items():
            if sha(guarded(folder, filename)) != expected:
                raise ValidationError('Approved Aman reference audio changed.')
    return config, approval


def configuration_digest(root):
    path = Path(root) / 'config/voice.json'
    if not path.is_file() and not (Path(root) / 'config/voice.template.json').is_file():
        return None  # doctor reports missing setup after creating a resumable checkpoint
    config, approval = configuration(root)
    return digest({'config': config, 'approval': approval, 'adapter': 'aman-historyforge-v1'})


def spoken_text(beat, approval):
    # Retain the reviewed pack's Devanagari spelling; Kokoro-specific IPA is not text.
    text = beat.get('spoken_hi', beat['hi'])
    if not isinstance(text, str) or not text.strip() or len(text.split()) > 90:
        raise ValidationError('Aman needs nonempty narration beats of at most 90 words.')
    for acronym, entry in approval['speech_conventions'].items():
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
        os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1')
        for name, version in config['runtime'].items():
            if importlib.metadata.version(name) != version:
                raise ValidationError(f'Approved Aman runtime version changed: {name}')
        import numpy as np
        import torch
        from parler_tts import ParlerTTSForConditionalGeneration
        from transformers import AutoTokenizer, StoppingCriteria, StoppingCriteriaList, set_seed
        if not torch.cuda.is_available():
            raise ValidationError('Aman requires the approved CUDA runtime; no automatic fallback.')
        self.np, self.torch, self.set_seed = np, torch, set_seed
        self.ffmpeg = media_tool(root, 'ffmpeg.exe')
        torch.set_num_threads(4)
        identity = approval['voice_identity']
        self.identity = identity
        print('Loading approved Aman model locally...', flush=True)
        self.model = ParlerTTSForConditionalGeneration.from_pretrained(
            config['model_dir'], torch_dtype=torch.float32, attn_implementation='eager',
            low_cpu_mem_usage=True, device_map='cuda:0', use_safetensors=True, local_files_only=True).eval()
        self.tokenizer = AutoTokenizer.from_pretrained(config['model_dir'], local_files_only=True)
        style_tokenizer = AutoTokenizer.from_pretrained(str(Path(config['model_dir'])/'DescriptionTokenizer'), local_files_only=True)
        self.style = style_tokenizer(identity['description'], return_tensors='pt').to('cuda:0')
        class Observer(StoppingCriteria):
            last_ids = None
            def __call__(self, input_ids, scores, **kwargs):
                self.last_ids = input_ids
                return torch.zeros(input_ids.shape[0], dtype=torch.bool, device=input_ids.device)
        self.Observer, self.Criteria = Observer, StoppingCriteriaList

    def __call__(self, text):
        torch, np = self.torch, self.np
        self.set_seed(self.identity['seed'])
        prompt = self.tokenizer(text, return_tensors='pt').to('cuda:0')
        observer = self.Observer()
        started = time.monotonic()
        with torch.inference_mode():
            generated = self.model.generate(
                input_ids=self.style.input_ids, attention_mask=self.style.attention_mask,
                prompt_input_ids=prompt.input_ids, prompt_attention_mask=prompt.attention_mask,
                do_sample=True, max_new_tokens=self.identity['max_new_tokens'],
                max_time=self.identity['max_seconds'], stopping_criteria=self.Criteria([observer]))
        elapsed = time.monotonic() - started
        last = observer.last_ids
        eos = self.model.generation_config.eos_token_id
        if last is None or not bool((last[:, -1] == eos).all()) or elapsed >= self.identity['max_seconds']:
            raise ValidationError('Aman did not reach its natural end; incomplete speech rejected.')
        samples = generated.detach().float().cpu().numpy().squeeze()
        if samples.ndim != 1 or not samples.size or not np.isfinite(samples).all():
            raise ValidationError('Aman returned invalid audio.')
        # Resampling meets the existing renderer contract; it does not change speed.
        result = subprocess.run([str(self.ffmpeg), '-hide_banner', '-loglevel', 'error',
            '-f', 'f32le', '-ar', str(self.model.config.sampling_rate), '-ac', '1', '-i', 'pipe:0',
            '-f', 'f32le', '-ar', '24000', '-ac', '1', 'pipe:1'], input=samples.astype('<f4').tobytes(),
            capture_output=True, timeout=60, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=='win32' else 0)
        if result.returncode:
            raise ValidationError('Aman audio resampling failed: ' + result.stderr.decode(errors='replace')[-500:])
        samples = np.frombuffer(result.stdout, dtype='<f4')
        if not samples.size or not np.isfinite(samples).all() or not 0.3 <= len(samples)/24000 <= 45:
            raise ValidationError('Aman beat has invalid duration or samples.')
        peak = float(np.max(np.abs(samples)))
        if peak < .005:
            raise ValidationError('Aman produced effectively silent speech.')
        pcm = np.round(samples * (10**(-3/20)/peak) * 32767).astype('<i2').tobytes()
        return pcm, {'natural_end': True, 'elapsed_seconds': round(elapsed, 3), 'peak_dbfs': -3}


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
    scenes = write_scenes(script, output, approval, engine)
    save(guarded(output, 'speech-timing.json'), {'speed': 1.0, 'voice': 'Aman', 'scenes': scenes,
        **({'pause_style': pause_style} if pause_style != 'standard' else {}),
        'pause_handling': 'Natural model pauses; no added silence, trimming or time stretching.',
        'voice_configuration_digest': configuration_digest(root),
        'pronunciation_note': 'Uses reviewed spoken Hindi text. Historical Kokoro IPA overrides do not apply to Parler; review new full narration.'})


if __name__ == '__main__':
    main()
