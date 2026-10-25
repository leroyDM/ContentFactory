# HistoryForge V1 completion roadmap

Current runtime update (2026-10-25): the user selected the tested News Chatterbox voice for both projects. Parler is retired; earlier instructions to retain both engines below are historical. Shared setup and paths are documented in ../../Docs/README.md.

## Portable restore kit - 2026-10-25

Added root Setup.cmd / Setup.ps1, Check-System.ps1, RESTORE.md and a pinned
dependency catalogue. Setup detects hardware, asks where missing dependencies
belong, reuses compatible installations and preserves approved narrator identity.
Hardware rules require no AI tokens; the optional existing local advisor is
bounded and cached. GitHub source exports exclude installed dependencies, model
weights, private News data and generated output; those outputs need a separate backup.

Validation: clean exported Core application installs passed for both projects,
including imports and FFmpeg execution. HistoryForge has 122 passing tests and
16 passing subtests (four optional media cases skipped); News has 17 passing tests.
All 186 pinned PyPI versions are available and all 48 approved Chatterbox source
files match upstream hashes. This is not a from-zero GPU/model restore test.
The high SDXL illustration option still needs visual review on suitable hardware;
no new audio engine, text-to-video engine or publishing automation was added.

## Shared runtime cleanup — 2026-10-25

The user requested cleanup across ContentFactory and News. News now reuses the
existing CPython 3.12.13 base and HistoryForge's pinned FFmpeg 9.0.1. Keep the
separate approved Parler and Chatterbox package environments: their dependencies
and voice identities differ. No narrator assets or production content were changed.

Post-cleanup verification: 118 tests and 16 subtests passed, four optional encoder
cases skipped; a real motion-comic encoder/caption/QA/resume case passed separately.
Doctor and real approved Aman speech on the shared base passed. All 910 protected
content files across the two projects matched their pre-cleanup hashes.
See [the workspace cleanup report](../../Docs/Engineering/CLEANUP_REPORT.md) for removals, shared
paths and the remaining functional scope. Earlier feature milestones below remain
historical; this cleanup does not implement topic-to-video automation.

## Shared runtime cleanup — 2026-10-25

The user requested cleanup across ContentFactory and News. News now reuses the
existing CPython 3.12.13 base and HistoryForge's pinned FFmpeg 9.0.1. Keep the
separate approved Parler and Chatterbox package environments: their dependencies
and voice identities differ. No narrator assets or production content were changed.

Post-cleanup verification: 118 tests and 16 subtests passed, four optional encoder
cases skipped; a real motion-comic encoder/caption/QA/resume case passed separately.
Doctor and real approved Aman speech on the shared base passed. All 910 protected
content files across the two projects matched their pre-cleanup hashes.
See [the workspace cleanup report](../../Docs/Engineering/CLEANUP_REPORT.md) for removals, shared
paths and the remaining functional scope. Earlier feature milestones below remain
historical; this cleanup does not implement topic-to-video automation.

## Current narrator update ? 2026-09-26

User explicitly requested the approved News Aman voice for HistoryForge and removal
of old voice models/test samples only. COMPLETE: Aman is the default for new
productions, speed 1.0 with the approved caption/seed and natural model pauses.
Modern Hindi and meaningful commas are persisted in AGENTS.md and the approval.
The adapter reuses the installed News GPU environment/model via config/voice.json,
produces measured 24 kHz scene/beat audio, and records voice configuration in resume
identity. The approved reference and a new 9.334-second HistoryForge preview are in
.tools/voices/aman. No new model download; no cloud or publication action.

Removed exactly three obsolete Piper/Kokoro model assets, 417,235,817 bytes. No old
standalone listening samples remained; existing narration WAVs and videos were
preserved. All 70 protected production files still match their hashes; V6 and
my_first_video completed-run resumes pass after deletion. Their legacy voices
remain selectable for completed-run compatibility, but retired models are not
reinstalled. The setup helper no longer downloads them.

Validation: 118 tests and 16 subtests passed (four optional encoder cases skipped
in the baseline); one actual motion-comic encoder/caption/QA/resume case also
passed. Real Aman inference on two reviewed history beats passed EOS, PCM, timing,
non-silence, clipping and decode checks. New adapter tests cover whole-word acronym
spelling, exact PCM/timing preservation, isolated dispatch and changed assets.
Full future episode listening remains a review step. Existing source, research,
artwork, narration and dirty user files were preserved. Evidence: 'evidence/aman-migration-20260926/'.


## Current request — A-011, topic-to-video automation

