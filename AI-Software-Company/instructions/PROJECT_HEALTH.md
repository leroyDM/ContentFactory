# AI Software Company — Project Health

Portable restore kit, 2026-10-25: the workspace now includes a hardware-aware
Windows installer and source-only GitHub export. A clean Core restore installs
this framework and HistoryForge from their local source and passes import/tool
checks. Framework runtime code is unchanged. See [RESTORE.md](../../RESTORE.md)
for new-PC setup, shared dependencies, model choices and the tested scope.

Shared runtime cleanup, 2026-10-25: the framework's existing CPython 3.12.13 base
now also supports both approved News/History voice environments. Retired
installation-test environments and empty scaffolding were removed; the canonical
framework, offline dependencies and content remain. Framework regression results:
313 passed, one optional test skipped. HistoryForge: 118 passed, four optional
encoder cases skipped, 16 subtests; one real encoder/resume check passed separately.
All 910 protected content files matched their pre-cleanup hashes.
See [the workspace cleanup report](../../CLEANUP_REPORT.md) for the shared tool
paths, detailed removals and other project checks. Framework runtime code is unchanged.

A-012 dependency setup, 2026-09-20: existing Qwen3:8b works with newly installed
ComfyUI v0.36.0, a separate 85-package environment and verified SD1.5 checkpoint.
CUDA tensor execution and real local Qwen-to-image generation pass. Measured
Qwen/image times: 34.937/273.438 seconds (first image includes model loading).
114 tests and 16 subtests pass; four optional media routes are skipped. Offline
source/wheel build, source-package support-file inclusion, start/status, media
doctor, dependency compatibility and all 11 fresh V6 media checks pass. Accepted
MP4 hash and original Series are unchanged. The image was inspected; it is a valid
illustrated landscape but does not clearly represent every prompted feature.
Full A-011 topic-to-video automation and production scene quality gates remain.
See HistoryForge `instructions/evidence/local-qwen-setup/VERIFICATION.md`.

A-011 automation audit, 2026-09-20: existing rendering remains functional; fresh
baseline passes 102 tests and 16 subtests with four optional media skips. An
initial sandbox test run hit 26 temporary-directory permission errors; user-context
retry passed without code changes. Topic-to-video coordination, source/script
preparation, general comic labels and artwork generation are still missing.
The original finding of no ComfyUI application/model is superseded by A-012 above.
See HistoryForge `instructions/AUTOMATION_PLAN.md`; source retrieval policy remains separate.

Current A-010 cleanup measurement: the user accepted V6. After removing old
generated media, 106 tests and 16 subtests pass, including four actual encoding
routes. Offline build/clean installation and all 11 freshly run V6 media checks
pass. Tool hashes, complete V6 artifacts and latest-only player links are verified.
The MP4 is unchanged; original Series is preserved. Final temporary verification
fixtures are also removed. Audit: HistoryForge `instructions/evidence/cleanup-v6/`.
Earlier old-media preservation and pending V6 acceptance statements are historical.

Prior HistoryForge A-009 measurement: 106 tests and 16 subtests pass across four
real video routes. The 59.895333-second V6 film passes 11 media checks and offline
build/clean installation. Actual resume preserves output; changing the pause
profile is rejected. Narration is 1.68 seconds shorter with voice, speed, wording,
phonemes and art preserved. Quiet time falls from 9.89 to 8.21 seconds; the longest
measured gap falls from .35 to .26 seconds. All 12 encoded compositions and credits
were inspected. Source/asset hashes, original Series and V5 preservation pass.
User listening acceptance remains pending. See HistoryForge
`instructions/evidence/compact-pauses-v6/`. Framework runtime remains unchanged.

Prior HistoryForge A-008 measurement: 98 tests and 16 subtests pass across four
real video routes. The 61.583333-second motion comic passes 11 media checks and
offline build/clean installation. All 12 final compositions and credits were
inspected; subtitle space, internal panel motion, output hashes and preservation
checks pass. The sample reuses existing generated illustrations locally. New
offline artwork generation and character performances are not claimed. Narration
inputs and timings match V4; fresh PCM differences are measured and retained.
See HistoryForge `instructions/evidence/motion-comic-v5/`.

Prior HistoryForge A-007 measurement: 90 tests and 16 subtests pass, including
three actual encoding paths. The 61.583333-second articulated 2D film passes 11
media checks, offline build and clean installation. All 12 beat frames and credits
were inspected after fixing subtitle overlap; actual encoded internal motion,
artifact hashes, resume settings and preserved prior outputs were verified.
Local Qwen3:8b planning works through loopback but required editorial correction.
The renderer uses a finite local action library; speech/listening acceptance is
pending. See HistoryForge `instructions/evidence/offline-2d-v4/`.

