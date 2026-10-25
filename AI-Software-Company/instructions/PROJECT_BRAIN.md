# AI Software Company — Project Brain

## Purpose
Persistent technical memory for all AI agents. Read this before changing the repository.

## Product identity
- Project: AI Software Company
- Type: Multi-agent software delivery framework
- Primary user: CEO / Product Owner
- Development model: local-first, replaceable provider/executor architecture
- First managed project: HistoryForge

## Verified V1 checkpoint — 2026-09-19

Current A-012 (2026-09-20) explicitly authorizes installing all local Qwen workflow
dependencies. Existing Qwen3:8b is retained; ComfyUI v0.36.0, an isolated CUDA
PyTorch environment and checksum-verified SD1.5 are installed under AI/ComfyUI.
HistoryForge supplies start/status/live-smoke commands and a package lock; see
`instructions/LOCAL_RUNTIME.md` and `evidence/local-qwen-setup/`. The old empty
ComfyUI-directory observation is superseded. No cloud inference is configured.
Live setup acceptance passes: real Qwen prompt to local 768 x 432 image, inspected
output, 114 tests plus 16 subtests (four optional media skips), offline build and
11 V6 checks. Qwen/image measured 34.937/273.438 seconds including first model load.
Startup/health commands work; the V6 hash and original Series are preserved.
The smoke image is not a production scene-fidelity or quality acceptance.

The wider A-011 request remains topic-to-video automation. Manual source/script
preparation, general comic labels and durable episode coordination still need
implementation. The framework orchestrator manages engineering tasks, not content
production. See HistoryForge `instructions/AUTOMATION_PLAN.md`. Source retrieval
policy remains separate; installing dependencies does not complete this workflow.

Latest A-010 accepts the V6 video and requests keeping only the latest version.
HistoryForge's superseded media, comparison clips, test/install fixtures, old
packages and generated caches are removed. The complete V6 run/player, source,
research, required offline tools/assets/cache and audit evidence remain. Old
media preservation/pending V6 acceptance notes below are historical. The verifier
uses a retained measurement baseline rather than deleted V5 files. Fresh checks
pass 106 tests, 16 subtests, four real media routes, offline build/install and
11 V6 checks. The MP4 hash is unchanged. See `HistoryForge/instructions/evidence/cleanup-v6/`.

Prior clarification A-009 accepts V5's appearance and requests shorter pauses.
HistoryForge's compact profile reduces added spacing while retaining the reviewed
words, hm_psi at 1.10, pronunciation targets and artwork. Narration is 1.68 seconds
shorter; the retimed film is 59.895333 seconds. 106 tests, 16 subtests, 11 media
checks, offline build/install and actual resume checks pass. All twelve encoded
compositions and credits were inspected. V5 and original Series are preserved.
See `HistoryForge/instructions/evidence/compact-pauses-v6/`. New pacing still
requires user listening acceptance. Framework runtime is unchanged.

Prior clarification A-008 asks for richer graphics and accepts moving images in
comic style. The new 61.583333-second sample uses existing detailed artwork with
independent panels, close-ups, print/ink effects and beat-timed transitions.
98 tests, 16 subtests, 11 media checks and offline build/install pass. Encoded
frames are inspected. Rendering stays local; generating new reference artwork
offline is not added. Narration content/settings/phonemes/timings are unchanged,
while fresh synthesis has small PCM differences retained in evidence.
See `HistoryForge/instructions/evidence/motion-comic-v5/`.

Earlier clarification A-007 rejects moving stills as sufficient animation,
reports art/architecture pronunciation and requires offline-model compatibility.
HistoryForge now uses reviewed phoneme overrides and a local articulated 2D
action renderer. Actual Qwen3:8b drafts were generated through loopback and
editorially corrected; it is a finite action library, not arbitrary AI video.
90 tests, 16 subtests, 11 video checks and offline clean installation pass.
The 61.583333-second sample and isolated pronunciation sentence await listening
review. Evidence: `HistoryForge/instructions/evidence/offline-2d-v4/`.