A-012 now prioritizes installation of all local Qwen workflow dependencies.
Qwen is already present; ComfyUI v0.36.0, its isolated CUDA-enabled environment
and the checksum-verified SD1.5 checkpoint are installed. GPU tensor execution,
package compatibility, Qwen structured output and the new runtime helper's unit
tests pass. The real Qwen-to-image test also passes: 34.937 seconds for Qwen,
273.438 seconds for the first 768 x 432 image. The image is visually inspected;
scene fidelity still needs production quality gates. Final setup: 114 tests,
16 subtests, four optional media skips, offline build and 11 V6 checks pass.
See `LOCAL_RUNTIME.md` and `evidence/local-qwen-setup/`. A-012 is complete;
no topic-to-video completion is implied.

The user wants to remove manual per-episode preparation. Audit and implementation
plan are in `AUTOMATION_PLAN.md`. The current CLI still requires prepared research
and artwork; the framework engineering orchestrator does not fill this gap.
At the original A-011 audit, local Qwen was available and ComfyUI directories
contained no app or models; A-012 supersedes that inventory. The audit's fresh
baseline passes 102 tests and 16 subtests with four optional media skips after
rerunning a sandbox temporary-directory permission failure in user context.
Public setup downloads and local artwork are now authorized. New-topic source
retrieval policy and the automatic episode command remain outstanding.

## Latest task — A-010, accepted V6 and completed cleanup

The user accepted V6 and requested keeping only the latest generated version.
Older media, comparison clips, disposable test/install outputs, old packages,
duplicate installer archive and generated caches are removed. Keep the complete
V6 run/player, source/research, required art/tools, offline dependencies and audit
evidence. Old-media preservation and pending V6 acceptance notes below are historical.

After cleanup, 106 tests and 16 subtests, four real encoding routes, offline
build/installation and all 11 fresh V6 media checks pass. The accepted MP4 and
all production hashes are unchanged. Its verifier now uses a compact retained
comparison baseline, and the README/player link only to V6. Verification fixtures
were removed afterward. See `evidence/cleanup-v6/`. This task is complete.

## Prior user revision — A-009, shorter narration pauses

The user accepted V5's appearance and requested fewer unnecessary pauses.
The compact pause profile reduces added spacing without trimming or stretching
speech. The same reviewed text, voice, speed, phonemes and art are retained.
Measured narration is 52.895333 seconds, 1.68 seconds shorter; quiet time falls
from 9.89 to 8.21 seconds. Captions and panels follow the new beat timings.

The 59.895333-second V6 film passes 11 media checks. 106 tests and 16 subtests,
four real encoding routes, offline build/clean installation and actual V6 resume
identity checks pass. All 12 encoded beat compositions and credits were inspected.
Original Series and V5 remain unchanged. Evidence: `evidence/compact-pauses-v6/`.
Review: `Output/run_deccan_motion_comic_v6/documentary.mp4` and the V6 comparison
player. Implementation is complete; new pacing awaits user listening acceptance.

## Prior user revision — A-008, richer motion comic

The user now accepts moving images in comic style to obtain richer graphics.
The new compositor reuses existing detailed illustration plates with independent
moving panels, close-ups, print/ink treatment and narration-timed transitions.
Rendering stays local and preserves the modern-Hindi narration settings. This
does not add offline generation of new artwork or new character performances.
The articulated renderer remains available. 98 tests and 16 subtests pass;
the 61.583333-second film passes 11 media checks and offline build/installation.
All 12 encoded beat compositions and credits were inspected. Current production
evidence is in `evidence/motion-comic-v5/`. Fresh speech has identical text,
settings, phonemes and timings, with small PCM amplitude differences recorded.

## Prior user revision — A-007, offline articulated 2D

The current deliverable uses actual jointed character/object actions instead of
panned illustrations. Local Qwen3:8b produces bounded action drafts; the checked
plan drives original Pillow animation, local Kokoro narration and FFmpeg encoding.
Both art and architecture are spoken with explicit reviewed phoneme targets.
The new path requires no cloud image generation or reference bitmaps.

90 tests and 16 subtests pass, including three actual media routes. Final evidence
and review materials are in `evidence/offline-2d-v4/`; the sample is
`Output/run_deccan_offline_2d_v4_review/documentary.mp4`. Initial model choices
needed editorial correction and frame inspection caught a subtitle overlap;
both failures are retained. This is a finite 2D action library with supervised
model planning, not unrestricted AI video generation. Listening acceptance is
pending. Historical V1 milestones and earlier samples follow below.

Authority: CEO blanket approval A-004, 2026-09-19, in AI Software Company.

Audit: 16 original Python files compile and seven offline baseline checks pass.
Working pieces: series creation, prompt construction, seven-part research plan,
research consolidation, and a simple Hindi script template. Gaps: no package/test
setup, old undeclared Ollama client, unchecked paths/overwrites, six empty prompts,
no source-validation gate, audio, subtitles, video, or production QA. Existing
research includes unsourced/inconsistent material; it is not verified history.

1. Preserve the original repository with a local Git checkpoint; add packaging
   and regression tests. Register with the framework and run a real scoped task.
