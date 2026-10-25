"""Start/check the installed local stack, or run a real Qwen -> image smoke test.

This is a dependency/integration check, not an automatic documentary producer.
No model-generated code or workflow is executed. Only a validated prompt string
is inserted in the fixed workflow below. All HTTP requests go to loopback.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from historyforge.runtime import settings as runtime_settings, configured_path
RUNTIME = runtime_settings(ROOT)
COMFY = configured_path(ROOT, 'comfy_root', ROOT.parent / 'AI' / 'ComfyUI')
COMFY_MODELS = configured_path(ROOT, 'comfy_models', COMFY / 'Models')
STATE = ROOT / '.tools' / 'local-runtime'
OLLAMA_URL = 'http://127.0.0.1:11434'
COMFY_URL = 'http://127.0.0.1:8188'
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def request(base, route, payload=None, timeout=30):
    if base not in (OLLAMA_URL, COMFY_URL):
        raise ValueError('Only the configured loopback services are supported.')
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(base + route, data=data,
                                 headers={'Content-Type': 'application/json'})
    with HTTP.open(req, timeout=timeout) as response:
        body = response.read(16 * 1024 * 1024 + 1)
    if len(body) > 16 * 1024 * 1024:
        raise RuntimeError('Local service response exceeded 16 MiB.')
    # ComfyUI acknowledges /free with HTTP 200 and an empty body.
    if route == '/free' and payload is not None and not body:
        return {}
    return body if route.startswith('/view?') else json.loads(body)


def ready(base, route):
    try:
        return request(base, route, timeout=2)
    except (OSError, ValueError):
        return None


def launch(args, cwd, name, base, route):
    STATE.mkdir(parents=True, exist_ok=True)
    log = STATE / (name + '.log')
    flags = 0
    if os.name == 'nt':
        flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    env = dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
               HF_HUB_DISABLE_TELEMETRY='1', DO_NOT_TRACK='1')
    if name == 'ollama' and RUNTIME.get('ollama_models_dir'):
        env['OLLAMA_MODELS'] = RUNTIME['ollama_models_dir']
    with log.open('ab') as stream:
        process = subprocess.Popen(args, cwd=cwd, stdin=subprocess.DEVNULL,
                                   stdout=stream, stderr=stream, creationflags=flags, env=env)
    (STATE / (name + '.pid')).write_text(str(process.pid), encoding='ascii')
    # First imports of the large GPU DLLs can take minutes on Windows.
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        if ready(base, route):
            return
        if process.poll() is not None:
            raise RuntimeError(f'{name} exited with {process.returncode}. See {log}')
        time.sleep(1)
    raise RuntimeError(f'{name} startup timed out; it may still be initializing. See {log}')


def start(config):
    if not ready(OLLAMA_URL, '/api/tags'):
        exe = RUNTIME.get('ollama_exe') or shutil.which('ollama')
        if not exe:
            candidate = Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs/Ollama/ollama.exe'
            if candidate.is_file():
                exe = str(candidate)
        if not exe:
            raise RuntimeError('Ollama is not installed or its executable cannot be located.')
        launch([exe, 'serve'], ROOT, 'ollama', OLLAMA_URL, '/api/tags')
    if not ready(COMFY_URL, '/system_stats'):
        for folder in ('output', 'user', 'temp'):
            (COMFY / folder).mkdir(parents=True, exist_ok=True)
        python = configured_path(ROOT, 'comfy_python', COMFY / '.venv/Scripts/python.exe')
        if not python.is_file() or not (COMFY / 'app/main.py').is_file():
            raise RuntimeError('ComfyUI installation missing; see instructions/LOCAL_RUNTIME.md.')
        launch([str(python), str(COMFY / 'app/main.py'),
                '--listen', '127.0.0.1', '--port', '8188',
                '--models-directory', str(COMFY_MODELS),
                '--output-directory', str(COMFY / 'output'),
                '--user-directory', str(COMFY / 'user'),
                '--temp-directory', str(COMFY / 'temp'),
                '--disable-auto-launch', '--disable-all-custom-nodes', '--disable-api-nodes',
                '--disable-dynamic-vram', '--lowvram', '--force-fp32', '--cpu-vae',
                '--reserve-vram', '1.0'],
               COMFY / 'app', 'comfyui', COMFY_URL, '/system_stats')
    return status(config)


def status(config):
    tags = request(OLLAMA_URL, '/api/tags')
    models = [m['name'] for m in tags['models']]
    if config['ollama_model'] not in models:
        raise RuntimeError(f"Required Ollama model {config['ollama_model']} is missing.")
    stats = request(COMFY_URL, '/system_stats')
    if stats['system']['comfyui_version'] != config['comfy_version']:
        raise RuntimeError('The service on port 8188 is not the configured ComfyUI release.')
    info = request(COMFY_URL, '/object_info/CheckpointLoaderSimple')
    checkpoints = info['CheckpointLoaderSimple']['input']['required']['ckpt_name'][0]
    if config['checkpoint'] not in checkpoints:
        raise RuntimeError('Configured image checkpoint is missing from ComfyUI.')
    return {'ollama': {'url': OLLAMA_URL, 'model': config['ollama_model']},
            'comfyui': {'url': COMFY_URL, 'version': config['comfy_version'],
                        'checkpoint': config['checkpoint'], 'devices': stats['devices']}}


def validate_prompt(value):
    if not isinstance(value, dict) or set(value) != {'prompt'}:
        raise ValueError('Qwen must return exactly one prompt field.')
    prompt = value['prompt']
    if not isinstance(prompt, str) or not 20 <= len(prompt) <= 1200:
        raise ValueError('Qwen image prompt must have 20-1200 characters.')
    if any(ord(c) < 32 for c in prompt):
        raise ValueError('Qwen image prompt contains control characters.')
    return prompt


def workflow(config, prompt, prefix):
    return {
        '1': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': config['checkpoint']}},
        '2': {'class_type': 'CLIPTextEncode', 'inputs': {'text': prompt, 'clip': ['1', 1]}},
        '3': {'class_type': 'CLIPTextEncode', 'inputs': {
            'text': 'photograph, photorealistic, blurry, text, letters, watermark, logo, modern buildings, cars',
            'clip': ['1', 1]}},
        '4': {'class_type': 'EmptyLatentImage', 'inputs': {
            'width': config['width'], 'height': config['height'], 'batch_size': 1}},
        '5': {'class_type': 'KSampler', 'inputs': {
            'model': ['1', 0], 'positive': ['2', 0], 'negative': ['3', 0], 'latent_image': ['4', 0],
            'seed': config['seed'], 'steps': config['steps'], 'cfg': 7.0,
            'sampler_name': 'euler', 'scheduler': 'normal', 'denoise': 1.0}},
        '6': {'class_type': 'VAEDecode', 'inputs': {'samples': ['5', 0], 'vae': ['1', 2]}},
        '7': {'class_type': 'SaveImage', 'inputs': {'images': ['6', 0], 'filename_prefix': prefix}},
    }


def smoke(config):
    from ai_software_company.providers.base import ChatMessage, ChatRequest
    from ai_software_company.providers.ollama import OllamaProvider
    from ai_software_company.providers.settings import OllamaConfig
    from PIL import Image, ImageStat

    services = start(config)
    queue = request(COMFY_URL, '/queue')
    if queue.get('queue_running') or queue.get('queue_pending'):
        raise RuntimeError('ComfyUI is busy; retry the smoke test after the existing job finishes.')
    # Sequential model residency is essential on the 6 GiB GPU.
    request(COMFY_URL, '/free', {'unload_models': True, 'free_memory': True})
    run_id = datetime.now(timezone.utc).strftime('smoke-%Y%m%d-%H%M%S-%f')
    output = STATE / run_id
    output.mkdir(parents=True, exist_ok=False)
    instruction = (
        'Return JSON with exactly one field, prompt. Write a concise English image prompt, '
        '45 to 60 words, describing an interpretive wide landscape panel for a historical comic. '
        'Subject: a rocky plateau in the Deccan, a winding river, a distant Indian hill fort, '
        'warm late-afternoon light. Specify ink outlines, hand-painted colors, rich comic-book '
        'illustration, no text or lettering. Avoid claiming an exact historical reconstruction.')
    schema = {'type': 'object', 'additionalProperties': False, 'required': ['prompt'],
              'properties': {'prompt': {'type': 'string'}}}
    provider = OllamaProvider(OllamaConfig(model=config['ollama_model'], num_predict=256,
                                         temperature=0.2, keep_alive_seconds=0, timeout_seconds=600))
    began = time.monotonic()
    print('Qwen: writing the image prompt...', flush=True)
    response = provider.chat(ChatRequest((ChatMessage('user', instruction),), think=False,
                                         json_schema=json.dumps(schema), max_output_tokens=256))
    record = {'instruction': instruction, 'response': response.content, 'model': response.model,
              'finish_reason': response.finish_reason, 'seconds': round(time.monotonic() - began, 3)}
    (output / 'qwen.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
    if response.truncated:
        raise RuntimeError('Qwen truncated the response; inspect the saved qwen.json.')
    prompt = validate_prompt(json.loads(response.content))
    graph = workflow(config, prompt, 'HistoryForge/' + run_id)
    (output / 'workflow.json').write_text(json.dumps(graph, indent=2), encoding='utf-8')
    print('ComfyUI: generating the local reference image...', flush=True)
    began = time.monotonic()
    submitted = request(COMFY_URL, '/prompt', {'prompt': graph, 'client_id': run_id})
    if submitted.get('node_errors'):
        raise RuntimeError(f"Invalid workflow: {submitted['node_errors']}")
    prompt_id = submitted['prompt_id']
    (output / 'job.json').write_text(json.dumps(submitted, indent=2), encoding='utf-8')
    deadline = time.monotonic() + 1200
    while time.monotonic() < deadline:
        history = request(COMFY_URL, '/history/' + urllib.parse.quote(prompt_id, safe=''))
        if prompt_id in history:
            break
        time.sleep(2)
    else:
        raise RuntimeError(f'Image generation timed out; job {prompt_id} may still be queued/running.')
    entry = history[prompt_id]
    (output / 'history.json').write_text(json.dumps(entry, indent=2), encoding='utf-8')
    if entry.get('status', {}).get('status_str') != 'success':
        raise RuntimeError(f'Image generation failed. See {output / "history.json"}')
    query = urllib.parse.urlencode(entry['outputs']['7']['images'][0])
    image_bytes = request(COMFY_URL, '/view?' + query)
    with Image.open(io.BytesIO(image_bytes)) as img:
        img.load()
        if img.size != (config['width'], config['height']):
            raise RuntimeError('Unexpected generated image dimensions.')
        if max(ImageStat.Stat(img.convert('RGB')).stddev) < 2:
            raise RuntimeError('The generator produced a blank image.')
    (output / 'reference.png').write_bytes(image_bytes)
    report = {'status': 'passed', 'services': services, 'qwen_seconds': record['seconds'],
              'image_seconds': round(time.monotonic() - began, 3),
              'image_sha256': hashlib.sha256(image_bytes).hexdigest(),
              'dimensions': [config['width'], config['height']], 'config': config,
              'scope': 'Qwen -> local reference image; no automatic episode or human editorial approval.'}
    (output / 'result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    request(COMFY_URL, '/free', {'unload_models': True, 'free_memory': True})
    print(json.dumps({'output': str(output), **report}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('start', 'status', 'smoke'))
    args = parser.parse_args()
    config = json.loads((ROOT / 'config/local-runtime.json').read_text(encoding='utf-8'))
    config.update(RUNTIME.get('local_ai', {}))
    try:
        if args.command == 'smoke':
            smoke(config)
        else:
            print(json.dumps(start(config) if args.command == 'start' else status(config), indent=2))
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f'Local runtime: {exc}\n')


if __name__ == '__main__':
    main()
