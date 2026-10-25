# Repository Audit and Checkpoint — 2026-09-19

> Historical pre-approval audit. The CEO subsequently approved A-001 and Epic 0
> was implemented in the standalone repository. Current state is in
> [EPIC_0_CHECKPOINT.md](EPIC_0_CHECKPOINT.md) and [PROJECT_HEALTH.md](PROJECT_HEALTH.md).
> Findings below describe the original audited snapshot, not the current foundation.

## Outcome

The authorized bootstrap audit is complete. Implementation is awaiting initial
roadmap approval and establishment of the standalone framework repository.
Epic 0 is not complete. No production source was changed or deleted.

## Identity and scope

- Authorized workspace: `G:\ContentFactory`.
- Governing handoff: `G:\ContentFactory\HistoryProject\instructions`.
- Read `ENGINEER_BOOTSTRAP.md` first, all 11 mandatory documents, and all five
  remaining documents listed in the handoff README. All 17 handoff files were read.
- `G:\ContentFactory\AI-Software-Company` does not exist.
- No `.git` file or directory was found under `G:\ContentFactory`.
- `git -C G:\ContentFactory\HistoryProject rev-parse --show-toplevel` exited 128:
  `fatal: not a git repository (or any of the parent directories): .git`.
- No existing `graphify-out/graph.json` was found. Graphify's installed skill was
  consulted; no graph rebuild was undertaken while repository identity was unresolved.
- The handoff describes AI Software Company, not the implementation currently
  present in HistoryProject. HistoryForge is a separate source tree.
- The task board had no task in progress, acceptance criteria, or recorded initial
  roadmap approval. This session authorizes the audit and living-document updates;
  it does not supply the missing initial roadmap approval.

## Actual structure

```text
G:\ContentFactory\
  HistoryProject\
    instructions\       17 original governing/handoff documents
    ENGINEER_BOOTSTRAP.md
    zip.zip              original handoff archive
    src\series_builder.py  empty placeholder
    Output\ Research\ Series\ Templates\  empty at audit time
  HistoryForge\
    src\                series, research, LLM, and script modules
    config\settings.py  empty
    Prompts\Research\   eight prompt files; six empty
    Series\maratha_empire\  metadata and existing episode research
  Workspace\            separate market-news code and documents
  AI\                   third-party media tooling and assets
  ...                   other content/output/project folders
```

The broader workspace was inventoried for repository identity, project metadata,
test files, and existing graphs. Market-news and third-party tooling were not
treated as AI Software Company implementation or subjected to a feature audit.

## Verified local behavior

Seven new dependency-free audit checks passed against existing code:

1. Sixteen Python files in HistoryForge `src`/`config` and HistoryProject `src`
   compile in memory. Empty modules also compile; this is only a syntax check.
2. Series creation writes metadata that ResearchManager can load.
3. Loading a nonexistent series raises FileNotFoundError.
4. Episode prompt generation includes series/episode context.
5. The seven-task research plan has distinct output names and references files
   that exist. This does not check prompt quality or completeness.
6. Research consolidation orders inputs and is repeatable without ingesting its
   own previous output.
7. ScriptWriter returns a template containing the supplied title and timeline.

Filesystem behavior was exercised in temporary directories. The real HistoryForge
entry point was not executed because it writes to its hard-coded content directory.
No provider requests were made. Existing research files are evidence of stored
output, not proof of factual correctness or reproducible generation.

## Gaps and defects

### Foundation / immediate scope

- No standalone framework source, package metadata, configuration implementation,
  logging implementation, workspace validator, or health command exists.
- No existing Python test files or build/test configuration were found in either
  HistoryProject or HistoryForge. There is no existing full suite to run.
- Python is absent from this shell's PATH. The registered Microsoft Store Python
  executable runs as Python 3.11.9 with sandbox escalation; it does not meet 3.12+.
- That interpreter cannot import pytest or ollama. Their absence here does not
  prove they are absent from every possible environment on the machine.
- Ollama service/model availability and Qwen3:8B were not independently verified.
- Initial roadmap approval and a framework Git checkpoint are absent.

### HistoryForge / deferred to its approved integration milestone

- `src/llm_client.py` hard-codes `qwen2.5:7b`, whereas the framework direction is
  Qwen3:8B. HistoryForge's provider path was not executed.
- `culture.md`, `economy.md`, `geography.md`, `military.md`, `primary_sources.md`,
  and `timeline.md` are zero bytes. Only the base and political prompts have content.
- ResearchGenerator resolves prompt templates against the process working
  directory and silently omits missing templates (source inspection).
- SeriesCreator and ResearchPromptBuilder accept path-derived names without
  enforcing workspace containment; SeriesCreator opens metadata with `w`, so
  repeated creation can overwrite existing metadata (source inspection).
