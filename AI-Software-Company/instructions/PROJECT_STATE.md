# Project state contract — Epic 1

The state layer stores project snapshots and validates their structure. It does
not execute tasks, authenticate approvers, grant filesystem access to a managed
project, or schedule lifecycle transitions. Those capabilities belong to later epics.

## Records

All Python models in `ai_software_company.state.models` are frozen dataclasses.
Collections are tuples in Python and arrays in JSON. JSON import requires every
documented field, including fields with Python constructor defaults. Unknown keys,
duplicate JSON keys, invalid enums/types, and unsupported schema versions fail.

| Record | Fields |
|---|---|
| Project | id, name, repository_path, objective, status |
| Milestone | id, title, objective, acceptance_criteria, status |
| Task | id, milestone_id, objective, scope, acceptance_criteria, definition_of_done, dependencies, status |
| Approval | id, target_type, target_id, requested_at, decision, decided_by, decided_at |
| ProjectState | schema_version, revision, project, milestones, tasks, approvals |

IDs are 1–64 letters, digits, dots, underscores, or hyphens and start with a letter
or digit. Text is nonempty valid Unicode, at most 4000 characters, with no NUL.
Lists contain at most 1000 entries. A serialized project snapshot is at most 1 MiB.
Managed repository paths must be absolute without parent traversal; their existence
is not required and saving them never reads or modifies that directory.

Every task has one objective field, nonempty scope, acceptance criteria, and
definition of done. References must resolve within the same project snapshot;
dependencies cannot be duplicated, self-referential, or cyclic. This validates the
task's structure, not whether natural-language scope is well sized or sufficient.

Approval targets are PROJECT, MILESTONE, or TASK and must exist in the snapshot.
PENDING decisions have null decided_by/decided_at. APPROVED and REJECTED require
a named decision maker and timezone-aware ISO 8601 decision time at or after the
request time. These are stored records, not proof of the caller's identity.

Project statuses match the architecture's named states. Milestone statuses are
PLANNED, AWAITING_APPROVAL, APPROVED, IN_PROGRESS, COMPLETE, BLOCKED. Task statuses
are TODO, IN_PROGRESS, REVIEW, TESTING, DONE, FIX_REQUIRED, BLOCKED. Status values
persist exactly; transition eligibility and approval gates are not implemented here.

## Persistence and revisions

`StateRepository(workspace)` stores snapshots in `.company/state.sqlite3` inside
the framework root. The directory is ignored by Git and excluded from packages.
Opening the repository object or performing missing reads does not create it.

Create with revision 0; a successful save returns revision 1. To update, load the
current snapshot, change it, and save its current revision. A successful update
returns the next revision. A stale revision is rejected without overwriting the
newer record. Each save is one SQLite transaction and validates existing data
before replacing it. Reads use a consistent read transaction and read-only opening.

Each operation revalidates the framework identity and guards database/sidecar
paths against escapes, links, and protected metadata. SQLite busy waits are bounded
to two seconds. Corrupt records, unknown schema versions, unexpected schema objects,
and inconsistent revisions raise explicit domain errors; no reset or migration
is performed. A failed first database initialization can leave an empty/corrupt file,
which is preserved and rejected rather than silently reset. Existing saved records
are protected by rollback. Hostile concurrent filesystem replacement is outside
the foundation workspace guard's guarantee.

## Commands

Run from the standalone framework root in PowerShell:

```powershell
.\.venv\Scripts\ai-company.exe state validate --root . --workspace G:\ContentFactory --file examples/project-state.json
.\.venv\Scripts\ai-company.exe state list --root . --workspace G:\ContentFactory
```

These do not create storage. The example is demonstration data, not a HistoryForge
registration or execution approval. To intentionally store it:

```powershell
.\.venv\Scripts\ai-company.exe state save --root . --workspace G:\ContentFactory --file examples/project-state.json
.\.venv\Scripts\ai-company.exe state show --root . --workspace G:\ContentFactory --id example
```

To update without reusing a stale revision:

```powershell
.\.venv\Scripts\ai-company.exe state show --root . --workspace G:\ContentFactory --id example | Set-Content -Encoding UTF8 snapshot.json
$snapshot = Get-Content -LiteralPath snapshot.json -Raw -Encoding UTF8 | ConvertFrom-Json
$snapshot.tasks[0].status = 'IN_PROGRESS'
$snapshot | ConvertTo-Json -Depth 20 | Set-Content -Encoding UTF8 snapshot.json
.\.venv\Scripts\ai-company.exe state save --root . --workspace G:\ContentFactory --file snapshot.json
```

Input files must be inside the framework workspace; relative paths are relative
to the framework root. UTF-8 BOM is accepted for PowerShell exports. JSON goes to
stdout, fixed events to stderr; Unicode is escaped in CLI output for compatibility
with legacy Windows terminal encodings. Exit codes: 0 success, 1 domain failure,
2 usage error. Errors never echo untrusted field values into logs.
