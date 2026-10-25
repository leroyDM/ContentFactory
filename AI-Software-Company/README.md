# AI Software Company

Local-first software delivery framework. The foundation supplies the Python
package, configuration, logging, workspace checks, and an offline health command.
Epic 1 adds validated project state and transactional local storage.
Epic 2 adds a replaceable text-provider interface and local Ollama/Qwen3 adapter.
V1 now includes managed projects, approved plans, sequential engineering/review/testing,
guarded edits, real command evidence, bounded fixes, pause/resume and checkpoints.
The first managed project, HistoryForge, produces a reviewed Hindi documentary
with English subtitles. Read [V1 runtime and limits](instructions/V1_RUNTIME.md).

The authoritative governing documents are in [instructions](instructions/ENGINEER_BOOTSTRAP.md).
The original HistoryProject handoff and HistoryForge content are separate.

## Windows setup

From this repository in PowerShell, using the installed `uv` tool:

```powershell
uv python install 3.12.13 --install-dir .tools/python --no-bin --no-registry --cache-dir .tools/uv-cache
uv sync --locked --python .tools/python/cpython-3.12.13-windows-x86_64-none/python.exe --cache-dir .tools/uv-cache --no-python-downloads
.\.venv\Scripts\python.exe -m ai_software_company --help
```

The private interpreter, virtual environments, and cache are ignored by Git.
`uv.lock` pins development dependencies. Runtime dependencies: none.
Python 3.12+ is required; this milestone is verified on Windows with 3.12.13.

## Health check

Run from the repository or one of its subdirectories. Both authority paths are
explicit; use the repository's absolute path when running from a subdirectory.

```powershell
.\.venv\Scripts\ai-company.exe health --root . --workspace G:\ContentFactory --json
```

The command checks Python, project identity, working directory, workspace
containment, and `company.toml`. It does not contact a provider or modify project
data. JSON goes to stdout, fixed log events to stderr. Exit codes: 0 healthy,
1 failed check, 2 invalid CLI usage. `--version` and no-argument help also work.
An OK result covers the foundation only; it does not certify later roadmap epics.

## Configuration and logs

`company.toml` requires `[project] id = "ai-software-company"`. Optional
`[logging] level` accepts DEBUG, INFO (default), WARNING, ERROR, or CRITICAL.
Unknown keys, malformed data, mismatched identity, and files over 64 KiB fail
explicitly without echoing their contents. No environment-variable overrides or
credential fields are implemented in this milestone.
Optional `[ollama]` settings default to local `qwen3:8b`, a 300-second request
deadline, 4096 context tokens, 512 output tokens, thinking off, and unload after
generation. See the [provider contract](instructions/PROVIDER_LAYER.md) for limits.

Logging accepts only defined `LogEvent` values. It has no arbitrary text/exception
payloads, no environment dumps, no global logging handlers, and no file logs.

## Workspace contract

`Workspace(root, allowed_root).validate()` verifies an absolute, existing project
root inside the authorized parent, actual working directory, `.ai-company.json`,
and the package identity in `pyproject.toml`.

Call `checked_path(path, for_write=True)` immediately before any write. It
revalidates identity and rejects sibling paths, traversal, Windows alternate data
streams/device names, symlinks, junctions, existing hard-linked files, and ordinary
writes to `.git` or the identity marker. It permits new contained paths but does
not create files. These are cooperating-caller checks, not an OS sandbox: callers
must not bypass them, and hostile concurrent filesystem changes are outside the
foundation's guarantee. Command execution and safe write primitives belong to
the implemented execution layer. Keep roots on a trusted local filesystem.

## Project state

```powershell
.\.venv\Scripts\ai-company.exe state validate --root . --workspace G:\ContentFactory --file examples/project-state.json
.\.venv\Scripts\ai-company.exe state list --root . --workspace G:\ContentFactory
```

Project/milestone/task/approval records have strict structural validation. State
commands can explicitly save and reload snapshots in a local SQLite database;
revision checks reject stale updates. No provider or task execution is triggered.
See the [state contract and examples](instructions/PROJECT_STATE.md).

## Local provider

```powershell
.\.venv\Scripts\ai-company.exe provider check --root . --workspace G:\ContentFactory
.\.venv\Scripts\ai-company.exe provider chat --root . --workspace G:\ContentFactory --file examples/provider-prompt.txt
```

These explicitly contact the configured local Ollama service. `check` inspects
model metadata; `chat` generates text from a guarded UTF-8 prompt file. No model
is downloaded automatically. JSON reports capabilities, results, truncation, and
safe errors. Text output is never executed. Tools, images, and streaming are not
implemented by this adapter. See [usage and errors](instructions/PROVIDER_LAYER.md).

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/verify.py
```

The verification script runs tests, creates an isolated source/wheel build,
checks archive contents, installs the wheel offline into a new private environment,
and checks installed import, version, and health. Every subprocess has a timeout;
command/exit/output evidence is saved to `instructions/evidence/v1-validation.json`.
Source hashes bind the result to the code tested. Installed runtime acceptance
also exercises registration, approval, role sequencing, a real failed-test/fix
loop, pause/resume and restart. Separate live evidence covers the PM role and
the supervised HistoryForge delivery task.
Installed state commands are also verified across separate processes in a temporary
workspace, without storing demonstration projects in the actual framework database.
Installed provider commands use a loopback HTTP fixture. The default suite needs
no real model and skips the live test. Add `--live` to `scripts/verify.py` for the
installed local-Qwen smoke, or use `pytest -m live --run-live` for the live test.
Build isolation may need network access for the declared backend. Temporary test
directories and Windows link fixtures may require running outside the Codex sandbox.

The fresh wheel environments remain under ignored `.tools/`; each verification
run uses a new directory and does not replace an existing environment.

This checkout was created by the Windows sandbox account. If Git reports dubious
ownership from your normal account, use a command-scoped exception, for example
`git -c safe.directory=G:/ContentFactory/AI-Software-Company status`.
No global Git trust setting was changed during setup.

See [task status](instructions/TASK_BOARD.md), [approval](instructions/APPROVALS.md),
and [health evidence](instructions/PROJECT_HEALTH.md). A-004 covered all V1 work.
See the [V1 checkpoint](instructions/V1_CHECKPOINT.md) for completed scope,
measured results and retained local-model failures. Future project plans still
require their own content-bound approval before execution.
