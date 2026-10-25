# V1 delivery runtime

Approval A-004 covers completion through HistoryForge integration. The user does
not need to approve each milestone again in this implementation session. The
framework still requires explicit, content-bound plan approval for future runs.

## Implemented workflow

`project register` binds an ID and explicit repository to a separate identity
marker under an authorized parent. `inspect` collects bounded file metadata while
excluding private/runtime directories. `plan --commands-file` uses the PM role to
propose atomic milestones/tasks using an operator-supplied command registry;
`plan --file` imports a prepared plan with the same validation. Both create an
impact report and invalidate prior approval. `approve --actor` binds approval to
the plan's SHA-256 content digest; model output cannot approve itself.

`run` schedules dependency-ready tasks sequentially:
engineer → guarded file application → reviewer → test planner → actual approved
commands → tester assessment. Review/test failures allow at most three engineer
attempts. Transient provider errors are bounded. Scope, corruption, and uncertain
execution failures block with evidence. No task passes merely because a model
claims tests succeeded. All approved task test commands must actually succeed.

`next` performs one role step. `pause` sets a persisted control request, observed
between model calls and during commands. `resume` continues; `resume --retry-blocked`
explicitly allows a fresh bounded cycle after inspection. `status` and `review`
show durable progress/evidence; `project --help` describes commands.
Use `--feedback` with an explicit blocked retry to supply inspected corrective
guidance. Retry evidence uses a new namespace and preserves earlier failed files.
After COMPLETE, a new `plan` archives the previous run/approval/state, retains
its command evidence, and requires approval for the new content. Active plans
cannot be replaced. Approval is a local operator record, not authentication.

## Execution and recovery

Managed file changes are limited to exact approved text paths and checked hashes.
Before/after journals allow safe recovery or rollback. External edits are never
silently overwritten. Commands use absolute executables and argument arrays,
never implicit shell parsing or batch files. Outputs, deadlines, and retries are
bounded. A minimal environment excludes inherited API credentials. Windows jobs
clean descendant processes; POSIX uses process groups. This is trusted local
execution, not an OS security sandbox. Approved programs can themselves access
the operating system; only run trusted repositories and reviewed commands.

The Windows process attaches to its job immediately after creation; adversarial
launch-time races and processes created outside normal process-tree APIs are not
an isolation guarantee. No permissions or global system security settings change.
Implementation references: [Windows jobs](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects)
and [Python subprocess](https://docs.python.org/3.12/library/subprocess.html).

Runtime artifacts live under ignored `.company/projects/<id>/`: plan, approval,
impact, inspection, control, authoritative run checkpoint, Markdown checkpoint,
and per-attempt proposals/journals/reviews/command evidence. They can contain
project content and command output; treat them as local project data.
The SQLite project snapshot is a recoverable projection of runtime progress.
OS locks prevent simultaneous runners and release automatically after a crash.
An interrupted uncertain test is blocked rather than silently replayed.

Role prompts and structured JSON schemas are separate from orchestration. The
role adapter requests JSON schemas for engineer/reviewer/tester contracts and
uses 4096 context tokens, up to 1536 output tokens for engineering/planning and
768 for short reviews, with five-minute keep-alive. It uses temperature 0.7 for
roles following [Qwen's non-thinking guidance](https://huggingface.co/Qwen/Qwen3-8B).
The provider smoke command retains its configured settings. Large tasks fail context bounds
and must be split; this is intentionally an atomic-task V1.

## Verified acceptance

Final framework suite: 313 passed, 1 opt-in live skip; isolated build, fresh install
and installed lifecycle checks pass. New tests include real temporary
processes, descendant cleanup, transaction recovery, approvals, role sequencing,
failing-command fixes, retry exhaustion, pause/resume, and restart evidence.
HistoryForge baseline: seven checks pass before repairs. Real-project role and
acceptance records timed-out, malformed and incorrect Qwen responses. The lead
engineer repaired the identifier implementation after bounded model failure;
prewritten tests were not weakened. Final live acceptance completes every role,
with actual tests exiting zero and reviewer/tester PASS. The final verdict schema
couples PASS to an empty defect list, preserving deterministic validation.
See evidence/historyforge-delivery.json and earlier timestamped blocked reports.
HistoryForge has rendered a 69.006-second Hindi film with English subtitles; all
nine media QA checks pass and final encoded frames were visually inspected.
Listening/pronunciation and editorial release review remain operator activities.

## Operator commands

From the framework root, all project commands require `--root .`,
`--workspace G:\ContentFactory` and `--id <registered-id>`.

```powershell
.venv\Scripts\ai-company.exe project register --root . --workspace G:\ContentFactory --id sample --name Sample --repo G:\ContentFactory\Sample --objective "Describe the project objective"
.venv\Scripts\ai-company.exe project inspect --root . --workspace G:\ContentFactory --id sample
.venv\Scripts\ai-company.exe project plan --root . --workspace G:\ContentFactory --id sample --commands-file examples/commands.json
.venv\Scripts\ai-company.exe project approve --root . --workspace G:\ContentFactory --id sample --actor "Project owner"
.venv\Scripts\ai-company.exe project run --root . --workspace G:\ContentFactory --id sample
.venv\Scripts\ai-company.exe project status --root . --workspace G:\ContentFactory --id sample
.venv\Scripts\ai-company.exe project pause --root . --workspace G:\ContentFactory --id sample
.venv\Scripts\ai-company.exe project resume --root . --workspace G:\ContentFactory --id sample
.venv\Scripts\ai-company.exe project review --root . --workspace G:\ContentFactory --id sample
```

Create the Sample repository yourself first. Edit the command registry to use
your absolute Python executable and real project tests before generating a plan.
Inspect `.company/projects/sample/plan.json` and `impact.json` before approving.
The prepared-plan alternative uses `plan --file <file>`; its schema is enforced
by `runtime/plan.py`. The framework never generates or approves executable command
strings from model prose. `resume --retry-blocked --feedback "Inspected correction"`
authorizes a further bounded attempt; it does not make a failing task pass.
