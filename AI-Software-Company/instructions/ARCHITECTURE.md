# Architecture

## Logical view
```text
CEO Interface
     │
Project Manager
     │
Approval Gate
     │
Orchestrator
 ┌───┼───────────────┐
 │   │               │
State/Memory     Provider Layer
 │                   │
Task Manager      LLM Provider
 │
Execution Layer
 │
Engineer → Reviewer → Tester
```

## Suggested modules
- core: lifecycle/orchestration/approvals
- agents: PM/Engineer/Reviewer/Tester
- providers: Ollama first
- executors: local process first; Continue/Codex adapters later
- memory: structured state + knowledge
- projects: project registration and roots

## State machine
```text
NEW
→ PLANNING
→ AWAITING_APPROVAL
→ APPROVED
→ EXECUTING
→ REVIEW
→ TESTING
→ MILESTONE_COMPLETE
→ PLANNING_NEXT
```

Failure paths:
```text
EXECUTING → RETRY
REVIEW → FIX_REQUIRED
TESTING → FIX_REQUIRED
* → BLOCKED
* → AWAITING_CEO
```

Critical state belongs to deterministic code, not model prose.

## Implemented foundation — Epic 0

```text
src/ai_software_company/
  __init__.py / __main__.py  package identity and module entry point
  cli.py                    argument parsing, stdout/stderr, exit status
  health.py                 read-only foundation checks
  config.py                 immutable typed settings, strict TOML loader
  logging.py                per-instance allowlisted events
  workspace.py              identity, cwd, and filesystem containment guard
  errors.py                 safe domain errors
```

The CLI calls health, which validates workspace identity before reading config.
Logging never receives config values or exception payloads. Identity requires
both `.ai-company.json` and package metadata; caller-supplied parent/root paths
must be explicit and the working directory must be inside the expected root.
The validator returns checked paths; it does not execute commands or write files.

The foundation itself has no third-party runtime dependencies. V1 now adds
`execution/` for guarded files/processes and `runtime/` for plans, role contracts,
approvals, locks, scheduling and checkpoints; see V1_RUNTIME.md for the implemented
workflow and limits. Third-party runtime dependencies remain empty.
The current thin modules may be grouped under the suggested domains when those
domains are implemented; no empty framework layers have been generated prematurely.

## Project state — Epic 1

`state/models.py` defines immutable records and strict versioned JSON interchange.
`state/repository.py` stores one complete project snapshot per SQLite row, along
with its revision. Each operation checks the workspace; writes use a transaction
and compare the supplied revision with committed state. Reads do not create storage.
Database and sidecar paths are guarded. The store never executes managed-project
code or grants access based on a stored repository path.

`state/cli.py` exposes validate/save/show/list through the existing entry point.
Commands use configured fixed-event logging and return JSON. Scope/acceptance/done
fields, references, dependency cycles, approval metadata, schema versions, and
stored revisions are deterministic validations. Approval authenticity, lifecycle
eligibility, agents, and scheduling are implemented separately in `runtime/`.
No runtime dependency
was added; SQLite is supplied by Python.

See [PROJECT_STATE.md](PROJECT_STATE.md) for record fields, limits, errors, and CLI usage.

## Provider layer — Epic 2

`providers/base.py` holds the provider-neutral protocol and immutable text records.
`providers/settings.py` validates Ollama settings; the existing TOML loader owns
configuration loading. `providers/errors.py` defines safe failure codes and
advisory retryability. `providers/ollama.py` owns local HTTP, request deadlines,
capability inspection, and response validation. `providers/cli.py` validates the
framework workspace before explicit model checks/chat and emits fixed log events.

Configuration and imports never connect to Ollama. The adapter is independent of
project state and workspace management; direct API calls accept explicit text
data and create no files. CLI prompt files use the foundation guard. The adapter
returns data and cannot execute it. Task scheduling, retries, tool execution,
and role prompts remain later epics. See [PROVIDER_LAYER.md](PROVIDER_LAYER.md).
