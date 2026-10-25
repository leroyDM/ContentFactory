# Restore on a new Windows PC

## One shared voice installation

ContentFactory and News Channel now both use **the News Channel-approved Aman
Chatterbox Hindi voice**, with identical model files, seed and synthesis settings.
HistoryForge keeps its natural 1.0 pace and measured scene timings; News retains
its existing video delivery settings. Indic Parler is retired.

On this PC, both `.runtime.json` files point to:

- Voice Python: `G:\News - Channel\.venv-chatterbox\Scripts\python.exe`
- Voice model: `G:\News - Channel\Models\ChatterboxHindi`
- Shared adapter: `G:\ContentFactoryRuntime\voices\aman\<version hash>\voice_engine.py`
- The existing approved News reference WAV, whose hash is verified before synthesis.

On another PC, run `Setup.cmd` in each clone, **one at a time**, selecting the same
Main/Current drive choice (or the same `-InstallRoot`). The first setup installs
missing shared components; the second reuses them through
`<install-root>\runtime-components.json`, even if you renamed the clone folders.
Either repository can install its own required components without the other clone.
New installations put the voice environment under `envs/chatterbox` and weights
under `models/ChatterboxHindi` inside that shared install root.

Update both repositories with `git pull --ff-only`, then rerun each `Setup.cmd`.
Close and reopen Studio after updating. Do not delete or move the shared locations
while either project uses them. Run one GPU generation job at a time on this 6 GB GPU.

Existing videos, scripts, research, voice approvals and cached News audio are
preserved. For new HistoryForge narration, use a **new output name**: old Parler
runs retain their original voice identity and cannot be resumed with Chatterbox.
Small reference/installer files bundled in each repository let either clone
restore independently; multi-gigabyte models and installed packages are kept once.

**After cloning:** follow [INSTRUCTIONS.md](INSTRUCTIONS.md) for setup, content creation, updates and the other-PC test checklist.

This repository contains the applications, their required small voice/art assets,
configuration templates and setup instructions. Python, virtual environments,
FFmpeg, Ollama, ComfyUI and model weights are downloaded separately.

## Start from scratch

1. Install Git for Windows, then clone this repository. You can choose any folder
   name or drive. The News repository can be cloned independently.
2. Open the cloned folder and double-click **Setup.cmd**.
3. Read the detected Windows, RAM and GPU details.
4. Choose **hardware rules** (default: no AI tokens) or the optional **local AI
   advisor**. The advisor requires an already installed local model; setup falls
   back to rules if none is available. It never calls a paid/cloud model.
5. Choose **Main drive** or **Current drive** for missing dependencies. Main means
   the drive where Windows is installed; Current means the clone's drive. Both
   repositories choose the same shared runtime folder on the same drive.
6. On supported high-memory PCs, choose the current models or the larger supported
   visual model when prompted. Review the choices, then confirm installation.
7. Let setup finish. Rerun the same command after interruption: verified complete
   downloads and matching package versions are reused.

Existing compatible installations are reused where they are. The drive choice
applies to **missing** dependencies; it does not move existing installations.
Run both repositories' setup scripts using the same choice to share Python,
FFmpeg and Ollama. Separate approved voice package environments are intentional.

```powershell
git clone https://github.com/leroyDM/ContentFactory.git
Set-Location ContentFactory
powershell -NoProfile -ExecutionPolicy Bypass -File .\Check-System.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1
```

The execution-policy option applies to that command only. Setup does not change
Windows' permanent execution policy or install a display driver.

