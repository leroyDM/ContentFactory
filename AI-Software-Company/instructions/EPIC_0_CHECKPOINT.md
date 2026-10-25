# Epic 0 — Foundation checkpoint

Date: 2026-09-19. Milestone complete under [CEO approval A-001](APPROVALS.md).
Stop boundary: no Epic 1 execution. No provider calls or HistoryForge repairs.

## Delivered

- Separate repository at `G:\ContentFactory\AI-Software-Company`, branch `main`.
- Python 3.12.13 installed privately, development .venv, package metadata, uv.lock,
  and a package with no third-party runtime dependencies.
- Strict immutable TOML configuration and fixed-event logging to stderr.
- Explicit root/parent authority, working-directory and project identity checks,
  plus guarded paths rejecting traversal, sibling escapes, Windows aliases,
  junctions/symlinks, hard-linked write targets, and protected metadata writes.
- Offline health CLI with text/JSON results and stable success/failure exit codes.
- Tests, reproducible verification tooling, source/wheel builds, and a fresh
  installed-package verification independent of the source checkout.
- Canonical governing documents in `instructions/`. The original HistoryProject
  handoff is retained and directs future sessions here.

## Validation

Full evidence: [epic0-validation.json](evidence/epic0-validation.json).
The successful recorded verification started at 15:20:48 UTC and finished at
15:21:06 UTC on 2026-09-19.

| Check | Result |
|---|---|
| pytest full suite | 63 passed, exit 0 |
| Isolated source archive / wheel from archive | Exit 0 |
| Required archive contents | Identity/config, package metadata, lockfile, conftest present |
| Fresh private environment | Created, exit 0 |
| Offline wheel install, no dependencies | Exit 0 |
| Isolated import from installed site-packages | Exit 0; no source-checkout import |
| Installed version | 0.1.0, exit 0 |
| Installed health | Python/workspace/config all pass, exit 0 |
| Invalid authority | Rejected, expected exit 1 |

The development install also passed direct import and console-entry smoke checks.
Unit, integration, and acceptance checks are local/free and include temporary
filesystem tests and actual Windows junction/hard-link cases. The source archive
manifest was corrected after build inspection to include configuration and test
fixtures. The verification script records command, cwd, expected/actual exit,
stdout/stderr, artifact hashes, and timeouts.

Earlier failures were resolved: sandbox network/cache restrictions via authorized
escalation; an oversized generated test identifier via short explicit IDs. No
assertions were weakened. Documentation and end-of-file whitespace cleanup follow
the tested implementation without changing its behavior;
the [closeout packaging refresh](evidence/closeout-package.json) is recorded
separately from the suite result so the final archive includes the closeout docs.

## Review and limits

[Engineering self-review](REVIEW_CHECKLIST.md): PASS for this milestone. No claim
of independent agent review is made. Workspace checks are not an OS sandbox and
do not cover hostile concurrent filesystem replacement. The health result does
not certify providers, orchestration, project state, or HistoryForge output quality.
Only Windows/Python 3.12.13 was exercised. Later epics remain planned.

## Changed files and preservation

The new repository contains package/build metadata, eight package modules, four
test files, `scripts/verify.py`, instructions, and verification evidence. The local
interpreter, environments, caches, and build artifacts are ignored by Git.

Outside the new repository, only historical handoff notices were added to these
files in `HistoryProject/instructions`: ENGINEER_BOOTSTRAP.md, README.md,
PROJECT_BRAIN.md, ROADMAP.md, TASK_BOARD.md, PROJECT_HEALTH.md, DECISIONS.md,
and CHANGELOG.md. Their previous content and zip.zip were retained. HistoryForge
source/content and the user's notebook were not modified.

## Checkpoint and resume

The local Git foundation commit records this implementation, documentation, and
evidence. Use `git log -1 --oneline` and `git status --short` to inspect the latest
checkpoint rather than relying on a self-referential commit hash in this file.
No remote repository or push is configured by this milestone.

Completed tasks: B0-AUDIT, F0-01, F0-02, F0-03, F0-04. Blockers: none within Epic 0.
Pending: later roadmap epics, beginning with Epic 1 when the user instructs execution.

For status/review, read TASK_BOARD.md, PROJECT_HEALTH.md, and the evidence above.
To resume, start with ENGINEER_BOOTSTRAP.md and its governing documents, verify
current root/Git state and the execution authorization, then take one atomic task.
This checkpoint is paused at the completed milestone; no background work remains.
