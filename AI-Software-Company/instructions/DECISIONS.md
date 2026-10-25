# AI Software Company — Decisions

## D-026 — Install an isolated local image stack alongside existing Qwen

A-012 explicitly authorizes dependency installation. Keep Qwen3:8b in the existing
Ollama service and install official ComfyUI v0.36.0 in ContentFactory/AI/ComfyUI,
with a separate Python environment and pinned CUDA 12.6 PyTorch 2.11 packages.
The real GPU tensor test confirms GTX 1660 Ti (sm_75) support. Use the SD1.5
EMA-only safetensors checkpoint from its public retained mirror, pin its revision
and verify the published LFS SHA-256. Retain source/license and exact package lock.
Standard-library HTTP cannot perform diffusion; ComfyUI supplies the maintained
local engine and workflow API without changing HistoryForge's Kokoro environment.

Bind services to loopback, disable custom/cloud API nodes, use offline Hub flags,
and schedule Qwen and image-model residency sequentially on the 6 GiB GPU. Use a
fixed workflow with validated model text, rather than executing model-generated
code. Provide start/status/live-smoke commands and keep the original V6 untouched.
The image smoke test is a dependency milestone, not new-topic episode completion
or proof of historical accuracy/visual quality. Source retrieval and the full
A-011 coordinator remain separate implementation work. Public setup downloads
are now authorized; no paid/cloud generation or external publication is inferred.

## D-025 — Separate episode automation from engineering orchestration

A-011 requires a content-production coordinator over evidence retrieval, local
LLM script/scene planning, artwork, narration, timed rendering and QA. Reuse the
working media pipeline and provider rather than treating the framework's
engineering-role orchestrator as an existing topic-to-video implementation.
Keep machine validation distinct from human source/publication review. Use
validated episode data to replace Deccan-specific labels. Persist stages and
artifact identities so retry/resume can run without manual file edits.
Research/art network policy and provider choice remain unresolved; do not claim
these capabilities or install a paid/cloud dependency before resolving them.
See HistoryForge `instructions/AUTOMATION_PLAN.md` for acceptance criteria.

## D-024 — Retain the accepted V6 and remove superseded generated artifacts

A-010 accepts V6 and supersedes old-media retention instructions. Delete only
inventoried generated targets under HistoryForge, checking resolved paths,
containment and links before recursive removal. Retain all hash-bound artifacts
inside the V6 production run so existing QA and resume remain valid. Keep source,
Series research, historical audit records and the installed offline toolchain.
The extracted FFmpeg tools are retained; their redundant installer ZIP is removed.

V6 verification previously read V5's media directly. Retain its verified timings,
script/art hashes and quiet measurements as a small comparison baseline so the
current verification workflow continues after removing V5. The player and README
must reference the accepted V6 only. Remove disposable fixtures created by final
verification too; retain test/build evidence and the latest package artifacts.

## D-023 — Shorten added pauses while preserving accepted narration and visuals

A-009 retains the accepted V5 artwork and presentation. Add an explicit compact
pause profile: reduce per-beat padding from 60/120 ms to 20/30 ms and engine
sentence/clause minima from 160/60 ms to 100/40 ms. Do not trim weak consonants,
remove model breaths or time-stretch voiced audio. Keep hm_psi at 1.10 and the
same reviewed script/phonemes. Measure new durations to retime captions and panels.

Bind the profile to production resume identity. The standard default preserves
legacy runs with no pause-style identity field; changing profiles requires a new
run name. The recommended current sample command selects compact explicitly.
No new dependency, model, cloud request or artwork is needed. Automated checks
establish spacing reduction and synchronization, not subjective pacing acceptance.

## D-022 — Richer motion-comic presentation using local artwork

A-008 prefers visual detail and accepts moving-image comic treatment. Reuse the
four existing verified illustration plates and render independent panels,
close-ups, ink/print effects, beat-timed layouts and moving graphic accents with
Pillow/FFmpeg. Keep the original illustrations untouched and retain their actual
earlier image-generation attribution. This is not new offline image generation
or newly synthesized character animation. No dependency/model download is needed.

Bind the selected visual style to production resume identity and retain the
reviewed modern-Hindi pack, pronunciation overrides and narration settings.
Reserve the subtitle-only region established after V4's visual QA correction.
The local Qwen provider and articulated action renderer remain available.

## D-021 — Offline articulated animation and explicit pronunciation targets