Earlier user clarification A-006: accepted visuals, but speech needs clarity and
modern Hindi. The current 61-second sample uses Hindi-led wording, reviewed
loanword pronunciations, hm_psi at 1.10 and a same-script hm_omega comparison.
62 tests, 16 subtests, 11 media checks and clean installation pass. Keep voice
quality pending user listening review. Earlier A-005 narration is superseded.

Subsequent user correction A-005: HistoryForge defaults to conversational Hinglish
and a faster 1.15 speech setting, with generated illustrations and narration-timed
2D diagrams. The new 55-second sample passes 50 tests, 16 subtests and 11 media
checks, plus clean installation. See its `instructions/evidence/illustrated-hinglish-v2/`.
Earlier Hindi/card-only samples below are historical; user listening review of
the revision remains pending.

A-004 is blanket approval for all remaining V1 work and HistoryForge integration;
it supersedes historical milestone stop notes below. Execution, role contracts,
project planning/approvals, orchestration, persisted evidence and recovery are
implemented. The full suite passes 313 tests with one opt-in live skip; isolated
builds, fresh wheel installation and installed lifecycle acceptance pass.
Verification records source hashes and rejects changes during the run.
See V1_CHECKPOINT.md, V1_RUNTIME.md and TASK_BOARD.md for final evidence.

HistoryForge is registered and has a real `.company` state record. Its production
pipeline has rendered a 69.006-second Hindi/English documentary with passing
media QA. Original Series content remains unchanged. Qwen engineering needed
direct corrective intervention after bounded failures. Its final live cycle now
completes engineering, review, test planning, actual tests and tester assessment.
Preserve the earlier failures and recorded intervention.
Do not claim zero-intervention autonomous delivery or general model reliability.

## Historical Epic 2 checkpoint — 2026-09-19

- Canonical repository: `G:\ContentFactory\AI-Software-Company`, branch `main`.
- Authoritative governing documents: this repository's `instructions` directory.
- HistoryProject contains the archived handoff and an empty source placeholder.
- HistoryForge has partial source and stored research. Seven local baseline
  checks pass; model execution and production output quality are unverified.
- CEO approval A-001 established the roadmap; A-002/A-003 authorized Epics 1/2.
- Epic 0 is verified: strict configuration, event-only logging, root/identity/cwd
  validation, and an offline health CLI. 63 tests, isolated builds, fresh wheel
  installation, installed smoke checks, and invalid-boundary rejection pass.
- Private Python 3.12.13, pytest 9.1.1, and build 1.6.1 are installed. The older
  registered Python was not replaced. Runtime package dependencies: none.
- Epic 1 is complete: immutable project/milestone/task/approval records, strict
  JSON interchange, structural task validation, transactional SQLite snapshots,
  optimistic revisions, and state validate/save/show/list commands.
- Epic 2 is complete: provider-neutral text protocol, strict local Qwen3 settings,
  bounded Ollama HTTP, capability/error reporting, and provider check/chat CLI.
- Full verification passes 254 tests (one opt-in live test skipped), isolated
  build, fresh wheel install, and installed state/provider acceptance. Installed
  real qwen3:8b returns exactly READY with no truncation. Real project data was not seeded.
- Ollama 0.34.2 and GTX 1660 Ti were observed. First live request timed out at
  120 seconds; bounded default is now 300 seconds. A second response added a
  period; the sample prompt was clarified without relaxing its exact assertion.
  Both failures and the final successful run are preserved in evidence.
- Stop before Epic 3. Execution, roles, orchestration, and HistoryForge repairs
  remain deferred. Short text smoke success does not certify autonomous engineering.
- See [EPIC_2_CHECKPOINT.md](EPIC_2_CHECKPOINT.md), [PROJECT_HEALTH.md](PROJECT_HEALTH.md),
  and [TASK_BOARD.md](TASK_BOARD.md). The earlier AUDIT_REPORT is historical.

## Core architecture
```text
CEO
 ↓
Project Manager
 ↓
CEO Approval Gate
 ↓
Orchestrator
 ├─ Task Manager
 ├─ Project Memory
 ├─ Provider Layer
 ├─ Execution Layer
 └─ Status/Checkpoint Manager
      ↓
   Engineer
      ↓
   Reviewer
      ↓
   Tester
```

