"""Verify the framework and a clean installed wheel; real model calls are opt-in."""

from __future__ import annotations

from datetime import datetime, timezone
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import NamedTemporaryFile, TemporaryDirectory
import uuid

from ai_software_company.workspace import Workspace
from ai_software_company.config import load_config


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also verify installed CLI against local Ollama/Qwen3")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    workspace = Workspace(root, root.parent)
    workspace.validate()
    uv = shutil.which("uv")
    if uv is None:
        raise RuntimeError("Verification requires uv on PATH.")
    evidence = workspace.checked_path("instructions/evidence/v1-validation.json", for_write=True)
    evidence.parent.mkdir(exist_ok=True)
    environment = os.environ.copy()
    environment["UV_CACHE_DIR"] = str(workspace.checked_path(".tools/uv-cache"))
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    report = {"started_at_utc": datetime.now(timezone.utc).isoformat(), "status": "running", "steps": [],
              "live_requested": args.live}
    def source_hashes():
        return {path.relative_to(root).as_posix():hashlib.sha256(path.read_bytes()).hexdigest()
                for directory in ('src','tests','scripts') for path in (root/directory).rglob('*.py')}
    report['source_hashes'] = source_hashes()

    def save() -> None:
        workspace.checked_path(evidence, for_write=True)
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=evidence.parent, suffix=".tmp", delete=False) as stream:
            json.dump(report, stream, indent=2)
            temporary = Path(stream.name)
        temporary.replace(evidence)

    def run(name: str, command: list[str], expected: int = 0, cwd: Path | None = None,
            timeout: float = 180) -> str:
        print(f"Running {name}...", flush=True)
        working_directory = root if cwd is None else workspace.checked_path(cwd)
        record: dict[str, object] = {"name": name, "command": command, "cwd": str(working_directory),
                                     "expected_exit": expected, "timeout_seconds": timeout}
        report["steps"].append(record)
        try:
            result = subprocess.run(command, cwd=working_directory, env=environment, capture_output=True,
                                    text=True, encoding="utf-8", errors="replace", timeout=timeout)
            record.update(exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr)
            save()
            if result.returncode != expected:
                raise RuntimeError(f"{name} returned {result.returncode}; expected {expected}.")
            print(f"PASS {name} (exit {result.returncode})", flush=True)
            return result.stdout
        except subprocess.TimeoutExpired:
            record.update(exit_code=None, error=f"Timed out after {timeout} seconds")
            save()
            raise RuntimeError(f"{name} timed out.") from None

    try:
        run("pytest", [sys.executable, "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider"], timeout=300)
        run("source-and-wheel-build", [sys.executable, "-m", "build", "--installer", "uv"])
        source_archive = root / "dist/ai_software_company-0.1.0.tar.gz"
        wheel = root / "dist/ai_software_company-0.1.0-py3-none-any.whl"
        with tarfile.open(source_archive) as archive:
            names = {"/".join(Path(name).parts[1:]) for name in archive.getnames()}
        required = {".ai-company.json", "company.toml", "tests/conftest.py", "pyproject.toml", "uv.lock",
                    "examples/project-state.json", "src/ai_software_company/state/repository.py",
                    "examples/provider-prompt.txt", "src/ai_software_company/providers/ollama.py",
                    "tests/provider_stub.py", "src/ai_software_company/runtime/orchestrator.py",
                    "src/ai_software_company/execution/local.py", "tests/test_runtime.py"}
        if not required <= names:
            raise RuntimeError("Source archive is missing required foundation or test files.")
        report["archive_check"] = {"required_files": sorted(required), "passed": True}
        report["artifacts"] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                               for path in (source_archive, wheel)}
        fresh = workspace.checked_path(f".tools/wheel-acceptance-{uuid.uuid4().hex[:12]}", for_write=True)
        run("fresh-environment", [sys.executable, "-m", "venv", "--without-pip", str(fresh)])
        python = fresh / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        run("offline-wheel-install", [uv, "pip", "install", "--python", str(python), "--offline", "--no-deps", str(wheel)])
        smoke = (
            "from pathlib import Path; import sys, ai_software_company as c; "
            "from importlib.metadata import requires; "
            "assert Path(c.__file__).is_relative_to(Path(sys.prefix)); "
            "assert not requires('ai-software-company'); "
            "print('Installed wheel:', c.__version__); print(c.__file__)"
        )
        run("isolated-installed-import", [str(python), "-I", "-B", "-c", smoke])
        run("installed-version", [str(python), "-I", "-B", "-m", "ai_software_company", "--version"])
        run("installed-runtime-lifecycle", [str(python),"-I","-B",str(root/"scripts/installed_runtime_acceptance.py"),str(root)])
        health_command = [str(python), "-I", "-B", "-m", "ai_software_company", "health",
                          "--root", str(root), "--workspace", str(root.parent), "--json"]
        health = json.loads(run("installed-health", health_command))
        if health["status"] != "ok":
            raise RuntimeError("Installed health check did not report ok.")
        rejected = health_command.copy()
        rejected[rejected.index("--workspace") + 1] = str(root)
        failure = json.loads(run("installed-boundary-rejection", rejected, expected=1))
        if failure["status"] != "failed":
            raise RuntimeError("Invalid authority was not rejected.")
        # Exercise installed state commands in a contained temporary workspace,
        # never creating example records in the real framework database.
        with TemporaryDirectory(prefix="state-acceptance-", dir=root / ".tools") as directory:
            state_root = workspace.checked_path(Path(directory), for_write=True)
            for name in (".ai-company.json", "company.toml", "pyproject.toml"):
                shutil.copyfile(root / name, state_root / name)
            snapshot = state_root / "snapshot.json"
            shutil.copyfile(root / "examples/project-state.json", snapshot)
            prefix = [str(python), "-I", "-B", "-m", "ai_software_company", "state"]
            authority = ["--root", str(state_root), "--workspace", str(state_root.parent)]
            run("installed-state-validate", prefix + ["validate", *authority, "--file", str(snapshot)], cwd=state_root)
            if (state_root / ".company").exists():
                raise RuntimeError("State validation created storage.")
            saved = json.loads(run("installed-state-save", prefix + ["save", *authority, "--file", str(snapshot)], cwd=state_root))
            shown = json.loads(run("installed-state-show", prefix + ["show", *authority, "--id", "example"], cwd=state_root))
            if saved != shown or saved["revision"] != 1:
                raise RuntimeError("Installed state did not survive a fresh process.")
            run("installed-stale-state-rejection", prefix + ["save", *authority, "--file", str(snapshot)], expected=1, cwd=state_root)
            saved["tasks"][0]["status"] = "IN_PROGRESS"
            snapshot.write_text(json.dumps(saved), encoding="utf-8")
            updated = json.loads(run("installed-state-update", prefix + ["save", *authority, "--file", str(snapshot)], cwd=state_root))
            loaded = json.loads(run("installed-state-reload", prefix + ["show", *authority, "--id", "example"], cwd=state_root))
            if updated != loaded or loaded["revision"] != 2 or loaded["tasks"][0]["status"] != "IN_PROGRESS":
                raise RuntimeError("Installed state update was not persisted.")
            report["state_acceptance"] = {"passed": True, "final_revision": loaded["revision"]}
            # Only the HTTP fixture comes from tests. The CLI runs under -I from
            # the fresh environment, importing the installed provider package.
            sys.path.insert(0, str(root / "tests"))
            from provider_stub import provider_server

            with provider_server() as (url, calls):
                (state_root / "company.toml").write_text(
                    '[project]\nid="ai-software-company"\n[ollama]\nbase_url=' + json.dumps(url), encoding="utf-8")
                prompt = state_root / "prompt.txt"
                prompt.write_text("Reply with exactly the word READY.", encoding="utf-8")
                provider_prefix = [str(python), "-I", "-B", "-m", "ai_software_company", "provider"]
                inspected = json.loads(run("installed-provider-check", provider_prefix + ["check", *authority], cwd=state_root))
                generated = json.loads(run("installed-provider-chat", provider_prefix + ["chat", *authority, "--file", str(prompt)], cwd=state_root))
                if not inspected["text_chat"] or inspected["tool_calls"] or generated["content"] != "READY":
                    raise RuntimeError("Installed provider did not satisfy the text contract.")
                if len(calls) != 3:
                    raise RuntimeError("Unexpected provider requests during installed acceptance.")
            with provider_server(lambda *_: (404, {"error": "private-error-sentinel"})) as (url, _):
                (state_root / "company.toml").write_text(
                    '[project]\nid="ai-software-company"\n[ollama]\nbase_url=' + json.dumps(url), encoding="utf-8")
                failed = run("installed-provider-failure", provider_prefix + ["check", *authority], expected=1, cwd=state_root)
                if json.loads(failed)["code"] != "model_not_found" or "private-error-sentinel" in failed:
                    raise RuntimeError("Installed provider failed error isolation.")
            report["provider_acceptance"] = {"passed": True, "transport": "loopback HTTP fixture"}
        if args.live:
            prefix = [str(python), "-I", "-B", "-m", "ai_software_company", "provider"]
            authority = ["--root", str(root), "--workspace", str(root.parent)]
            inspected = json.loads(run("live-installed-provider-check", prefix + ["check", *authority]))
            generated = json.loads(run("live-installed-provider-chat", prefix + ["chat", *authority,
                                  "--file", str(root / "examples/provider-prompt.txt")],
                                  timeout=2 * load_config(root / "company.toml").ollama.timeout_seconds + 10))
            if generated["status"] != "ok" or generated["content"].strip() != "READY":
                raise RuntimeError("Live provider did not complete the smoke prompt as requested.")
            report["live_acceptance"] = {"passed": True, "model": inspected["model"], "scope": "short text smoke only"}
        if source_hashes() != report['source_hashes']:
            raise RuntimeError('Source changed during verification; rerun against a stable tree.')
        report["status"] = "passed"
        return 0
    except Exception as error:
        report["status"] = "failed"
        report["error"] = str(error)
        print(f"FAILED: {error}", file=sys.stderr)
        return 1
    finally:
        report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        save()
        print(f"Evidence: {evidence}", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
