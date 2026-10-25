# Epic 1 — Project State checkpoint

Date: 2026-09-19. Complete under [CEO approval A-002](APPROVALS.md).
Stop before Epic 2. Provider execution and HistoryForge changes are excluded.

## Startup audit

Actual root: `G:\ContentFactory\AI-Software-Company`, branch main, clean baseline
commit `dcb2b7b`. Read bootstrap/governing documents and audited current source,
tests, package metadata, CLI, workspace guard, and verification script. No graph
artifact was present. No nested AGENTS.md altered the task scope.

Existing foundation behavior was independently rechecked: 63 tests passed in
2.75 seconds, exit 0. The repository had no state models or persistence layer.
No obsolete/duplicate artifact required removal. Epic 1 was the next approved
roadmap task; providers, execution, roles, and orchestration remain later gaps.

## Delivered tasks

- F1-01: typed immutable Project, Milestone, Task, Approval, and ProjectState;
  explicit enums, strict versioned JSON, required task scope/acceptance/done,
  unique identifiers, valid references, and acyclic task dependencies.
- F1-02: contained SQLite repository, transactional snapshots, persisted status,
  optimistic revisions, bounded busy handling, read-only retrieval, and explicit
  conflict/corruption/schema errors. Failed updates preserve committed state.
- F1-03: state validate/save/show/list CLI, fixed events, UTF-8/BOM input and
  terminal-safe JSON output; tests, installed acceptance, docs, and checkpoint.

The data directory is ignored by Git. No runtime dependency was added. Managed
repository paths are metadata only; no HistoryForge registration or access occurs.

## Executed evidence

Command: `.\.venv\Scripts\python.exe scripts/verify.py`, exit 0.
Full command/exit/stdout/stderr record: [epic1-validation.json](evidence/epic1-validation.json).

| Check | Result |
|---|---|
| Full pytest suite | 147 passed in 13.60s, exit 0 |
| Isolated source and wheel build | Exit 0 |
| Archive completeness | State package, example, identity/config, test fixture and lockfile present |
| Clean offline wheel install | Exit 0, fresh private environment |
| Installed import/version/health | Exit 0 |
| Invalid authority | Rejected, expected exit 1 |
| Installed state validate | Exit 0, no storage creation |
| Installed state save/show | Exit 0, exact round-trip in a fresh process, revision 1 |
| Installed stale save | Rejected, expected exit 1 |
| Installed state update/reload | Exit 0, task status retained, revision 2 |

Tests cover incomplete tasks, broken/cyclic dependencies, approval metadata,
schema/type bounds, missing reads, multi-project isolation, failed commit rollback,
stale and concurrent writers, database/schema corruption, protected/escaped paths,
database/sidecar hard links, and restricted-encoding Unicode CLI round-trips.

Review tightened two edge cases before final verification: a nonzero initial
revision now fails before creating storage, and unexpected schema triggers/views
are rejected. The real `.company` directory was confirmed absent after verification;
all storage acceptance operations used temporary workspaces.

The [closeout package refresh](evidence/epic1-closeout-package.json) retains final
archive hashes after documentation updates. No assertions were weakened.

## Review, limits, and preservation

[Engineering self-review](REVIEW_CHECKLIST.md): PASS for this milestone, without
claiming independent agent review. Atomic-task checks validate structure, not
natural-language task sizing. Approval records are not authentication. The store
persists status values but does not enforce lifecycle transitions or run tasks.
Unknown/corrupt storage is never reset automatically; an interrupted first database
creation can require explicit recovery. Workspace checks retain the documented
cooperating-caller/TOCTOU limits. Tested on Windows with Python 3.12.13.

Changes are confined to the standalone repository: the state package, CLI/error/log
integration, state tests/shared fixtures, example, verification/packaging rules,
approval and living documents. No user content was removed, no new dependency
installed, and no notebook or sibling project modified.

## Checkpoint and resume

The local Epic 1 commit records code, documentation, and evidence. Inspect current
`git log -1 --oneline` and `git status --short` rather than relying on a
self-referential commit hash in this report. No push or remote setup was performed.

Progress: F1-01, F1-02, F1-03 complete. Blockers: none within Epic 1.
Next: Epic 2 — Provider Layer, after the user instructs execution. Read bootstrap,
approval/task documents and current Git state before resuming. No background work
continues past this milestone boundary.