A-007 uses local Qwen3:8b through the existing loopback-only provider to select
bounded 2D actions. Pillow draws original layered sets, jointed figures, tools and
objects; FFmpeg encodes frames locally. No cloud-generated reference image is
required. This is a finite procedural action library, not arbitrary AI video
generation. Research/translation review remains authoritative; model JSON is
data and cannot add code or approve new claims.

The first scene-level model plan was structurally valid but semantically poor.
Keep it as rejected evidence; use separate beat prompts and editorially inspect
every action before selecting the review film. Do not describe this as unattended
model reliability. Add reviewed per-word IPA overrides because Hindi G2P gave
architecture the wrong stress. Verify the exact synthesis phonemes; user listening
acceptance remains distinct from technical QA. The offline verification guard
blocks Python non-loopback networking; it is not an operating-system firewall.

## D-020 — Modern Hindi pronunciation and review identity

A-006 favors Hindi-led everyday phrasing and familiar English loanwords with
Indian pronunciation. Research packs may contain reviewed English-to-Devanagari
pronunciation spellings. The compiler derives exact spoken text without changing
the source pack or its review digest, and preserves uncertainty prefixes.
Sentences with these spellings use the Hindi speech path as a whole. Keep older
mixed-phoneme packs supported. Bind the selected existing local narrator to
resume settings. The current sample tries hm_psi at speed 1.10, with an hm_omega
opening comparison; suitability remains subject to the user's listening review.

An initial render exposed nested beat mutation during compilation; the evidence
gate rejected the resulting digest mismatch before output. Deep-copy scene beats
and test identity preservation for both pronunciation text and disputed claims.

## D-019 — User-directed illustrated Hinglish revision

A-005 corrects the presentation requirements after the user's review. Use mixed
Hindi/English phonemes with one existing local narrator and configurable speed;
time captions and visual callouts from separately measured narration segments.
Generate reference artwork with the available built-in image tool, retain prompts
and hashes in HistoryForge, and render 2D motion locally with existing Pillow and
FFmpeg dependencies. Label the historical artwork as illustrative and diagrams
as schematic. Asset and speech-setting changes invalidate resume identity.
Do not mistake automated signal checks for human pronunciation acceptance.

## D-017 — Evidence-based role corrections and completion limits

