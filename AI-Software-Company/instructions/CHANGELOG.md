# Changelog

## HistoryForge local Qwen dependencies — 2026-09-20, A-012

- Retained existing Qwen3:8b, narration and video tools; installed pinned official ComfyUI, 85 isolated packages and a SHA-256 verified local SD1.5 checkpoint.
- Added one-command local startup, health checks and a fixed-workflow Qwen-to-image smoke test; kept model text as data and used sequential GPU residency.
- Fixed empty ComfyUI `/free` acknowledgement handling and allowed ten minutes for slow first startup.
- Verified GPU execution, package compatibility, 114 tests plus 16 subtests, offline build/support-file packaging, 11 V6 media checks, unchanged MP4/Series and actual Qwen-to-image generation.
- Retained inspected reference image, exact prompts/workflow/history, package lock, timings and failure/fix notes. Full topic-to-video automation remains unfinished.

## HistoryForge automation audit and plan — 2026-09-20, A-011

- Audited the manual source/script/art steps, topic-specific comic renderer and distinction between engineering orchestration and episode production.
- Verified installed Qwen models and 6 GiB GPU; confirmed designated ComfyUI folders contain no application/model files.
- Recorded a concrete topic-to-video implementation plan, recovery requirements and fresh-topic acceptance test.
- Baseline: 102 tests and 16 subtests pass, four optional media skips, after a sandbox temporary-directory permission failure and successful user-context retry.
- Implementation and research/art provider policy remain pending; no automation feature or new service is claimed as delivered.

## HistoryForge accepted V6 cleanup — 2026-09-19, A-010

- Recorded user acceptance of V6 and removed superseded generated media, comparison clips, disposable tests/installations, old build packages, duplicate installer archive and generated caches.
- Retained current production state, source/research, required offline tools/assets/cache and audit history; kept other projects/notebooks untouched.
- Replaced the verifier's V5-media dependency with a compact measured baseline and simplified README/player links to V6 only.
- Verified 106 tests, 16 subtests, four real media routes, offline build/install and 11 fresh V6 media checks; all accepted production hashes remain unchanged.
- Removed final verification fixtures and recorded exact cleanup inventories and ownership-context retries.

## HistoryForge shorter narration pauses — 2026-09-19, A-009

- Added compact pause spacing and resume binding; legacy standard spacing remains compatible.
- Preserved the accepted comic artwork, reviewed wording, voice, speed and pronunciation settings; remeasured beats retime captions/panels.
- Produced a 59.895333-second V6 film with 1.68 seconds less narration silence and a before/after opening audio comparison.
- Verified 106 tests, 16 subtests, four real media paths, 11 production checks, offline build/install, actual resume and prior-output/research preservation.
- Inspected all 12 encoded beat compositions and credits. Subjective pacing acceptance remains for user review.

## HistoryForge richer motion comic — 2026-09-19, A-008

- Added local detailed comic panels, close-ups, independent camera movement, print/ink treatment and narration-timed transitions using existing illustration plates.
- Added style selection and resume binding while retaining all earlier renderers and outputs.
- Verified 98 tests, 16 subtests, four real media paths, 11 production checks and offline build/clean installation.
- Inspected all 12 encoded panel compositions and credits; retained failed byte-identical-TTS expectation and measured fresh PCM variation without changing the narration inputs or timing.
- New reference-image generation offline is not added. The new 61-second sample awaits subjective visual/listening review.

## HistoryForge offline articulated 2D — 2026-09-19, A-007

- Added local articulated scene actions, explicit art/architecture phoneme overrides and real local Qwen storyboard drafts with documented editorial corrections.
- Verified 90 tests, 16 subtests, 11 media checks and offline installation; fixed subtitle overlap identified by visual review.
- Preserved prior artwork and films; provided a 61-second sample and isolated pronunciation sentence.

## HistoryForge modern Hindi narration review — 2026-09-19

- Added reviewed loanword pronunciations and selectable local Hindi male voices.
- Rewrote the sample in modern Hindi-led phrasing while preserving accepted artwork.
- Fixed mutation of nested narration beats affecting compiled research digests.
- Rendered a 61-second sample and a same-script voice comparison; 62 tests, 16 subtests, 11 media checks and clean installation pass.
- User listening acceptance remains pending; earlier films and failed-attempt evidence are retained.

## HistoryForge illustrated Hinglish revision — 2026-09-19

- Added four generated reference illustrations and narration-timed 2D motion graphics.
- Added Hinglish phonemization, configurable faster speech and measured narration segments.
- Rendered a new 55-second film; 50 tests, 16 subtests, 11 media checks and clean installation pass.
- Preserved original research, earlier samples and their verification records. User listening review remains pending.

## Unreleased — V1 delivery runtime and HistoryForge — 2026-09-19

- Added managed-root identities, checked text transactions, process/output limits,
  descendant cleanup and explicit command retries without runtime dependencies.
- Added project registration/inspection, PM planning, content-bound approval,
  strict engineer/reviewer/tester contracts and sequential real-test fix loops.