2. Repair path/overwrite hazards and provider setup while reusing legacy APIs.
3. Add reviewed research packs with evidence references, explicit disputed/legend
   categories, provenance, and validation that blocks unreviewed publication.
4. Generate scripts and image prompts from approved claims, retaining traceability.
   Model-assisted drafts must pass the same deterministic validation.
5. Add local Hindi narration, scene-aligned English subtitles, original visual
   cards/assets, video assembly and credits, without paid/cloud services.
6. Verify formats, durations, audio, subtitle coverage, source coverage and final
   frame/audio quality; retain a playable production validation episode.

Acceptance: installable CLI, offline unit/integration tests, actual rendered MP4,
Hindi WAV narration, English SRT, source manifest, QA report and reproducible
instructions. Preserve existing Series files. A short episode validates the V1
pipeline; this does not mean a full multi-season historical series is authored.

Local media dependencies may be installed inside this repository under A-004:
FFmpeg for encoding/probing, Kokoro ONNX with its Apache-2.0 Hindi voice model
for narration, and Pillow for deterministic graphics. The Python standard
library does not supply these capabilities. Record versions and attribution.

## Verified production checkpoint — 2026-09-19

All six implementation steps above are delivered. Clean-wheel installation,
packaged prompts, installed validation/script commands, unchanged original
Series content, and actual Hindi film QA pass in `evidence/validation.json`.
The full offline suite passes 35 tests and 16 subtests with one optional media
skip; the separately enabled real FFmpeg integration passes. Final source hashes
are recorded with verification evidence.

The included film is `Output/run_deccan_v1/documentary.mp4`, 69.006 seconds,
four narrated scenes plus credits, 1280×720 H.264, AAC Hindi audio, and English
captions/subtitle track. Nine automated checks pass. Encoded opening and credits
frames were inspected; the first caption layout overlap was corrected and
re-encoded using verified narration. Audio checks establish non-silence and no
PCM clipping; pronunciation/listening and editorial release review are not
claimed as completed. No publication was requested or performed.

Framework integration also passes: the local Qwen task needed direct engineering
repair after bounded failures, then completed engineering, review, test planning,
actual tests and tester assessment with all gates passing.
Keep those failure/intervention reports; do not describe this as an uninterrupted
model-only implementation. See the framework's V1 checkpoint for the full result.

## Fresh user review test — 2026-09-19

At the user's request, generated new Hindi narration and a new 69.006-second
video from the reviewed Deccan pack in
`Output/run_review_test_20260919_195844/`. The complete HistoryForge suite,
including the enabled FFmpeg integration, passed 36 tests and 16 subtests.
All nine production QA checks and all recorded artifact hashes passed.
Inspected one encoded frame from each of the four scenes and the credits:
headings, source text and captions fit without overlap in those frames.
Listening, pacing and editorial acceptance await the user's review.
See `HistoryForge/instructions/evidence/review-test-20260919_195844/README.md` (local audit files).

## User-requested illustrated Hinglish revision — A-005

The user reviewed the earlier sample and requested generated reference images,
2D animation matched to narration, Hindi-English speech and a faster human-style
pace. That explicit request supersedes the earlier Hindi-only/title-card default.

Delivered four generated historical illustrations, measured narration beats,
mixed-language phonemization, configurable speech speed (default 1.15), and
animated diagrams/callouts over moving illustrations. The new reviewed pack is
`examples/deccan-hinglish-reviewed.json`; assets and prompts are retained under
`assets/deccan-illustrated-v2/`. Original research and prior films are preserved.

The revised film is `Output/run_deccan_hinglish_animated_v2/documentary.mp4`,
55 seconds with 12 narrated beats and credits. Final verification passes 50 tests
and 16 subtests, both actual encoder integrations, 11 media checks, isolated
build, clean installation and unchanged original research. Encoded frames and
motion were inspected. Listening and subjective editorial acceptance remain
with the user. See `HistoryForge/instructions/evidence/illustrated-hinglish-v2/README.md` (local audit files).

## Modern Hindi and voice clarity review — A-006

The user accepted the illustrated visuals and requested clearer speech with
modern Hindi. Delivered a Hindi-led script with familiar English loanwords and
reviewed Indian pronunciation spellings, selectable existing local male voices,
and a new hm_psi/1.10 sample. Accepted artwork and animation style are retained.
The original hm_omega voice reads the same opening for an informed comparison.

`Output/run_deccan_modern_hindi_v3/documentary.mp4` is 61.383333 seconds. The
revision passes 62 tests, 16 subtests, 11 media checks and clean installation.
A compilation/digest bug discovered by the first render was fixed and tested;
the failure evidence is retained. Output frames and hashes were inspected.
Subjective clarity and voice choice await user listening review; automatic signal
checks do not certify pronunciation. See `HistoryForge/instructions/evidence/modern-hindi-v3/README.md` (local audit files).