Real Qwen runs exposed timeout, output and verdict-format failures that fixtures
alone could not reveal. Keep failed cycles and direct corrective interventions.
Use 4096 context, bounded role outputs and temperature 0.7 for role calls, per
[Qwen's non-thinking guidance](https://huggingface.co/Qwen/Qwen3-8B). Use explicit
JSON schemas for all roles and a disjoint verdict schema coupling PASS to an
empty defect list; retain deterministic validation after generation. PM output
never creates its own approval. Grammar design follows supported `oneOf` branches
without mixing root properties, documented by
[llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md).

The final supervised HistoryForge task passes actual review, tests and assessment.
This proves the delivered workflow, not universal unattended model correctness.
New plans archive completed history; inspected retries retain earlier evidence.

## D-018 — HistoryForge production and source gate

Preserve original Series research. Production consumes reviewed bilingual claim
packs with classifications, source locators and a content digest. Model drafts
cannot self-approve. Use local Kokoro Hindi speech, measured scene durations,
English captions, original graphics and FFmpeg; dependencies/assets are private,
pinned/hashed and attributed in HistoryForge. The initial Piper voice was not
used after its dataset restriction was found. A short real film validates V1;
authoring a full series and publishing it remain separate editorial work.

## D-016 — Blanket V1 execution and runtime boundaries

A-004 supersedes per-milestone stop instructions. Continue Epics 3–9 sequentially.
Use explicit managed-project registration with a separate identity marker; stored
paths alone never grant authority. Local processes use argument arrays, bounded
output/deadlines and process cleanup. This is trusted local execution, not an OS
sandbox. Approved command specifications and writable file scopes belong to an
immutable plan; model output may propose scoped file content, never broaden its
own execution authority. Plan edits invalidate approval. Persist bounded attempts
and checkpoint at each role boundary; an interrupted uncertain write/run is
reported, not replayed invisibly. Keep providers and executors replaceable.

## D-015 — Epic 2 provider boundary

A-003 authorizes Epic 2. Use a structural Python Protocol and immutable text
records, with an Ollama-specific stdlib HTTP adapter. No runtime dependency or
vendor change. Loopback HTTP only; no environment proxies, redirects, cloud
models, automatic pulls, or retries. Separate advertised model capabilities
from implemented adapter features. Start with non-streaming text chat, bounded
input/output, finite request deadlines, 4096 context / 512 output tokens,
thinking off, and unload after each request for constrained local hardware.
Check the current official API and installed daemon before implementation.
CLI prompts are explicit UTF-8 files under the guarded framework workspace.
Provider output is returned as data; no command/file execution is introduced.

The first live smoke reached the original 120-second deadline. Local diagnostics
showed a cold model load, partial GPU offload, and GPU-discovery watchdog warnings.
Preserve that failure evidence and increase the explicit per-request default to
300 seconds; retain bounded cancellation and no automatic retry. No global Ollama,
driver, model, or hardware setting is changed. This is a provider configuration
adjustment within A-003, not a vendor or architecture replacement.

The second live call completed with `READY.` and failed the smoke's exact `READY`
criterion. Preserve the second report; clarify the sample prompt to explicitly
forbid punctuation while retaining the same exact-output assertion. This verifies
the basic text path, not broad instruction-following or engineering quality.

## D-014 — Epic 1 execution and state storage

CEO authorization A-002 approves Epic 1, stopping before Epic 2. Use stdlib
SQLite for transactional persistence and immutable dataclasses with strict JSON
interchange for project snapshots. JSON/Markdown/SQLite were already permitted
by PROJECT_BRAIN; this adds no dependency or architecture replacement.
Stored revisions reject stale writers; schema mismatches/corruption fail without
resetting storage. Provider execution and lifecycle scheduling remain deferred.

## D-001
Build AI Software Company before finishing HistoryForge. **Accepted.**

## D-002
HistoryForge remains a separate repository/project. **Accepted.**

## D-003
Local-first AI using Ollama + Qwen3:8B initially. **Accepted.**

## D-004
Providers must be replaceable. **Accepted.**

## D-005
Execution layer must not permanently depend on Continue. **Accepted.**

## D-006
Use sequential agents on constrained hardware. **Accepted.**

## D-007
Agents work on atomic tasks. **Accepted.**

## D-008
CEO approval gates for roadmap/material scope/architecture changes. **Accepted.**

## D-009
Workspace validation before modification. **Accepted.**

## D-010
gstack is reference material, not the base repository. **Accepted.**

## Historical audit record — 2026-09-19 (before A-001)

- D-001/D-002 remain in force: establish AI Software Company separately before
  undertaking HistoryForge completion.
- No standalone framework root or initial roadmap approval was found.
- The existing roadmap and the proposed Epic 0 execution task are awaiting CEO
  approval; no approval is inferred from previous direction statements.
- No architecture, vendor, dependency, or deletion decision was made during the
  audit. Existing production code and original handoff archive were retained.
- Evidence: [AUDIT_REPORT.md](AUDIT_REPORT.md). Approval, when received, must be
  recorded explicitly with scope and date.

## D-011 — Execution approval and documentation home

**Approved by CEO, 2026-09-19, A-001.** Adopt the existing V1 roadmap and implement
Epic 0 in `G:\ContentFactory\AI-Software-Company`, stopping before Epic 1.
The framework's `instructions/` is authoritative. Preserve HistoryProject's
handoff as historical material with links to current docs; preserve HistoryForge.

## D-012 — Foundation implementation choices

**Engineering choices within A-001.** Use a Python src-layout package, frozen
dataclass configuration, stdlib TOML parsing, fixed-event stdlib logging, explicit
root/parent authority, JSON identity marker, and an offline health CLI. These
implement the approved boundaries without adding agent/provider/state behavior.
Workspace path validation is not represented as a process isolation mechanism.

## D-013 — Development dependencies and toolchain

**Engineering setup within A-001.** Private Python 3.12.13 and local .venv; do not
replace registered Python or modify PATH. No runtime third-party dependencies.

- pytest is mandated by TESTING_STANDARD and provides fixture/parameterized tests.
- build provides the PEP 517 isolated source/wheel frontend, absent from stdlib.
- setuptools supplies the PEP 517 packaging backend, also absent from stdlib.
- Existing uv manages installation and the development lockfile; it is tooling,
  not a runtime dependency of the framework.

Metadata declares these roles; uv.lock pins resolved development versions.
The isolated build used setuptools 84.0.0; development used pytest 9.1.1 and
build 1.6.1. Clean installation and installed behavior were tested and recorded.
Future dependency changes remain subject to the existing dependency policy.
