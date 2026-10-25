# Cleanup and shared installations — 25 October 2026

[All instructions](../README.md)

Engineering/history reference. Use the [numbered user guides](../README.md) for current operation.

## Shared News voice consolidation - 2026-10-25

The user selected News Channel's tested Chatterbox Hindi Aman voice for both
projects. This supersedes earlier instructions below to retain two voice engines.

Removed 43,681 retired/duplicate files (9,168,978,347 bytes,
approximately 9.17 GB): `.venv-parler`, `Models/IndicParler`,
the obsolete Parler adapters/download tools, duplicate manual voice requirements,
Parler setup locks/manifests, and unnecessary new reference copies. Their paths
were checked against the protected-content manifest before deletion.

Both projects now use `G:\News - Channel\.venv-chatterbox` and
`G:\News - Channel\Models\ChatterboxHindi`, the same approved reference WAV,
and one shared inference adapter beneath `G:\ContentFactoryRuntime\voices\aman`.
The original News seed, voice settings, inference logic, natural-end checks and
watermark behavior are retained. HistoryForge's scene timing uses the resulting
24 kHz PCM audio. FFmpeg, base Python and Ollama were already shared.

Setup now registers shared components in `<install-root>/runtime-components.json`.
Either clone can restore independently; use the same install root when installing
both. The legacy HistoryForge media setup command delegates to the root installer,
so it no longer maintains a second FFmpeg installation procedure.

Validation:

- HistoryForge: 122 tests and 16 subtests passed; four optional media cases skipped.
- Real motion-comic encoding, captions, QA and unchanged-run resume: passed separately.
- News: 19 tests passed; all readiness checks passed on the GTX 1660 Ti.
- Shared setup: 15 tests passed, including reuse across renamed clone directories,
  changed-asset rejection, and migration of old voice configuration.
- Both real GPU adapters generated valid 3.88-second speech; H.264/AAC encode/decode passed.
  Their approved identities and synthesis method code match. Outputs from separate
  model loads are not byte-identical: the existing vendor decoder initializes random
  noise before the per-utterance seed. That behavior was preserved, not changed.
- Real bundled reference/adapter assets restored offline into a fresh fixture;
  a renamed second clone reused the same paths without a download.
- Full existing-PC setup succeeded for both projects without another model download.

Existing production runs, cached News audio, research and original approvals are
preserved. Use a new HistoryForge output name for Chatterbox; old Parler productions
keep their recorded identity. Automated checks do not replace a full listening review.

The remaining application/development and ComfyUI environments have distinct
requirements. Qwen, Gemma and the image checkpoint serve different functions.
Installer caches were audited: most large cache files are hard links to installed
packages, not separately allocated copies. Small historical approvals and references
remain for existing content; no saved content was deleted to remove a dependency.

Detailed manifests and evidence: `.maintenance/shared-voice-20261025/`.

Scope: `G:\ContentFactory` and `G:\News - Channel`.

Removed **5,536 redundant files containing 1,579,068,080 bytes** (about **1.58 GB**,
or **1.47 GiB**). This is file-content size, not a measurement of filesystem free
space. Temporary files created by the verification checks are counted separately.

## What was removed

| Removed | Reason |
| --- | --- |
| `ContentFactory\AI\FFmpeg` | Retired FFmpeg 8.1.1; News now uses HistoryForge's pinned 9.0.1 installation. |
| `ContentFactory\AI\Piper` | Retired executable/runtime and unused Lessac voice; neither current narrator uses it. |
| `News - Channel\.venv-audio-check` and `Models\WhisperSmall` | Abandoned audio-check environment/model with no active project references. |
| Framework `.tools\final-wheel-fe97ef5934` and nine `.tools\wheel-acceptance-*` directories | Disposable environments from completed installation tests. |
| Empty workspace scaffolding and zero-byte source placeholders | No working implementation or content. This includes empty `Workspace`, `Projects`, `Python`, `Templates`, `Assets`, `Archive`, `Data`, `Output`, and `AI\Ollama` scaffolding under ContentFactory. |
| Empty historical `HistoryProject` source/output/research/template folders | The historical handoff documents and archive remain. |
| First-party bytecode and pytest caches | Regenerable caches. |
| One duplicate ComfyUI smoke-test image | Its SHA-256 matched the retained verification image. |

Exact paths, sizes and deletion results are in
`.maintenance/cleanup-20261025/removal-results.json` (local audit files).

## What both projects now share