- Added durable checkpoints, pause/resume/next/review, bounded escalation,
  explicit retry feedback, preserved failed evidence and archived completed plans.
- Added role-specific output limits and JSON schemas after observed Qwen failures;
  retained direct engineering intervention as evidence rather than claiming an
  uninterrupted autonomous success.
- Audited and preserved HistoryForge, repaired legacy data/path hazards, bundled
  research prompts, and implemented reviewed claims through Hindi audio, English
  subtitles, original graphics, MP4 assembly and measured production QA.
- Added real command/process/restart tests and clean installed-runtime acceptance.
  A 69-second documentary sample has been rendered and visually inspected.
- Final verification: 313 framework tests plus clean installed acceptance; live
  PM planning and the supervised HistoryForge delivery cycle pass. HistoryForge
  has 35 tests plus 16 subtests, separate real-media integration, a clean wheel
  installation and nine passing checks on the actual Hindi film.

Earlier milestone entries below retain their original historical boundaries.

## Unreleased — Epic 2 — 2026-09-19

### Added
- Replaceable provider protocol, immutable text records, explicit error codes,
  capability reports, and strict optional local Ollama/Qwen3 configuration.
- Bounded non-streaming HTTP adapter with loopback-only endpoints, interruptible
  deadlines, response validation, usage/truncation reporting, and no implicit retries.
- Workspace-checked provider check/chat CLI, fixed logs, sample prompt, local
  HTTP fixtures, optional live test, and installed-wheel provider acceptance.
- 107 new deterministic tests; full suite 254 passed / 1 opt-in live skip.
  Installed real qwen3:8b smoke passes with exact READY output.
- A-003 approval, D-015 decision, provider contract, and Epic 2 checkpoint.

### Validation fixes
- Increased the local cold-start request deadline from 120 to 300 seconds after
  a real timeout. Kept finite cancellation and preserved failure evidence.
- Clarified the smoke prompt after an extra period, retaining its exact-output
  assertion. Preserved both initial failures and final passing verification.

### Boundary
- Runtime dependencies remain empty. No HistoryForge or notebook changes,
  command execution, agents, or orchestration. Stop before Epic 3.

## Unreleased — Epic 1 — 2026-09-19

### Added
- Immutable project, milestone, task, approval, and snapshot models with strict
  JSON schema, structural atomic-task validation, and acyclic dependency checks.
- Guarded SQLite persistence with transactional saves, optimistic revisions,
  explicit missing/busy/corrupt/schema errors, and no automatic data reset.
- State validate/save/show/list CLI, documented example data, and new fixed log events.
- Rollback, stale write, corruption, concurrent writer, restart, path, and Unicode
  tests; full suite now passes 147 tests. Fresh wheel state acceptance passes.
- Approval A-002, state contract, updated living docs, and Epic 1 checkpoint.

### Preserved
- Existing foundation behavior and all 63 baseline tests.
- No new runtime dependencies, provider calls, HistoryForge changes, or real
  managed-project registration. Stop before Epic 2.

## 0.1.0 — Foundation — 2026-09-19

### Added
- Standalone Git repository and Python 3.12+ package, private Python 3.12.13 setup,
  development lockfile, and explicit project identity.
- Typed configuration, fixed-event logging, workspace/root/identity validation,
  offline health CLI, and domain errors without untrusted-value disclosure.
- 63 tests, isolated build and clean wheel-install verification, and retained
  command evidence. Corrected the source manifest to include config and fixtures.
- Authoritative governing documents, recorded CEO approval A-001, review,
  and Epic 0 checkpoint. Historical handoff entry points direct here.

### Scope
- Epic 0 only. No HistoryForge production changes, provider calls, or Epic 1 work.
- No runtime third-party dependencies; no user content deleted.

## Bootstrap audit — 2026-09-19 (before approval)

### Audited
- Read all 17 governing/handoff files and inspected the actual workspace/source.
- Established that the standalone framework root and Git repository are absent.
- Ran seven dependency-free baseline audit checks successfully, compiling 16
  existing Python source files in memory; retained script and command output.
- Verified discovered Python is 3.11.9 and lacks pytest/ollama. Provider execution,
  full package build, and V1 acceptance remain unverified.
- Recorded incomplete HistoryForge prompts, source risks, and duplicate handoff
  artifacts in AUDIT_REPORT.md. No production source or user content was deleted.

### Updated
- Synchronized brain, roadmap status, task board, health, and decision observations.
- Prepared the Epic 0 proposal and acceptance criteria for initial roadmap approval.
- Saved an audit checkpoint; no framework implementation or Git commit is claimed.

## Original handoff (historical)
### Added
- Project Context
- Project Brain
- Company Manual
- Roadmap
- Task Board
- Project Health
- Decision Log
- Coding Standards
- Architecture
- AI Rules
- Agent Specifications
- Engineer Bootstrap
- Project Template
- Review Checklist
- Testing Standard

### Direction
Established AI Software Company as the primary framework project, with HistoryForge as the first managed project.