## Start after setup

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 doctor --root .
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-LocalAI.ps1
```

Then use [HistoryForge's guide](HistoryForge/USAGE.md). The launcher accepts the
same arguments as `python -m historyforge` and runs in the HistoryForge folder.
HistoryForge still needs reviewed research and artwork; installing models does
not implement a complete topic-to-video coordinator.

## Hardware and model choices

| Profile | Setup behavior |
| --- | --- |
| Core | Installs the application and media tools. It does **not** claim that new narration or AI production can run. |
| Standard | Approximately 16 GB RAM, supported NVIDIA GPU with 6 GB+ VRAM: preserves the approved Aman voice and uses SD1.5 for local illustrations. |
| High | Approximately 32 GB RAM and supported NVIDIA GPU with 12 GB+ VRAM: optionally uses SDXL illustrations, with the same approved narrator. |

This kit supports Windows 10 build 19041+ / Windows 11 on x64. The conservative
GPU catalogue covers CUDA compute capability 7.5 through 9.0 and driver 570.65+.
An untested newer GPU is reported as unsupported by these pinned speech runtimes;
setup will not assume that more VRAM makes an incompatible CUDA wheel work.
AMD/Intel GPUs and Windows ARM do not have a validated full-production profile.
Allow about 45 GiB free for a fresh full installation, including installation and
download headroom, plus space for your content. High visuals need additional
working memory; the minimum figures are selection rules, not speed guarantees.

As requested, setup preserves voice quality on lower-end PCs instead of silently
substituting CPU speech or a smaller narrator. It identifies the hardware gap.
More expensive models are not automatically better: the supported high option is
an **illustration** model for the existing video pipeline. It is not a new
text-to-video engine, and there is no unreviewed replacement audio engine in this
release. The installer states this before the choice. New audio/video engines need
their own integration and listening/visual validation before entering the catalogue.

## Check, repeat and select a location

```powershell
# Hardware report only; Python is not required and nothing is downloaded.
powershell -NoProfile -ExecutionPolicy Bypass -File .\Check-System.ps1

# Dependency inventory only. Existing models are checked by presence/size.
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1 -Check

# Also hash-check existing large model files; this takes longer.
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1 -Check -Verify

# Explicit choices for an unattended restore.
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1 -InstallDrive Current -Profile Standard -Selection Rules -Yes

# Optional custom location, useful when the drive root is not writable.
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1 -InstallRoot 'D:\Apps\ContentFactoryRuntime'
```

`.setup/dependency-status.json` lists each dependency, chosen location, versions
still missing and the audit result. `.runtime.json` stores this PC's actual paths.
Both files are ignored by Git. Keep `.runtime.json` on this PC; on a new PC,
rerun setup instead of copying old environments or machine paths.

Rules use zero AI tokens. The optional advisor receives a short hardware summary,
has a 64-token output limit, can select only from compatible catalogue entries,
and caches its choice by hardware/catalogue signature. It never supplies commands,
URLs, code or permission to publish. No AI call is made when only one profile fits.

Downloads use pinned revisions and SHA-256 checks. If a required upstream file
has an unreliable revision endpoint, setup can try the same official repository's
raw/default-branch endpoint, but accepts it only if the original pinned hash matches.
If a required upstream file
becomes unavailable, setup stops and identifies the failure rather than silently
using a different model. If Hugging Face requires access acceptance, accept its
terms and set `HF_TOKEN` locally in your terminal; never put it in a file committed
to Git or paste it into chat. Existing saved content is not overwritten by setup.

## What GitHub will and will not restore

GitHub restores code, source research/examples, required small project-owned
voice references, artwork, templates and setup manifests. It does not restore
downloaded dependencies, generated videos, private News datasets, posting packs,
local settings, credentials or your output history. Back up those separately
before resetting the PC. Dependency downloads also require internet access.

The current workspace contains nested development repositories. Use
`Export-GitHub.ps1 -Destination '<new empty path>'` to create a source-only copy
with their files flattened into one ContentFactory repository. The exporter
leaves the original repositories intact, rejects likely credentials and large
unexpected binaries, and writes `SOURCE_MANIFEST.json`. Future clones from
GitHub are normal single repositories and can use ordinary Git commits/pushes.

See [DEPENDENCIES.md](DEPENDENCIES.md) for exact version-file locations and sources.
