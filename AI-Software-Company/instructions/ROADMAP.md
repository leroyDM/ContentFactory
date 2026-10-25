# AI Software Company — Roadmap

Legend: [ ] planned · [~] in progress · [x] complete · [!] blocked · [?] approval

Current A-011 requests automated episode preparation through finished video.
Repository/tool audit and the concrete implementation plan are complete; the
episode coordinator and missing source/script/art stages remain to be built.
Current A-012 authorizes public setup downloads and the local Qwen/art dependency
stack, now installed under ContentFactory/AI/ComfyUI in a separate environment.
New-topic source retrieval policy remains separate. See TASK_BOARD.md
and HistoryForge `instructions/AUTOMATION_PLAN.md`. V1 rendering completion below
must not be interpreted as completed arbitrary-topic automation.

Latest A-010 is complete: the user accepted V6 and superseded generated files
have been removed. The complete latest run/player and offline development/runtime
dependencies remain. 106 tests, 16 subtests, four actual media routes, offline
build/install and 11 fresh V6 checks pass. See TASK_BOARD.md and HistoryForge
`evidence/cleanup-v6/`; old-media retention and pending acceptance below are historical.

Prior A-009 HistoryForge revision is complete for review: shorter added narration
pauses with the accepted comic appearance retained. 106 tests, 16 subtests, 11
media checks, offline build/install and actual resume checks pass. The 59.895333-
second sample removes 1.68 seconds of narration silence and retimes captions and
panels. See TASK_BOARD.md and HistoryForge `evidence/compact-pauses-v6/`.

Prior A-008 HistoryForge revision is complete for review: a richer motion-comic
sample using existing detailed artwork and local compositing. 98 tests, 16
subtests, 11 media checks and offline build/install pass. See TASK_BOARD.md and
HistoryForge `evidence/motion-comic-v5/` for current evidence and limits.

Prior A-007 HistoryForge revision is complete for review: articulated local 2D
actions, reviewed art/architecture pronunciation targets and actual offline Qwen
storyboard integration. 90 tests, 16 subtests, 11 media checks and offline clean
installation pass. Model choices required editorial correction; listening review
remains pending. See TASK_BOARD.md and HistoryForge `evidence/offline-2d-v4/`.

## Approval and measured status — 2026-09-19

The CEO's A-004 blanket approval covers all V1 milestones and HistoryForge.
Epics 0–9 are implemented and tested; HistoryForge's production pipeline,
clean installation and final supervised live-role acceptance pass. Historic
Epic 0–2 stop boundaries are superseded. See TASK_BOARD.md and V1_RUNTIME.md.

## Epic 0 — Foundation
- [x] Verify standalone AI-Software-Company repository
- [x] Python 3.12+ project — private Python 3.12.13
- [x] Package structure — installed source/wheel package
- [x] Configuration — typed, strict TOML
- [x] Logging — fixed events, no dynamic secret-bearing payloads
- [x] pytest — 63 tests pass
- [x] Base docs — canonical instructions directory
- [x] Workspace safety check — identity, cwd, containment, path aliases
- [x] Project health check — offline CLI, JSON and text output

## Epic 1 — Project State
- [x] Project model
- [x] Milestone model
- [x] Task model
- [x] Approval model
- [x] Persistent status — transactional snapshots and revisions
- [x] Atomic task validation — required fields, references, acyclic dependencies
- [x] State repository — guarded SQLite storage, CLI, failure/restart tests

## Epic 2 — Provider Layer
- [x] Provider interface — typed protocol and immutable text records
- [x] Ollama provider — bounded loopback text chat; installed live smoke passes
- [x] Qwen3:8B config — strict local settings and finite cold-start deadline
- [x] Error/capability reporting — safe codes; advertised versus exposed features
- [x] Provider tests — 254 total pass, one opt-in live skip; separate live verification passes

## Epic 3 — Execution Layer
- [x] Workspace/root enforcement
- [x] Command execution
- [x] stdout/stderr capture
- [x] Timeouts
- [x] Exit-code handling
- [x] Safe file operations
- [x] Test execution
- [x] Retry support

## Epic 4 — Project Manager Agent
- [x] Role instructions
- [x] Repository inspection
- [x] Roadmap generation
- [x] Milestone generation
- [x] Change impact analysis
- [x] CEO approval request

## Epic 5 — Engineer Agent
- [x] Role instructions
- [x] Task packaging
- [x] Code/file generation
- [x] Test/fix loop
- [x] Completion evidence
- [x] Documentation updates

## Epic 6 — Reviewer Agent
- [x] Acceptance review
- [x] Architecture review
- [x] Code quality
- [x] Security checks
- [x] Test sufficiency
- [x] PASS/FIX_REQUIRED/BLOCKED

## Epic 7 — Tester Agent
- [x] Acceptance test planning
- [x] Execution
- [x] Regression tests
- [x] Evidence report

## Epic 8 — Orchestrator
- [x] Role scheduling
- [x] Context handoff
- [x] Approval gates
- [x] Retry thresholds
- [x] Checkpoints
- [x] Pause/resume
- [x] Escalation
- [x] Milestone closeout

## Epic 9 — HistoryForge Integration
- [x] Register HistoryForge
- [x] Audit existing repository
- [x] Reuse working code
- [x] Identify safe cleanup — preserve original user research
- [x] Produce completion roadmap
- [x] CEO roadmap approval — A-004
- [x] Bounded autonomous workflow and inspected recovery — live role cycle completes; direct engineering intervention is documented
- [x] Research validation — reviewed evidence packs, stale-review rejection
- [x] Script generation — traceable Hindi/English scene compilation
- [x] Image prompts — evidence-linked illustrative prompts
- [x] Narration — actual local Hindi speech
- [x] Subtitles — timed English SRT, burned-in captions and selectable track
- [x] Video assembly — actual H.264/AAC MP4
- [x] Production QA — formats, duration, signal, sources, decoding and visual frame review
- [x] Publishable format — playable validation short; editorial release review remains separate

## Version 2 backlog

Completed within HistoryForge's documentary objective after V1: A-005 user review
corrections add illustrated 2D motion, measured narration beats, conversational
Hinglish and configurable faster speech. The 55-second revision is ready for
subjective user review; see TASK_BOARD.md and HistoryForge revision evidence.

Concurrent agents, cloud runners, GUI dashboard, notifications, advanced semantic memory, plugin ecosystem, remote team mode, cost dashboards, PR/deployment automation.

A-006 follow-up delivers modern Hindi wording and pronunciation handling while
retaining the accepted illustrated style. The new 61-second narration sample and
two-voice opening comparison are technically verified and await listening review.