| Installation | Retained location | Change |
| --- | --- | --- |
| CPython 3.12.13 | `G:\ContentFactory\AI-Software-Company\.tools\python\cpython-3.12.13-windows-x86_64-none` | Both News voice environments now use this base. News Studio launches through `.venv-chatterbox`, including its VBS launcher. HistoryForge, the framework and ComfyUI already use this base. |
| FFmpeg / ffprobe 9.0.1 | `G:\ContentFactory\HistoryForge\.tools\ffmpeg` | News media generation, voice helpers and readiness checks import the shared path from `src/news/paths.py`. |
| Ollama | Existing Windows installation, `http://127.0.0.1:11434` | One existing service; no additional installation created. |

The user-profile Python installation on `C:` was left in place because it is
outside the requested folders and may support other applications. These project
launchers no longer need it. Keep the shared `G:` paths in place.

## Required installations retained

- **HistoryForge `.venv`**: the history application and media pipeline.
- **AI-Software-Company `.venv`**: the supporting framework and development tools.
- **ComfyUI `.venv` and SD1.5 model**: local artwork generation. Its package cache
  shares large files through hardlinks with the environment; the two directory
  sizes do not represent two independent copies. The offline cache remains.
- **News `.venv-chatterbox` and `Models/ChatterboxHindi`**: the approved News voice
  and News Studio dependencies.
- **News `.venv-parler` and `Models/IndicParler`**: the approved HistoryForge Aman
  narrator, referenced by HistoryForge's `config/voice.json`.

The voice environments have different pinned Torch, NumPy and speech-engine
dependencies. Combining their packages would break their approved configurations.
They share the base Python installation while retaining separate packages.

Original research, source documents, approved voice references, saved News data,
completed videos, the notebook, historical handoffs and relevant audit evidence
remain. **910 existing content files were checked against their pre-cleanup
SHA-256 hashes and were unchanged.**
The manifest is `.maintenance/cleanup-20261025/protected-files.json` (local audit files).
Original versions of changed News files are retained in the audit folder's `before` directory.

## Verification

| Check | Result |
| --- | --- |
| Framework regression suite | 313 passed, 1 optional test skipped. |
| HistoryForge regression suite | 118 passed, 4 optional encoder tests skipped; 16 subtests passed. |
| HistoryForge real motion-comic encoding | Passed subtitle, QA and repeat/resume checks using FFmpeg 9.0.1. |
| HistoryForge doctor | Ready; approved Aman assets and media tools validated. |
| HistoryForge live approved speech | Passed: 4.67 seconds of audio, natural end reached, shared Python 3.12.13. |
| News regression suite | 17 passed. |
| News readiness | All checks passed: packages, approved voice hashes/CUDA, Ollama models, FFmpeg filters, fonts and disk. |
| News live approved speech | Passed: 4.64 seconds of 24 kHz audio, natural end reached, shared Python 3.12.13. |
| News Studio HTTP | Main page, planner, JavaScript, health and bootstrap routes returned 200. Production jobs were unchanged. |
| News real encoding | Passed: 1080×1920 H.264/AAC video, English subtitle burn-in, decoding, audio tempo and cached rerun. |
| Optional local image stack | Start/status passed: Ollama Qwen3:8b, ComfyUI 0.36.0, SD1.5 checkpoint and CUDA device available. No new image was generated. |

Combined results are recorded in
`.maintenance/cleanup-20261025/functional-checks.json` (local audit files).
Temporary test environments, synthetic encoding inputs/outputs and the two short
speech samples were removed after verification; their measurements remain.

An initial News readiness attempt hit its voice-check timeout during concurrent
disk-intensive checks. A later complete run passed without changing its timeout
or weakening validation.

These checks exercise existing functionality. They do not claim that a new full
news bulletin or history episode was editorially reviewed. HistoryForge still
needs reviewed research and artwork as described in its guide; full topic-to-video
automation remains a separate unfinished feature. News's saved schedule remains
a planning feature, as documented in its ReadMe.

## Your testing steps

1. **HistoryForge:** open [its usage guide](../Reference/HISTORYFORGE.md). Run the doctor
   below, then follow the guide to render into a new output folder.
2. **News:** double-click `G:\News - Channel\Open News Studio.vbs`. Open the
   existing videos first, then create a new bulletin through the normal workflow.

```powershell
Set-Location -LiteralPath 'G:\ContentFactory\HistoryForge'
& '.\.venv\Scripts\python.exe' -B -m historyforge doctor --root .
```

For the optional local image-generation services, the exact command is:

```powershell
& '.\.venv\Scripts\python.exe' -B '.\scripts\local_runtime.py' start
```

Use `scripts\local_runtime.py`, with the directory separator and the underscore
inside the filename. See [the workspace guide](../../README.md) for the News terminal commands.
