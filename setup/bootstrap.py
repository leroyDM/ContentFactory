"""Windows restore engine. Standard library only; downloads happen only in install mode."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    if path.is_file() and path.read_text(encoding="utf-8-sig") == content:
        return
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def normalized(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def inside(root, relative):
    root = Path(root).absolute()
    candidate = root / relative
    if not candidate.is_relative_to(root) or ".." in candidate.parts:
        raise ValueError("Destination escapes its declared installation folder")
    for item in (candidate, *candidate.parents):
        if item.is_symlink() or (hasattr(item, "is_junction") and item.is_junction()):
            raise ValueError(f"Linked installation path is not allowed: {item}")
    return candidate


def run(argv, *, cwd=None, timeout=1800, capture=True, env=None):
    result = subprocess.run([str(x) for x in argv], cwd=cwd, env=env,
                            capture_output=capture, text=True, encoding="utf-8", errors="replace",
                            timeout=timeout, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {Path(str(argv[0])).name}\n"
                           + ((result.stderr or result.stdout or "")[-2500:] if capture else "See output above."))
    return (result.stdout or "").strip()


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if urllib.parse.urlsplit(req.full_url).netloc != urllib.parse.urlsplit(newurl).netloc:
            redirected.remove_header("Authorization")
        return redirected


HTTP = urllib.request.build_opener(SafeRedirect())
LOCAL_HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def fetch(url, destination, expected, size=None, fallbacks=()):
    """Never replace an existing mismatched dependency or activate an unchecked download."""
    destination = inside(Path(destination).parent, Path(destination).name)
    if destination.is_file():
        if (size is None or destination.stat().st_size == size) and sha(destination) == expected:
            return False
        raise RuntimeError(f"Existing file differs from the pinned download: {destination}. Move it aside and rerun setup.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = inside(destination.parent, destination.name + ".part")
    urls = [url, *fallbacks]
    if any(urllib.parse.urlsplit(alternative).hostname != urllib.parse.urlsplit(url).hostname for alternative in fallbacks):
        raise ValueError('Download fallbacks must use the same official host')
    print(f"Download: {destination.name}", flush=True)
    digest = hashlib.sha256()
    count = 0
    for attempt in range(5):
        digest, count = hashlib.sha256(), 0
        selected_url = urls[attempt % len(urls)]
        headers = {"User-Agent": "ContentFactory-Restore/1"}
        token = os.environ.get("HF_TOKEN")
        if token and urllib.parse.urlsplit(selected_url).hostname == "huggingface.co":
            headers["Authorization"] = "Bearer " + token
        try:
            with HTTP.open(urllib.request.Request(selected_url, headers=headers), timeout=60) as source, partial.open("wb") as out:
                while chunk := source.read(1024 * 1024):
                    count += len(chunk)
                    if count > (size if size is not None else 20 * 1024**3):
                        raise RuntimeError("Download exceeded its expected size")
                    digest.update(chunk)
                    out.write(chunk)
            break
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403):
                raise RuntimeError("Download access was denied. Accept any model terms on its official page and set HF_TOKEN locally; never put a token in Git or chat.") from None
            if exc.code not in (408, 429, 500, 502, 503, 504) or attempt == 4:
                raise RuntimeError(f"Official download returned HTTP {exc.code} for {destination.name}") from None
        except OSError:
            if attempt == 4:
                raise RuntimeError(f"Connection failed repeatedly for {destination.name}. The incomplete download was not activated; rerun setup after connectivity is restored.") from None
        time.sleep(2 ** attempt)
    if (size is not None and count != size) or digest.hexdigest() != expected:
        raise RuntimeError(f"Downloaded checksum/size mismatch: {destination.name}; .part was not activated")
    partial.replace(destination)
    return True


def extract_zip(archive, destination, *, strip_root=False, selected=None):
    destination = Path(destination)
    with zipfile.ZipFile(archive) as source:
        entries = source.infolist()
        if sum(entry.file_size for entry in entries) > 30 * 1024**3:
            raise ValueError("Archive is too large")
        selected_names = set()
        for entry in entries:
            if entry.is_dir():
                continue
            if (entry.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Archive contains a symbolic link")
            relative = Path(entry.filename)
            if relative.is_absolute() or ".." in relative.parts or ":" in entry.filename:
                raise ValueError("Unsafe archive member")
            if selected is not None:
                if relative.name not in selected:
                    continue
                relative = Path(relative.name)
                if relative.name in selected_names:
                    raise ValueError("Duplicate selected archive member")
                selected_names.add(relative.name)
            elif strip_root:
                relative = Path(*relative.parts[1:])
            target = inside(destination, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                raise ValueError(f"Refusing to overwrite extracted file: {target}")
            with source.open(entry) as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)
        if selected is not None and selected_names != set(selected):
            raise ValueError("Required archive members are missing")


def model_url(repo, revision, filename, repo_type="model"):
    prefix = "spaces/" if repo_type == "space" else ""
    return f"https://huggingface.co/{prefix}{repo}/resolve/{revision}/{urllib.parse.quote(filename, safe='/')}"


def package_inventory(python):
    if not Path(python).is_file():
        return {}
    code = "import importlib.metadata as m,json; print(json.dumps({d.metadata['Name']:{'version':d.version,'direct':json.loads(d.read_text('direct_url.json') or '{}')} for d in m.distributions() if d.metadata['Name']}))"
    try:
        return {normalized(k): v for k, v in json.loads(run([python, "-B", "-c", code], timeout=45)).items()}
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired):
        return {}


def requirements(path, sources):
    result = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if " @ " in line:
            name, url = line.split(" @ ", 1)
            metadata = sources[normalized(name)]
            result.append({"name": normalized(name), "version": metadata["version"], "commit": metadata["commit"], "line": line})
        else:
            name, version = line.split("==", 1)
            result.append({"name": normalized(name), "version": version, "line": line})
    return result


def missing_packages(inventory, wanted):
    missing = []
    for item in wanted:
        present = inventory.get(item["name"], {})
        matches = present.get("version") == item["version"]
        if matches and item.get("commit"):
            direct = present.get("direct", {})
            matches = (direct.get("vcs_info", {}).get("commit_id") == item["commit"]
                       or item["commit"] in direct.get("url", ""))
        if not matches:
            missing.append(item)
    return missing


def local_advice(hardware, eligible, cache_path, caller=None):
    """At most one short local request per hardware/catalogue signature; never accepts code."""
    facts = {key: hardware[key] for key in ("ram_gib", "cores", "gpus")}
    signature = hashlib.sha256(json.dumps([facts, eligible, 1], sort_keys=True).encode()).hexdigest()
    if Path(cache_path).exists():
        cached = read(cache_path)
        if cached.get("signature") == signature and cached.get("profile") in eligible:
            return cached
    endpoint = "http://127.0.0.1:11434"
    def request(route, body=None):
        req = urllib.request.Request(endpoint + route, data=None if body is None else json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with LOCAL_HTTP.open(req, timeout=90) as response:
            return json.load(response)
    api = caller or request
    tags = api("/api/tags")
    available = {row["name"] for row in tags["models"]}
    model = next((name for name in ("qwen3:8b", "gemma4:e2b-it-qat") if name in available), None)
    if not model:
        raise RuntimeError("No supported local advisor model is already installed; rules will be used without downloading an advisor model.")
    prompt = ("Choose one allowed setup profile. Return JSON only. Do not propose software, commands or new models. "
              "Standard uses approved voices + SD1.5; high uses identical approved voices + SDXL; core has no generation. "
              "Prefer high quality when memory permits. Facts: " + json.dumps(facts, separators=(",", ":"))
              + ". Allowed: " + ",".join(eligible))
    response = api("/api/generate", {"model": model, "prompt": prompt, "stream": False, "think": False,
                 "format": {"type": "object", "properties": {"profile": {"type": "string", "enum": eligible}},
                            "required": ["profile"], "additionalProperties": False},
                 "options": {"num_ctx": 1024, "num_predict": 64, "temperature": 0}, "keep_alive": 0})
    value = json.loads(response["response"])
    if set(value) != {"profile"} or value["profile"] not in eligible:
        raise ValueError("Advisor returned a profile outside the hardware allowlist")
    result = {"signature": signature, "profile": value["profile"], "model": model,
              "prompt_tokens": response.get("prompt_eval_count"), "output_tokens": response.get("eval_count")}
    write(cache_path, result)
    return result


class Installer:
    def __init__(self, root, install_root, hardware, uv, *, check=False, verify=False):
        self.root, self.shared = Path(root).absolute(), Path(install_root).absolute()
        self.setup = self.root / "setup"
        self.spec = read(self.setup / "dependencies.json")
        self.project, self.profile = self.spec["project"], hardware["profile"]
        self.hardware, self.uv, self.check, self.verify = hardware, uv, check, verify
        self.local = read(self.root / ".runtime.json") if (self.root / ".runtime.json").exists() else {}
        self.registry_path = self.shared / 'runtime-components.json'
        self.registry = read(self.registry_path) if self.registry_path.is_file() else {}
        self.cf = self.root if self.project == "contentfactory" else self.root.parent / "ContentFactory"
        self.news = self.root if self.project == "news" else self.root.parent / "News - Channel"
        self.rows, self.config = [], {"schema": 1, "project": self.project, "shared_root": str(self.shared),
                                    "base_python": sys.executable, "profile": self.profile}
        self.environ = dict(os.environ, UV_CACHE_DIR=str(self.shared / "cache/uv"),
                            UV_LINK_MODE="copy", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1",
                            UV_PYTHON_DOWNLOADS="never", HF_HUB_DISABLE_TELEMETRY="1")

    def row(self, name, status, path=None, **details):
        self.rows.append({"name": name, "status": status, "path": str(path) if path else None, **details})
        print(f"{status.upper():12} {name}" + (f" -> {path}" if path else ""), flush=True)

    def candidates(self, key, *paths):
        values = ([Path(self.local[key])] if self.local.get(key) else [])
        if self.registry.get(key):
            values.append(Path(self.registry[key]))
        values += [Path(p) for p in paths]
        return list(dict.fromkeys(values))

    def env(self, name, key, legacy, *, torch=False):
        wanted = requirements(self.setup / "locks" / f"{name}.txt", self.spec["source_packages"])
        if torch:
            wheels = self.spec["torch"][name]
            wanted += [{"name": package, "version": version + "+" + wheels["cuda"], "line": package + "==" + version + "+" + wheels["cuda"]}
                       for package, version in wheels.items() if package != "cuda"]
        destination = self.shared / "envs" / name
        python = destination / "Scripts/python.exe"
        for candidate in self.candidates(key, Path(legacy) / "Scripts/python.exe", python):
            if candidate.is_file() and not missing_packages(package_inventory(candidate), wanted):
                self.row(name + " packages", "ready", candidate)
                self.config[key] = str(candidate)
                return candidate
        missing = missing_packages(package_inventory(python), wanted)
        self.row(name + " packages", "missing", python, packages=[item["line"] for item in missing])
        if not self.check:
            if not python.is_file():
                if destination.exists() and any(destination.iterdir()):
                    raise RuntimeError(f"Incomplete/unmanaged environment: {destination}. Move it aside and rerun.")
                run([self.uv, "venv", "--python", sys.executable, destination], env=self.environ)
            if torch:
                wheel_names = set(self.spec["torch"][name]) - {"cuda"}
                wheel_missing = [item["line"] for item in missing if item["name"] in wheel_names]
                if wheel_missing:
                    run([self.uv, "pip", "install", "--python", python, "--no-deps", "--index-url",
                         "https://download.pytorch.org/whl/" + self.spec["torch"][name]["cuda"], *wheel_missing], env=self.environ, capture=False)
                missing = [item for item in missing if item["name"] not in wheel_names]
            if missing:
                request_file = self.root / ".setup" / (name + "-missing.txt")
                request_file.write_text("\n".join(item["line"] for item in missing) + "\n", encoding="utf-8")
                run([self.uv, "pip", "install", "--python", python, "--no-deps", "-r", request_file], env=self.environ, capture=False)
            remaining = missing_packages(package_inventory(python), wanted)
            if remaining:
                raise RuntimeError("Package verification failed: " + ", ".join(item["name"] for item in remaining))
        self.config[key] = str(python)
        return python

    def files(self, name, key, candidates, relative_records, manifests=None):
        chosen = None
        for candidate in self.candidates(key, *candidates):
            good = True
            for relative, item in relative_records:
                path = inside(candidate, relative)
                if (not path.is_file() or (item.get("bytes") is not None and path.stat().st_size != item["bytes"])
                    or ((self.verify or not self.check) and sha(path) != item["sha256"])):
                    good = False
                    break
            if good:
                chosen = candidate
                break
        if chosen is None:
            chosen = Path(candidates[-1])
            self.row(name, "missing", chosen, files=len(relative_records))
            if not self.check:
                for relative, item in relative_records:
                    fetch(item["url"], inside(chosen, relative), item["sha256"], item.get("bytes"), item.get('fallback_urls', ()))
        else:
            self.row(name, "verified" if self.verify or not self.check else "present", chosen,
                     integrity="sha256" if self.verify or not self.check else "file presence/size only; use -Verify for hashes")
        if not self.check and manifests:
            for relative, value in manifests.items():
                target = inside(chosen, relative)
                if target.exists() and read(target) != value:
                    raise RuntimeError(f"Existing model manifest differs: {target}")
                write(target, value)
        self.config[key] = str(chosen)
        return chosen

    def ffmpeg(self):
        candidates = self.candidates("ffmpeg_dir", self.cf / "HistoryForge/.tools/ffmpeg", self.shared / "ffmpeg/9.0.1")
        for folder in candidates:
            if (folder / "ffmpeg.exe").is_file() and (folder / "ffprobe.exe").is_file():
                output = run([folder / "ffmpeg.exe", "-version"], timeout=15)
                if "ffmpeg version " + self.spec["ffmpeg"]["version"] in output:
                    self.config["ffmpeg_dir"] = str(folder)
                    existing = folder.parent / "media-manifest.json" if folder == self.cf / "HistoryForge/.tools/ffmpeg" else folder / "manifest.json"
                    self.config["ffmpeg_manifest"] = str(existing)
                    self.row("FFmpeg/ffprobe", "ready", folder)
                    if not self.check:
                        if not existing.is_file():
                            write(existing, {"files": {name: sha(folder / name) for name in ("ffmpeg.exe", "ffprobe.exe")}})
                        else:
                            expected = read(existing)["files"]
                            for name in ("ffmpeg.exe", "ffprobe.exe"):
                                expected_sha = expected.get(name) or expected.get(".tools/ffmpeg/" + name) or expected.get(".tools\\ffmpeg\\" + name)
                                if sha(folder / name) != expected_sha:
                                    raise RuntimeError("Existing FFmpeg hash differs from its installation manifest")
                    return
        folder = candidates[-1]
        self.row("FFmpeg/ffprobe", "missing", folder)
        self.config.update(ffmpeg_dir=str(folder), ffmpeg_manifest=str(folder / "manifest.json"))
        if not self.check:
            archive = self.shared / "downloads/ffmpeg-9.0.1.zip"
            item = self.spec["ffmpeg"]
            fetch(item["url"], archive, item["sha256"])
            extract_zip(archive, folder, selected={"ffmpeg.exe", "ffprobe.exe", "LICENSE"})
            write(folder / "manifest.json", {"version": item["version"], "archive_sha256": item["sha256"],
                  "files": {name: sha(folder / name) for name in ("ffmpeg.exe", "ffprobe.exe")}})

    def chatterbox(self):
        self.env("chatterbox", "voice_python", self.news / ".venv-chatterbox", torch=True)
        if self.project == 'news':
            self.config['news_python'] = self.config['voice_python']
        identity = read(self.setup / "manifests/chatterbox-approval.json")["voice_identity"]
        records = []
        for item in identity["assets"]["files"]:
            records.append(("Weights/" + item["file"], {**item, "url": model_url(item["repository"], item["revision"], item["file"]),
                'fallback_urls': [model_url(item['repository'], 'main', item['file'])]}))
        source = identity["source"]
        for item in identity["source_files"]:
            records.append(("Runtime/" + item["file"], {**item, "url": model_url(source["repository"], source["revision"], item["file"], "space"),
                'fallback_urls': [model_url(source['repository'], revision, item['file'], 'space').replace('/resolve/', '/raw/')
                                  for revision in (source['revision'], 'main')]}))
        self.files("Chatterbox voice and source", "chatterbox_model", [self.news / "Models/ChatterboxHindi", self.shared / "models/ChatterboxHindi"], records,
                   {"Runtime/Source.json": source})
        self.voice_support(identity)

    def voice_support(self, identity):
        """Both independent checkouts install the same small adapter and reference once."""
        source = self.setup / 'voice_engine.py'
        expected = sha(source)
        targets = [
            ('voice_backend', source, self.shared / 'voices/aman' / expected / 'voice_engine.py', expected),
            ('voice_reference', inside(self.root, self.spec.get('voice_reference_asset', 'setup/assets/aman-reference.wav')),
             self.shared / 'voices/aman/reference.wav', identity['reference_sha256']),
        ]
        for key, bundled, target, checksum in targets:
            if sha(bundled) != checksum:
                raise RuntimeError('Bundled shared voice asset changed: ' + str(bundled))
            candidates = (self.candidates(key, self.news / identity['reference'], target)
                          if key == 'voice_reference' else self.candidates(key, target))
            chosen = next((path for path in candidates if path.is_file() and sha(path) == checksum), None)
            self.row(key, 'ready' if chosen else 'missing', chosen or target)
            if chosen is None:
                chosen = target
                if not self.check:
                    if target.exists():
                        raise RuntimeError('Shared voice asset differs; refusing to overwrite: ' + str(target))
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(bundled, target)
            self.config[key] = str(chosen)

    def migrate_voice_config(self):
        if self.project != 'contentfactory' or self.check:
            return
        path = self.root / 'HistoryForge/config/voice.json'
        if not path.exists():
            return
        previous = read(path)
        if previous.get('model_repository') == 'ai4bharat/indic-parler-tts':
            backup = self.root / '.setup/retired-parler-voice-config.json'
            if not backup.exists():
                write(backup, previous)
            write(path, read(self.root / 'HistoryForge/config/voice.template.json'))

    def app(self):
        if self.project == "contentfactory":
            python = self.env("history", "app_python", self.cf / "HistoryForge/.venv")
            if not self.check:
                roots = [("ai_software_company", self.root / "AI-Software-Company", "src"), ("historyforge", self.root / "HistoryForge", "")]
                for module, folder, subdir in roots:
                    code = f"import importlib.util; s=importlib.util.find_spec({module!r}); print(s.origin if s else '')"
                    origin = run([python, "-B", "-c", code], cwd=self.shared)
                    expected = folder / subdir / module / "__init__.py"
                    if not origin or Path(origin).resolve() != expected.resolve():
                        run([self.uv, "pip", "install", "--python", python, "--no-deps", "-e", folder], env=self.environ, capture=False)
        elif self.profile == "core":
            self.env("news-core", "news_python", self.news / ".venv-chatterbox")

    def seed(self):
        manifest = self.setup / "seed-files.json"
        if not manifest.exists():
            return
        for relative in read(manifest):
            target = inside(self.root, relative)
            source = inside(self.root / "assets/seed", relative)
            if not target.exists():
                self.row("Required project asset", "missing", target)
                if not self.check:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, target)
        # Existing data, user settings, references and output are never overwritten.

    def comfy(self):
        existing = self.cf / "AI/ComfyUI"
        source = self.spec["comfyui"]
        base = self.shared / "comfyui"
        matched = False
        for candidate in self.candidates("comfy_root", existing, base):
            if not (candidate / "app/main.py").is_file():
                continue
            marker = candidate / "app/.contentfactory-source.json"
            try:
                revision = read(marker)["commit"] if marker.exists() else run(["git", "-c", "safe.directory=" + str(candidate / "app"), "-C", candidate / "app", "rev-parse", "HEAD"], timeout=15)
                if revision == source["commit"]:
                    base = candidate
                    matched = True
                    break
            except (OSError, RuntimeError):
                pass
        if (base / "app").exists() and not matched:
            raise RuntimeError(f"ComfyUI source at {base} does not match the pinned revision. Move that installation aside and rerun setup.")
        self.config["comfy_root"] = str(base)
        app = base / "app"
        self.row("ComfyUI source", "ready" if (app / "main.py").exists() else "missing", app)
        if not self.check and not (app / "main.py").exists():
            archive = self.shared / "downloads" / ("comfyui-" + source["commit"] + ".zip")
            fetch(source["url"], archive, source["sha256"])
            extract_zip(archive, app, strip_root=True)
            write(app / ".contentfactory-source.json", {"commit": source["commit"], "sha256": source["sha256"]})
        self.env("comfyui", "comfy_python", existing / ".venv", torch=True)
        checkpoint = self.spec["high_checkpoint" if self.profile == "high" else "checkpoint"]
        record = {**checkpoint, "url": model_url(checkpoint["repository"], checkpoint["revision"], checkpoint["file"])}
        models = self.files("Visual checkpoint", "comfy_models", [existing / "Models", base / "Models"], [("checkpoints/" + checkpoint["file"], record)])
        self.config["local_ai"] = {"checkpoint": checkpoint["file"], "checkpoint_sha256": checkpoint["sha256"],
                                   "checkpoint_repository": checkpoint["repository"], "checkpoint_revision": checkpoint["revision"],
                                   "width": 1024 if self.profile == "high" else 768, "height": 576 if self.profile == "high" else 432,
                                   "steps": 25 if self.profile == "high" else 20}

    def ollama(self):
        endpoint = "http://127.0.0.1:11434"
        def tags():
            with urllib.request.urlopen(endpoint + "/api/tags", timeout=3) as response:
                return {item["name"] for item in json.load(response)["models"]}
        binary = next((p for p in self.candidates("ollama_exe", shutil.which("ollama") or "missing-ollama",
                        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Ollama/ollama.exe", self.shared / "ollama/ollama.exe") if p.is_file()), None)
        try:
            available = tags()
            running = True
        except (OSError, ValueError):
            available, running = set(), False
        if not binary:
            binary = self.shared / "ollama/ollama.exe"
            self.row("Ollama application", "missing", binary)
            if not self.check:
                archive = self.shared / "downloads/ollama.zip"
                item = self.spec["ollama"]
                fetch(item["url"], archive, item["sha256"])
                extract_zip(archive, binary.parent)
        else:
            self.row("Ollama application", "ready", binary)
        self.config["ollama_exe"] = str(binary)
        # Reuse a pre-existing server and its model location. Never kill or reconfigure it.
        model_candidates = self.candidates('ollama_models_dir',
            Path(os.environ.get('OLLAMA_MODELS') or 'missing-ollama-models'),
            Path.home() / '.ollama/models', self.shared / 'models/Ollama')
        model_folder = next((p for p in model_candidates if (p / 'manifests').is_dir()), self.shared / 'models/Ollama')
        self.config["ollama_models_dir"] = str(model_folder)
        if not self.check and not running:
            env = dict(self.environ, OLLAMA_HOST="127.0.0.1:11434", OLLAMA_MODELS=self.config["ollama_models_dir"])
            log_path = self.root / ".setup/ollama.log"
            with log_path.open("ab") as log:
                process = subprocess.Popen([str(binary), "serve"], env=env, stdin=subprocess.DEVNULL,
                                           stdout=log, stderr=log, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            for _ in range(60):
                try:
                    available = tags()
                    break
                except (OSError, ValueError):
                    if process.poll() is not None:
                        raise RuntimeError(f"Ollama exited; see {log_path}")
                    time.sleep(1)
            else:
                raise RuntimeError(f"Ollama did not become ready; see {log_path}")
        for name in self.spec["ollama_models"]:
            self.row("Ollama model " + name, "ready" if name in available else "missing")
            if not self.check and name not in available:
                run([binary, "pull", name], env=dict(self.environ, OLLAMA_HOST=endpoint), timeout=7200, capture=False)

    def execute(self):
        self.row("Python 3.12", "ready", sys.executable)
        self.ffmpeg()
        self.app()
        self.seed()
        if self.profile != "core":
            self.chatterbox()
            if self.project == "contentfactory":
                self.comfy()
            self.ollama()
        else:
            self.row("New narration / AI generation", "unsupported", detail="Core mode preserves approved model quality; GPU generation is unavailable on this profile.")
        report = {"project": self.project, "profile": self.profile, "mode": "check" if self.check else "install",
                  "hardware": self.hardware, "components": self.rows, "paths": self.config,
                  "cloud_ai_tokens": 0, "notes": "Ready/present dependencies were reused; no production data is replaced."}
        if not self.check:
            runtime_file = self.root / '.runtime.json'
            previous = runtime_file.read_bytes() if runtime_file.is_file() else None
            write(runtime_file, self.config)
            try:
                self.verify_runtime()
                if self.profile != 'core':
                    self.migrate_voice_config()
            except Exception:
                if previous is None:
                    runtime_file.unlink()
                else:
                    runtime_file.write_bytes(previous)
                raise
            for row in self.rows:
                if row['status'] == 'missing':
                    row['status'], row['action'] = 'ready', 'installed'
            report["verification"] = "passed"
            shared_keys = ('base_python', 'ffmpeg_dir', 'ffmpeg_manifest', 'voice_python',
                           'chatterbox_model', 'voice_backend', 'voice_reference', 'comfy_root',
                           'comfy_python', 'comfy_models', 'ollama_exe', 'ollama_models_dir')
            self.registry.update({key: self.config[key] for key in shared_keys if self.config.get(key)})
            write(self.registry_path, self.registry)
        write(self.root / ".setup/dependency-status.json", report)
        print("\nDependency report: " + str(self.root / ".setup/dependency-status.json"))
        if self.profile == "core":
            print("Core tools are available. This PC has not been declared ready for full AI/voice production.")
        return report

    def verify_runtime(self):
        run([Path(self.config["ffmpeg_dir"]) / "ffmpeg.exe", "-version"], timeout=15)
        python = self.config.get("app_python") or self.config["news_python"]
        if self.project == "contentfactory":
            run([python, "-B", "-c", "import historyforge, ai_software_company; from PIL import Image"], cwd=self.root / "HistoryForge")
        else:
            run([python, "-B", "-c", "import sys; sys.path.insert(0,'src/news'); import news_studio"], cwd=self.root)
        if self.profile != "core":
            key = "voice_python"
            run([self.config[key], "-B", "-c", "import torch; assert torch.cuda.is_available(), 'CUDA unavailable'; x=torch.ones(8,device='cuda'); assert x.sum().item()==8; print(torch.cuda.get_device_name())"], timeout=300)
        print("Installed runtime import/tool checks passed. Review a new full production before publishing.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--install-root", type=Path, required=True)
    parser.add_argument("--hardware", type=Path, required=True)
    parser.add_argument("--uv", required=True)
    parser.add_argument("--selection", choices=("rules", "localai"), default="rules")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args(argv)
    hardware = read(args.hardware)
    if hardware.get("profile") not in ("core", "standard", "high"):
        raise ValueError("Invalid hardware profile; use Setup.ps1")
    if args.selection == "localai" and not args.check:
        eligible = {"core": ["core"], "standard": ["standard"], "high": ["standard", "high"]}[hardware["profile"]]
        if len(eligible) > 1:
            try:
                recommendation = local_advice(hardware, eligible, args.root / ".setup/advisor-cache.json")
                hardware["profile"] = recommendation["profile"]
                print("Local advisor selected:", hardware["profile"], "; no cloud/API tokens used.")
            except (OSError, ValueError, RuntimeError, KeyError) as exc:
                print("Local advisor unavailable; using the deterministic hardware rules:", type(exc).__name__)
        else:
            print("Only one full-quality profile is supported; no AI request is needed.")
    if not args.check:
        args.install_root.mkdir(parents=True, exist_ok=True)
        minimum = 5 if hardware["profile"] == "core" else 45
        # A completed install need not reserve the fresh-download allowance again.
        if not (args.root / ".runtime.json").exists() and shutil.disk_usage(args.install_root).free < minimum * 1024**3:
            raise RuntimeError(f"A fresh {hardware['profile']} install needs approximately {minimum} GiB free, including download/install headroom.")
    installer = Installer(args.root, args.install_root, hardware, args.uv, check=args.check, verify=args.verify)
    report = installer.execute()
    return 2 if args.check and any(row['status'] == 'missing' for row in report['components']) else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print("Setup stopped: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