Agents may share the same underlying model while remaining logically separate through role prompts, permissions, and responsibilities.

On constrained local hardware, agents should normally execute sequentially.

## Role boundaries
### CEO
Approves roadmap, material scope changes, and major architecture changes.

### Project Manager
Owns roadmap, milestones, dependencies, change impact, project status, and approvals. Does not write production code.

### Engineer
Owns code, files, tests, bug fixes, build verification, and implementation documentation. Does not change roadmap or invent features.

### Reviewer
Validates correctness, architecture, maintainability, security, and test sufficiency.

### Tester
Validates acceptance criteria and regression safety.

## Task model
Prefer atomic tasks:
- one objective
- explicit scope
- acceptance criteria
- dependencies
- definition of done
- independently retryable

## Approval model
CEO approval required for:
- first roadmap
- material roadmap changes
- scope expansion
- major architecture changes
- destructive migrations
- major dependency/vendor changes

## Provider layer
Target:
```text
providers/
├── ollama
├── anthropic
├── openai
└── gemini
```
V1 prioritizes Ollama with Qwen3:8B.

Epic 2 implements the Ollama adapter behind `Provider.capabilities/chat`. It uses
loopback HTTP only, no environment proxies, and no runtime dependencies. Models
report capabilities; this adapter exposes text and boolean thinking only. It does
not stream, execute tools, download models, retry, or send data to cloud models.
Defaults: 4096 context / 512 output tokens, thinking off, 300-second HTTP deadline,
unload after generation. See PROVIDER_LAYER.md for constraints and CLI examples.

## Execution layer
Target:
```text
executors/
├── local_shell
├── continue
├── codex
└── future
```

Core framework must not assume Continue is permanent.

## Local hardware constraint
Reported development machine (hardware not independently verified in this audit):
- Windows 11
- NVIDIA GTX 1660 Ti 6 GB VRAM
- 16 GB RAM
- Private project Python 3.12.13; older registered Python 3.11.9 retained
- Ollama
- VS Code

Avoid loading many large models simultaneously.

## Memory
Two categories:
1. Structured project state: milestone, task, approvals, blockers, repo path.
2. Knowledge memory: decisions, learnings, retrospectives, architecture rationale.

V1 may start with JSON/Markdown/SQLite before advanced semantic memory.

Epic 1 implements SQLite snapshots at `.company/state.sqlite3` (ignored by Git).
Use revision 0 for creation and load the latest revision before updates. No
automatic recovery/reset/migration or lifecycle scheduling is provided. Models
validate task structure and approval fields, not semantic task sizing or approver
identity. See PROJECT_STATE.md for the storage/API/CLI contract.

## Workspace safety
Before any modification:
- verify expected repository root
- verify working directory
- verify project identity
- enforce allowed workspace boundaries

Never modify a sibling project by mistake.

## HistoryForge knowledge
Target pipeline:
```text
Topic
↓
Research
↓
Knowledge Base
↓
Final Script
↓
Image Prompts
↓
Narration
↓
Video
↓
Publishable Output
```

HistoryForge source includes SeriesCreator, ResearchPromptBuilder, ResearchPlanner,
ResearchGenerator, ResearchConsolidator, and layered prompt handling. Limited
offline behavior is verified for the creator, prompt builder, planner, and
consolidator; ResearchGenerator's provider execution is unverified. Six task
prompt files are empty. Do not infer complete working capability from file presence.

## Cleanup policy
Deletion checklist:
1. unreferenced?
2. obsolete/duplicate?
3. equivalent functionality retained?
4. build/tests still pass?
5. documented?

Never delete user source content.

## Lessons learned
1. Large prompts can stall/degrade local 8B execution.
2. Atomic tasks improve reliability.
3. Workspace validation is mandatory.
4. Compile success != output quality.
5. Do not polish architecture forever.
6. Prefer complete vertical capabilities.
7. Keep providers/executors replaceable.
8. Preserve working code until evidence supports replacement.

## Historical Epic 2 stopping point (superseded by A-004)
Epic 2 is complete with verification evidence and a local Git checkpoint.
The next possible milestone is Epic 3 (Execution Layer); await the next execution
instruction before implementing it.