Historical framework V1 measurement (runtime unchanged in this revision):
implementation and required acceptance pass.
Execution/planning/roles/orchestration: 313 full-suite tests pass, one optional live
skip. Isolated source/wheel builds, fresh installation and installed lifecycle
acceptance pass. The earlier A-006 HistoryForge narration revision passes
62 tests and 16 subtests, including actual title-card and animation encoding.
Its 61.383333-second modern-Hindi film passes 11 media checks and clean installation.
The user accepted the preceding illustrated visuals; the same style is retained
with new narration timing. User listening/voice-choice review remains pending.
The earlier Hindi and illustrated Hinglish films and their evidence are preserved.
The final supervised Qwen cycle completes with reviewer PASS, actual tests exit 0,
and tester PASS. Earlier bounded failures and direct engineering correction remain
the material reliability limitation. See V1_CHECKPOINT.md and evidence/*.json.

## Historical Epic 2 measurements

The table and limits below describe that earlier checkpoint, not current V1 scope.

| Area | Measured result |
|---|---|
| Standalone repository | `G:\ContentFactory\AI-Software-Company`, local Git branch main |
| Python | Private 3.12.13 under .tools; .venv uses it |
| Package | 0.1.0, src layout, Python 3.12+ metadata, no runtime dependencies |
| Development setup | uv.lock; pytest 9.1.1, build 1.6.1; isolated backend used setuptools 84.0.0 |
| Configuration | Immutable typed TOML; unknown/malformed/oversized input rejected |
| Logging | Fixed events to stderr, no global handlers or untrusted payloads |
| Workspace safety | Explicit roots, identity, cwd, containment; Windows path/link checks |
| Project state | Immutable typed models, strict JSON, task/reference/dependency validation |
| Persistence | Transactional SQLite; optimistic revisions; rollback, corruption, and concurrency checks |
| State CLI | validate/save/show/list; restart persistence and UTF-8/Windows terminal compatibility |
| Local suite | 254 passed, 1 opt-in live skip in 22.37s, exit 0; includes integration and acceptance |
| Build | Isolated source archive and wheel from source archive, exit 0 |
| Clean install | Wheel installed offline into a fresh private venv, exit 0 |
| Installed smoke | Import/version/health, state persistence, provider check/chat pass; expected failure checks return exit 1 |
| Documentation | Canonical instructions directory; archived HistoryProject handoff points here |
| Provider | Replaceable protocol, local Ollama adapter, strict config, safe errors/capabilities, deadlines and fixed logs |
| Real local model | Ollama 0.34.2, qwen3:8b Q4_K_M; installed CLI returns exact READY, stop, 34 input / 2 output tokens |
| Hardware observation | GTX 1660 Ti; 16 GB physical memory; partial GPU offload and cold-load delays observed |

Evidence: [verification transcript](evidence/epic2-validation.json),
[checkpoint](EPIC_2_CHECKPOINT.md), and [review](REVIEW_CHECKLIST.md).
Reproduce using `python scripts/verify.py --live` from the configured project venv
and root. Omit `--live` for model-independent tests/install acceptance.

The first live run timed out at 120 seconds; the configured deadline is now 300
seconds. The second returned an extra period; clarified the sample prompt and
retained the exact-output assertion. Final verification exits 0. Prior failures
are preserved, not overwritten or reclassified as passes.

## Limits

- Workspace validation is a cooperating-caller guard, not an OS sandbox. It does
  not prevent bypassing callers or hostile concurrent filesystem changes.
- Only Windows/Python 3.12.13 was exercised. Other platforms/interpreters are not
  certified by this run.
- The health command still covers foundation checks only. The verification
  script additionally covers state persistence and provider behavior. Agents,
  execution, and HistoryForge production behavior remain future milestones.
- Live evidence covers one short local text prompt, not general accuracy, tool
  execution, long-context quality, or other models. Cold-start timing depends on
  local resources. Deadlines disconnect the client but cannot guarantee server
  cancellation. The adapter trusts local Ollama's model metadata.
- Approval records are data, not authentication. Lifecycle transitions and
  execution gates are not enforced by the snapshot store. Corrupt/unknown storage
  is rejected without automatic reset or migration.
- Python tooling may cache imports/builds. Health itself does not modify project
  data; read-only acceptance checks verify fixture contents remain unchanged.
