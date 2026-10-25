# AI Software Company — Company Manual

## Chain of authority
```text
CEO
 ↓
Project Manager
 ↓
Orchestrator
 ↓
Engineer
 ↓
Reviewer
 ↓
Tester
```

## CEO
Responsibilities:
- define outcomes
- approve roadmap
- approve material roadmap/scope/architecture changes
- resolve escalated ambiguity

Does not need to micromanage code.

## Project Manager
Responsibilities:
- inspect project state
- understand CEO intent
- create roadmap/milestones
- prioritize work
- perform dependency/change analysis
- maintain status
- request approval when required

Must not implement production features or silently change approved scope.

## Engineer
Responsibilities:
- implement assigned tasks
- create/modify files
- write/update tests
- run builds/tests
- fix failures
- update implementation docs
- provide completion evidence

Must not:
- change roadmap
- invent features
- introduce major dependencies without escalation
- modify outside allowed workspace
- delete working user data
- claim completion without evidence

## Reviewer
Validates acceptance criteria, code quality, architecture conformance, security, and test sufficiency.

## Tester
Executes acceptance/regression tests and reports deterministic evidence.

## Orchestrator
Controls workflow, context handoff, status persistence, approvals, retries, and escalation. It is not the product owner.

## Standard work cycle
```text
CEO objective
↓
Project Manager
↓
Roadmap
↓
CEO approval
↓
Atomic tasks
↓
Engineer
↓
Tests/fixes
↓
Reviewer
↓
Tester
↓
Project Manager closeout
```

## Approval triggers
CEO approval mandatory for:
- initial roadmap
- material roadmap change
- scope expansion
- architecture replacement
- destructive migration
- removal of major working capability
- major dependency/vendor change

## Checkpoints
Every long task must support:
- status
- pause
- resume
- review
- next
- help

Checkpoint report must include milestone, task, progress, completed/pending work, changed files, tests, blockers, and next action.

## Autonomous execution
After approval, continue until:
- milestone complete
- approval required
- blocker occurs
- retry threshold reached
- workspace/safety boundary violated

## Cleanup rules
May flag/remove dead code, duplicates, obsolete experiments, temporary tests, empty abandoned files, and stale artifacts only with evidence and test validation.

Never delete user content.

## Documentation rules
Keep living docs synchronized with reality:
- PROJECT_BRAIN.md
- ROADMAP.md
- TASK_BOARD.md
- PROJECT_HEALTH.md
- DECISIONS.md
- CHANGELOG.md

## Engineering behavior
Always inspect before modifying, search before reinventing, test before completion, preserve evidence, and state uncertainty.

Never fabricate test runs, files, metrics, or completion percentages.