- ResearchConsolidator includes every `.md` input except its own output, including
  request prompts. A content selection rule is needed before production use.
- ScriptWriter produces a fixed template. The existing main function only creates
  a series; it does not execute the full research-to-video pipeline.
- No end-to-end, provider, security, historical-quality, or production acceptance
  result is claimed. These findings were recorded, not repaired across project scope.

## Cleanup evidence

| Item | Evidence | Disposition |
|---|---|---|
| Two ENGINEER_BOOTSTRAP.md files | SHA-256 for both: `CFA1C5A42EF4D0CEEC0EDF8C03D63505A43988E7FF12233D6AE02BC9224D346C` | Retained; root copy may be an intentional entry point, though its relative document paths do not resolve there |
| zip.zip | All 17 entries matched the instruction files byte for byte before living-document updates | Retained as original handoff; now intentionally differs from updated docs |
| HistoryProject/src/series_builder.py | Zero bytes | Flagged as placeholder; retained |
| Six empty research prompts and settings.py | Zero bytes; prompts referenced by planner | Retained; incompleteness is not evidence they are obsolete |
| Empty `__init__.py` files | Python package markers | Retained as functional structure |
| Existing caches and user research | Prior artifacts/content | Retained; no deletion justified or performed |

## Command evidence

Commands below use PowerShell. Execution tool exit codes were observed separately
from native command exit codes; the mixed initial inventory command ended with
exit 1 after the unavailable `py` launcher, while Git's standalone identity probe
returns 128.

```powershell
git -C 'G:\ContentFactory\HistoryProject' rev-parse --show-toplevel
# Native exit 128: not a git repository.

$auditPython = 'C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.11_3.11.2544.0_x64__qbz5n2kfra8p0\python3.11.exe'
& $auditPython -B -c "import importlib.util, sys; print(sys.version); print('pytest_available=' + str(importlib.util.find_spec('pytest') is not None)); print('ollama_available=' + str(importlib.util.find_spec('ollama') is not None))"
# Exit 0 after sandbox escalation: Python 3.11.9; both packages unavailable.

& $auditPython -B 'G:\ContentFactory\HistoryProject\instructions\audit\baseline_audit.py'
# Exit 0 after sandbox escalation: 7 tests, OK; 16 source files compiled in memory.
```

The initial sandbox Python attempt failed with Access is denied. The approved
escalated retry succeeded. `uv python list --only-installed` could not initialize
its default cache (OS error 183); interpreter discovery proceeded through the
Windows Python registry. No toolchain installation was attempted.

Retained evidence: [audit script](audit/baseline_audit.py) and
[baseline output](audit/baseline_output.txt). The output records the pre-update
archive comparison. Rerunning after document updates will legitimately change
that comparison count.

After saving the checkpoint, a PowerShell documentation check verified all 12
local Markdown links (zero broken) and all nine checkpoint files within the
instruction folder; exit 0. Git's native exit code was explicitly captured and
propagated in a follow-up identity probe: 128.

## Roadmap gaps and proposed next task

Epic 0 has no implemented framework foundation. Epics 1–8 remain future work;
HistoryForge's partial modules do not satisfy framework milestones. Epic 9 requires
its own managed-project audit and roadmap approval later. The existing epic order
and product scope have not been changed.

The reviewable next milestone and acceptance criteria are in
[TASK_BOARD.md](TASK_BOARD.md): approve the existing V1 roadmap and execute Epic 0
in `G:\ContentFactory\AI-Software-Company`. Stop at verified Epic 0 completion.

## Checkpoint

- Milestone: Epic 0 — Foundation, pending initial roadmap approval.
- Current task: B0-AUDIT, complete; evidence and status documents ready for review.
- Completed: governing-document read, workspace/source audit, cleanup report,
  dependency-free baseline tests, living-document synchronization.
- Pending: approval, standalone root, Python 3.12+, foundation implementation,
  pytest/build/import/acceptance checks, Git checkpoint.
- Changed files: this report; PROJECT_BRAIN.md; ROADMAP.md; TASK_BOARD.md;
  PROJECT_HEALTH.md; DECISIONS.md; CHANGELOG.md; audit/baseline_audit.py;
  audit/baseline_output.txt. All are within the authorized instruction folder.
- Blockers: initial approval absent; framework root and compliant toolchain absent.
- Next action: CEO approval of the existing roadmap and Epic 0 proposal.
- Resume: read ENGINEER_BOOTSTRAP.md, governing docs, this report, and TASK_BOARD.md;
  verify current filesystem state and approval before implementation.
- Checkpoint type: saved files, not a Git commit (no repository exists).
