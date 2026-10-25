# HistoryForge usage guide

**Fresh GitHub clone:** use [the post-clone instructions](../INSTRUCTIONS.md) for portable commands, updates and testing. The older local paths below describe the original PC.

New PC or Windows reset? Start with [the restore guide](../RESTORE.md) and run
`Setup.cmd` in the ContentFactory root. It installs missing dependencies and saves
this PC's paths; use `Start-HistoryForge.ps1` afterwards.

**New here? Start with the [simple walkthrough in README.md](README.md).**
This page is the detailed reference for additional options and troubleshooting.

Checked against this checkout on 2026-09-25. These commands are for **Windows PowerShell**.

HistoryForge turns reviewed bilingual research and prepared visuals into a local documentary with Hindi/Hinglish narration, English subtitles, and production QA. The accepted example is the approximately 60-second V6 film, **India Before Shivaji: The Deccan**.

## Contents

- [1. Fix the startup command](#1-fix-the-startup-command)
- [2. What currently works](#2-what-currently-works)
- [3. Project folders and dependencies](#3-project-folders-and-dependencies)
- [4. Installation and readiness](#4-installation-and-readiness)
- [5. Start and use the local AI services](#5-start-and-use-the-local-ai-services)
- [6. Watch or recreate the accepted example](#6-watch-or-recreate-the-accepted-example)
- [7. Other visual modes](#7-other-visual-modes)
- [8. Prepare a new episode](#8-prepare-a-new-episode)
- [9. Check, resume, and refresh a production](#9-check-resume-and-refresh-a-production)
- [10. Understand the output files](#10-understand-the-output-files)
- [11. Command reference](#11-command-reference)
- [12. Troubleshooting](#12-troubleshooting)
- [13. Tests and maintenance](#13-tests-and-maintenance)

## 1. Fix the startup command

Open **PowerShell** or a VS Code terminal using the PowerShell profile. Paste these two lines:

```powershell
Set-Location -LiteralPath 'G:\ContentFactory\HistoryForge'
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' start
```

There are two important path details:

1. The repository is `G:\ContentFactory\HistoryForge`. The parent folder `G:\ContentFactory` does not contain this project's `.venv` or startup script.
2. The script is **`scripts\local_runtime.py`**: `local_runtime.py` is one filename. `scripts/local\_runtime.py` incorrectly refers to a `local` folder containing `_runtime.py`.

The leading `&` runs the quoted executable path in PowerShell. The leading `.\` means “inside the current folder.” Virtual-environment activation is unnecessary when using its Python executable directly.

Alternatively, this command works from any current folder on this machine:

```powershell
& 'G:\ContentFactory\HistoryForge\.venv\Scripts\python.exe' 'G:\ContentFactory\HistoryForge\scripts\local_runtime.py' start
```

If PowerShell still says “not recognized,” check the paths before installing anything:

```powershell
Set-Location -LiteralPath 'G:\ContentFactory\HistoryForge'
Get-Location
Test-Path -LiteralPath '.\.venv\Scripts\python.exe'
Test-Path -LiteralPath '.\scripts\local_runtime.py'
& '.\.venv\Scripts\python.exe' --version
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' --help
```

Both `Test-Path` results should be `True`. The helper's supported commands are `start`, `status`, and `smoke`.

For **Command Prompt (`cmd.exe`)**, use this syntax instead:

```bat
cd /d G:\ContentFactory\HistoryForge
.venv\Scripts\python.exe scripts\local_runtime.py start
```

All remaining command blocks assume PowerShell with `HistoryForge` as the current folder. Paste commands without terminal prompt text such as `PS G:\...>`.

## 2. What currently works

| Task | Current behavior |
| --- | --- |
| Watch the accepted film | Open the retained V6 MP4 or review player. |
| Render a documentary | Supply a reviewed research pack and optionally an illustration manifest or storyboard. |
| Narration and captions | Local approved Aman speech, measured narration beats, burned-in English captions, and a selectable English subtitle track. |
| Motion comic | Animate existing illustrations with panels, camera movement, transitions, and atmospheric accents. |
| Articulated 2D animation | Render procedural characters and objects using nine supported action types. |
| Qwen storyboard planning | Ask the installed Ollama model to select supported actions for an already reviewed pack. |
| Local image generation check | Run a fixed Qwen-to-ComfyUI smoke workflow that creates one reference image. |
| Recovery and QA | Resume compatible runs and check media, timing, and tracked artifact hashes. |

**A single topic-to-finished-video command is not implemented yet.** The proposed `historyforge auto --topic ...` command in the [automation plan](instructions/AUTOMATION_PLAN.md) is a future interface. Starting the local services does not research a topic, write an entire episode, generate production-ready artwork manifests, or create a video.

The standalone image smoke test exists, but `produce` does not automatically call it. The accepted V6 artwork is already supplied in the repository. New-topic source gathering, script preparation, artwork selection, and editorial review still require separate work.

HistoryForge's operator interface is a CLI. ComfyUI provides a separate image-workflow browser interface.

## 3. Project folders and dependencies

```text
G:\ContentFactory\
  HistoryForge\                  Documentary project; run the commands here
    .venv\                       Python environment for HistoryForge
    .tools\                      FFmpeg, approved Aman references, and runtime logs
    assets\                      Retained reference artwork and manifests
    config\local-runtime.json    Installed text/image runtime configuration
    examples\                    Draft/reviewed packs and example storyboard
    historyforge\                Production CLI and implementation
    instructions\                Roadmap, setup details, and verification evidence
    Output\                      Production runs and the accepted review player
    scripts\local_runtime.py     Start/status/smoke helper
    scripts\setup_media.py       Media-tool and voice-asset setup
    Series\                      Preserved historical research; unverified input
    src\                         Legacy research and series APIs
    tests\                       Automated regression tests
    README.md                    Project overview
    USAGE.md                     This operator guide
  AI-Software-Company\           Required sibling Python project
  AI\ComfyUI\
    app\                         ComfyUI application
    .venv\                       Separate Python environment for image generation
    Models\checkpoints\          Local Stable Diffusion checkpoint
    output\                      ComfyUI-generated images
```

The sibling framework dependency is configured in `pyproject.toml`. Keep `HistoryForge` and `AI-Software-Company` beside one another when recreating the layout. The runtime helper also expects ComfyUI under `..\AI\ComfyUI`.

| Component | Purpose | When needed |
| --- | --- | --- |
| Python 3.12+ and HistoryForge `.venv` | Run the CLI | All project commands |
| `uv` | Install locked Python dependencies | Initial setup or environment repair |
| FFmpeg/FFprobe | Encode and inspect video | Production and media QA |
| Aman / Indic Parler-TTS, approved external Python and model paths in config/voice.json | Synthesize narration on the local GPU | New production |
| Pillow and Windows Arial | Draw graphics and text | Production |
| Ollama with `qwen3:8b` | Generate text/action plans | New model-generated storyboards and smoke tests |
| ComfyUI and SD1.5 checkpoint | Generate reference images | Image smoke test or separate image workflows |

Rendering supplied artwork or an existing storyboard does not require Ollama or ComfyUI to be running. The two Python environments serve different dependency sets; install HistoryForge's media extra in its own `.venv`.

## 4. Installation and readiness

### Existing installation on this machine

Check the existing environment first:

```powershell
Set-Location -LiteralPath 'G:\ContentFactory\HistoryForge'
& '.\.venv\Scripts\python.exe' -m historyforge doctor --root .
```

A working media installation returns JSON containing `"status": "ready"`. This checks the media asset checksums, required Python packages, and Windows Arial. It does not check Ollama or ComfyUI.

The doctor reports `"voice": "Aman"`. The approved reference is `.tools/voices/aman/Hindi_Aman_Voice_Sample.mp3`. `config/voice.json` reuses the installed News model/runtime; no duplicate model download is needed.

### New or missing HistoryForge environment

With Python 3.12+, `uv`, and the sibling framework repository available:

```powershell
Set-Location -LiteralPath 'G:\ContentFactory\HistoryForge'
uv --version
uv sync --extra media --frozen
& '.\.venv\Scripts\python.exe' '.\scripts\setup_media.py'
& '.\.venv\Scripts\python.exe' -m historyforge doctor --root .
```

`uv sync` installs the packages from `uv.lock` and creates the project environment if needed. The media setup downloads the pinned FFmpeg tools into `.tools` and checks their hashes. Aman uses the existing approved model and environment at the paths in `config/voice.json`; the setup script does not reinstall retired Kokoro models.

These commands do **not** install Ollama, download Qwen, or install ComfyUI. The already installed image stack and its pinned recreation procedure are documented in [LOCAL_RUNTIME.md](instructions/LOCAL_RUNTIME.md). Its SD1.5 checkpoint alone is about 4.27 GB; it is separate from the media setup.

After installation, rendering the supplied example uses local assets. Initial package/model installation needs internet access or a suitable populated local cache.

## 5. Start and use the local AI services

### Start

```powershell
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' start
```

This reuses responding services or launches hidden background processes. It then checks the configured Qwen model, ComfyUI version, and checkpoint availability.

| Service | Address | Configured model/release |
| --- | --- | --- |
| Ollama | `http://127.0.0.1:11434` | `qwen3:8b` |
| ComfyUI | `http://127.0.0.1:8188` | ComfyUI `0.36.0`, `v1-5-pruned-emaonly.safetensors` |

Successful output contains `ollama` and `comfyui` JSON objects, including the model, checkpoint, and device information. It does not use the doctor's `"status": "ready"` format.

The helper can be quiet during startup. It waits up to ten minutes for **each newly launched service**. First imports of GPU libraries can take several minutes. It does not automatically open a browser.

To open ComfyUI yourself:

```powershell
Start-Process 'http://127.0.0.1:8188/'
```

### Check running services

```powershell
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' status
```

`status` only checks; it does not start services. A connection error means a required endpoint is unavailable. Run `start` first.

### Generate one smoke-test image

This optional command actually runs the models and creates new output:

```powershell
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' smoke
```

It starts/checks the services, asks Qwen for a fixed Deccan landscape prompt, unloads Qwen, and submits a fixed workflow to ComfyUI. The result is a 768 x 432 reference PNG, not an MP4. There is no `--topic` argument for this helper.

The printed output directory is `.tools\local-runtime\smoke-<timestamp>\`. It contains `qwen.json`, `workflow.json`, `job.json`, `history.json`, `reference.png`, and `result.json`. ComfyUI also saves its image under its own output directory.

The setup test on 2026-09-20 measured about 35 seconds for Qwen and 273 seconds for the first image, including model loading. These are recorded observations, not guaranteed runtimes. The 6 GiB GTX 1660 Ti configuration runs text and image models sequentially. The helper refuses a busy ComfyUI queue.

The smoke image is smaller than production illustration requirements and is not automatically linked into an episode. Scene relevance and image quality need review.

### Logs, restarts, and stopping

```powershell
Get-Content -LiteralPath '.\.tools\local-runtime\comfyui.log' -Tail 50
```

`ollama.log` is also present if this helper launched Ollama; an already running external Ollama process may have no helper-owned log. Log and PID files live in `.tools\local-runtime`.

Run `start` again after rebooting. It does not install a Windows service or scheduled task. There is no `stop` or `restart` subcommand. To stop a helper-launched process, identify its PID from the corresponding `.pid` file and confirm that process's command line in Task Manager before ending it; PID files can be stale. Exit Ollama through its tray application if it is managed there. Closing this PowerShell window should not be treated as a service stop operation.

## 6. Watch or recreate the accepted example

### Watch the retained V6

```powershell
Start-Process '.\Output\run_deccan_motion_comic_v6\documentary.mp4'
Start-Process '.\Output\review_motion_comic_v6\index.html'
```

The accepted film is approximately 59.90 seconds long. The complete production run and player are retained; older rendered versions were removed after acceptance.

### Render your own copy

Run the following as one line after `doctor` reports ready:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge produce --root . --pack examples/deccan-offline-2d-reviewed.json --visuals assets/deccan-illustrated-v2/manifest-motion-comic-v5.json --visual-style motion-comic --voice Aman --speed 1.0 --pause-style compact --name my_motion_comic
```

This creates `Output\run_my_motion_comic\documentary.mp4` and its supporting artifacts. Choose another `--name` if that directory already exists, or follow the resume instructions below.

The manifest's `v5` name is intentional: V6 retains the accepted V5 artwork and appearance while using shorter narration pauses. The `deccan-illustrated-v2` asset folder likewise contains artwork still needed by the current film.

| Setting | Current narration choice | CLI default if omitted |
| --- | --- | --- |
| Voice | `--voice Aman` | `Aman` |
| Narration speed | `--speed 1.0` (approved natural pace) | `1.0` |
| Pause profile | `--pause-style compact` | `standard` |
| Visual treatment | `--visual-style motion-comic` with `--visuals` | `illustrated`; title cards when no visuals/storyboard are supplied |

Aman keeps natural sentence/clause pauses without inserted gaps, trimming or time stretching. The legacy standard/compact option is retained for compatibility; both use the approved natural Aman pacing. Captions and animation follow measured narration beats. New Aman productions have new timings; the accepted V6 media keeps its original Kokoro audio.

## 7. Other visual modes

Choose one of these routes for a production.

### Illustrated scenes

Use the supplied image manifest with `--visual-style illustrated` for the earlier image/diagram treatment:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge produce --root . --pack examples/deccan-offline-2d-reviewed.json --visuals assets/deccan-illustrated-v2/manifest-motion-comic-v5.json --visual-style illustrated --voice Aman --speed 1.0 --pause-style compact --name my_illustrated_episode
```

### Procedural articulated 2D scenes

Use the editorially checked storyboard without generating any reference images:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge produce --root . --pack examples/deccan-offline-2d-reviewed.json --storyboard examples/deccan-offline-2d-storyboard-reviewed.json --voice Aman --speed 1.0 --pause-style compact --name my_2d_episode
```

To create a fresh storyboard draft using the installed Ollama model:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge storyboard --pack examples/deccan-offline-2d-reviewed.json --model qwen3:8b --output my-storyboard.json
```

Ollama must be running. The command saves both `my-storyboard.json` and `my-storyboard.model.json`, which retains the model interaction. Existing output/evidence files are not overwritten. Inspect the action choices before supplying the new file to `produce --storyboard my-storyboard.json`.

Supported actions are `walk_landscape`, `plateau_reveal`, `five_courts`, `court_life`, `travel_exchange`, `exchange_goods`, `workshop`, `paint_art`, and `build_arch`. A storyboard selects existing procedural actions; it cannot invent new animation behaviors. Some scenes and labels are specific to the Deccan example.

### Title cards

Omit both `--visuals` and `--storyboard` for the original title-card renderer:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge produce --root . --pack examples/deccan-offline-2d-reviewed.json --voice Aman --speed 1.0 --pause-style compact --name my_title_card_episode
```

Do not supply both `--visuals` and `--storyboard`. `motion-comic` requires `--visuals`.

## 8. Prepare a new episode

### Step 1: Create and edit a draft pack

Start from `examples/deccan-draft.json` for the basic schema, or inspect `examples/deccan-offline-2d-reviewed.json` for the current beat/pronunciation structure. Create a new working file such as `my-topic-draft.json`, preserving the examples and historical `Series` research.

Edit JSON in a UTF-8-aware editor to preserve Hindi text. A new topic needs actual sources and newly authored narration; renaming the sample title is insufficient.

| Field | Required content |
| --- | --- |
| `version` | `1` |
| `title`, `series` | Episode and series names |
| `language` | `hi` or `hi-en`; use `hi-en` for Hinglish |
| `subtitle_language` | `en` |
| `sources` | 1–30 sources with unique `id`, `title`, HTTPS `url`, `accessed` date, `locator`, and `notes` |
| `claims` | 1–40 scene claims with unique `id`, `title`, `classification`, `source_ids`, `hi`, `en`, and `visual_prompt` |
| `pronunciations` | Optional English-word/phrase to Devanagari spelling map |
| `phonemes` | Optional reviewed overrides keyed to entries in `pronunciations` |

For each claim:

- Use `established`, `disputed`, or `legend` as the classification.
- Put the Hindi/Hinglish narration in `hi` and its English translation in `en`.
- Include Devanagari narration. Each `hi-en` scene must also contain Latin-script English text.
- Reference existing source IDs and record the specific passage/page in each source's `locator`.
- Optionally add 1–8 `beats`, each containing `hi`, `en`, and `label`. Joining the beat `hi` values with a single space must exactly equal the scene's `hi`; the same rule applies to `en`.
- If pronunciation mappings are supplied, cover the English words in narration. Check pronunciation by listening after rendering.

### Step 2: Validate the draft

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge validate --pack my-topic-draft.json --draft
```

Draft validation checks structure without requiring an approval record. It does not fetch the publications or establish that claims and translations are correct.

### Step 3: Review the sources and record approval

Read the actual sources, check the claim wording, translation, uncertainty, and pronunciation data. Then record the review using your real name and specific notes:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge review --pack my-topic-draft.json --output my-topic-reviewed.json --reviewer 'Your name' --notes 'Replace this with the sources, passages, translations, and pronunciation choices you actually checked.'
& '.\.venv\Scripts\python.exe' -m historyforge validate --pack my-topic-reviewed.json
```

The `review` command records your attestation and binds it to a content digest. It does not perform the human review for you. Use a new output filename when repeating review. Changes to the pack's content invalidate its approval.

### Step 4: Inspect the compiled script

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge script --pack my-topic-reviewed.json --output my-topic-script.json
```

This compiles narration already written in the pack; it does not ask a model to write new narration. Its `research_digest` can be used when preparing a matching visual manifest or storyboard.

### Step 5: Prepare visuals and render

For a first new-topic run, the title-card route avoids preparing an illustration manifest:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge produce --root . --pack my-topic-reviewed.json --voice Aman --speed 1.0 --pause-style compact --name my_topic_episode
```

For illustrated/comic production, prepare a manifest using the supplied manifest as a schema reference. Include `version: 1`, the reviewed pack's `research_digest`, attribution, and one scene entry per claim with its `id`, project-relative `image` path, actual SHA-256, and supported `animation` type (`landscape`, `locations`, `connections`, or `crafts`).

Images must be **at least 1280 x 720 and at most 20 megapixels**. Compute a file's hash with:

```powershell
Get-FileHash -LiteralPath '.\assets\my-topic\scene-01.png' -Algorithm SHA256
```

Store the digest as lowercase hexadecimal in the manifest. The 768 x 432 smoke image does not meet the production size check. A new topic also needs appropriate layouts/labels: the existing diagram and comic renderers contain Deccan-specific content, so swapping images alone is insufficient for a general new-topic comic.

### Step 6: Inspect the result

Run media QA, watch the whole video, listen to pronunciation and pacing, and inspect captions, credits, sources, and historical interpretation. Automated QA does not establish historical accuracy or editorial acceptance. External publishing is a separate action.

## 9. Check, resume, and refresh a production

### Inspect saved state

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge status --output Output/run_my_motion_comic
```

This reads `production.json`; it is not a live progress monitor. It is separate from `scripts\local_runtime.py status`, which checks AI services.

### Run media QA

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge qa --root . --output Output/run_my_motion_comic
```

Inspect the returned JSON and `qa.json` for failures. QA checks media and recorded artifacts; it does not listen like an editor or verify source truth.

### Resume with the original inputs

Repeat the original production command and append `--resume`:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge produce --root . --pack examples/deccan-offline-2d-reviewed.json --visuals assets/deccan-illustrated-v2/manifest-motion-comic-v5.json --visual-style motion-comic --voice Aman --speed 1.0 --pause-style compact --name my_motion_comic --resume
```

Resume verifies research identity, settings, and tracked file hashes. Completed speech can be reused; an interrupted speech stage is rebuilt. A completed compatible run returns its saved QA result without re-rendering.

Keep the same pack, voice, speed, pause style, visual style, and manifest/storyboard. Use a new run name when changing those inputs. Run names contain 1–64 ASCII letters, numbers, underscores, or hyphens, must start with a letter or number, and are lowercased in `Output\run_<name>`.

### Refresh graphics after a renderer change

Add `--refresh-video` to the full resume command:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge produce --root . --pack examples/deccan-offline-2d-reviewed.json --visuals assets/deccan-illustrated-v2/manifest-motion-comic-v5.json --visual-style motion-comic --voice Aman --speed 1.0 --pause-style compact --name my_motion_comic --resume --refresh-video
```

This rebuilds graphics, captions, and encoding while retaining verified speech. It requires an owned existing output and does not bypass mismatched inputs or externally edited artifact checks. Use your own run when experimenting with renderer changes.

## 10. Understand the output files

Each production creates `Output\run_<name>\`.

| File | Purpose |
| --- | --- |
| `documentary.mp4` | Finished film with burned-in and selectable English subtitles |
| `narration.wav` | Combined narration audio |
| `subtitles.srt` | English subtitle sidecar |
| `SCRIPT.md`, `script.json` | Readable and structured compiled script |
| `Knowledge_Base.md`, `research.json` | Claim/source record and reviewed input |
| `image-prompts.json` | Prepared visual prompts; this file does not generate images |
| `CREDITS.md` | Credits and attribution |
| `timing.json`, `speech-timing.json` | Measured scene/beat timing and speech details |
| `production.json` | Saved state, run identity, settings, and artifact hashes |
| `qa.json` | Automated verification report |
| `visuals.json` or `storyboard.json` | Selected visual input, when applicable |
| `scene-*`, `reference-*`, `silent-video.mp4`, logs | Intermediate media and troubleshooting evidence, depending on renderer |

Keep the complete accepted run. Deleting intermediate files can break QA and resume even if the MP4 still plays. `produce` does not automatically create the separate HTML review player shown with the accepted sample.

## 11. Command reference

Every production CLI command begins with `& '.\.venv\Scripts\python.exe' -m historyforge`.

| Command | Main arguments | Use |
| --- | --- | --- |
| `doctor` | `--root .` | Check installed media dependencies |
| `validate` | `--pack FILE [--draft]` | Validate schema and, unless draft, current review |
| `review` | `--pack FILE --output FILE --reviewer NAME --notes TEXT` | Record a completed human review |
| `script` | `--pack FILE --output FILE` | Compile a reviewed pack into a script |
| `storyboard` | `--pack FILE --output FILE [--model qwen3:8b]` | Draft supported 2D action choices through Ollama |
| `produce` | `--root . --pack FILE --name NAME` plus options below | Generate the documentary and artifacts |
| `status` | `--output DIRECTORY` | Read a production's saved state |
| `qa` | `--root . --output DIRECTORY` | Check an existing production |

`produce` options: `--voice Aman` (default), `--speed 1.0` for Aman, `--pause-style standard|compact`, `--visuals FILE`, `--visual-style illustrated|motion-comic`, `--storyboard FILE`, `--resume`, and `--refresh-video`.

Show the exact installed arguments:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge --help
& '.\.venv\Scripts\python.exe' -m historyforge produce --help
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' --help
```

Pack and general output paths are relative to the current folder. Production illustration/storyboard paths are resolved within `--root`. Working from the repository root keeps these aligned. If running production from another folder, use absolute paths for the executable, `--root`, and pack, while keeping visual references relative to the project root.

## 12. Troubleshooting

| Error or symptom | Check and remedy |
| --- | --- |
| `.venv\Scripts\python.exe` is “not recognized” | Run from `G:\ContentFactory\HistoryForge`, use the PowerShell command in section 1, and check the executable with `Test-Path`. If missing, run the environment setup. |
| Python “can't open file” / `_runtime.py` missing | Use `scripts\local_runtime.py` as one filename. There is no `scripts\local\_runtime.py`. |
| `start` is an invalid HistoryForge command | Use `scripts\local_runtime.py start`; `python -m historyforge start` is not supported. |
| `unrecognized arguments` | Check the specific command's `--help`. Copy a complete command on one line; do not include Markdown backticks or shell prompt text. |
| `Activate.ps1` is blocked | Activation is unnecessary. Call `& '.\.venv\Scripts\python.exe' ...` directly. |
| `No module named historyforge`, `ai_software_company`, or missing media imports | Use this project's Python and run `uv sync --extra media --frozen` with the sibling repository present. |
| `uv` is not recognized | Use the installed executable at `C:\Users\Leroy Dmonte\.local\bin\uv.exe` on this machine, or correct the terminal PATH. For example, `& "$env:USERPROFILE\.local\bin\uv.exe" sync --extra media --frozen`. |
| Media assets missing or changed | Inspect the reported file and run `scripts\setup_media.py` for missing assets. Existing files with mismatched checksums are refused, not silently replaced. Preserve/diagnose a suspect file before restoring it. |
| `Ollama is not installed or its executable cannot be located` | The helper searches PATH, then `%LOCALAPPDATA%\Programs\Ollama\ollama.exe`. Check the existing installation/location. |
| `Required Ollama model qwen3:8b is missing` | Inspect the installed model list using the Ollama executable; the helper never downloads models. Restore/provision the configured model before retrying. |
| `ComfyUI installation missing` | Check `..\AI\ComfyUI\.venv\Scripts\python.exe` and `..\AI\ComfyUI\app\main.py`; use the pinned runtime setup document. |
| Connection refused / `WinError 10061` | A required service is down. Run the runtime helper's `start`, then check logs if it fails. |
| Start appears to hang | GPU initialization can take minutes. Inspect the log tail from another terminal. After a reported timeout, check `status` before launching another process; initialization may still be underway. |
| Port 8188 contains a different ComfyUI version | Check the running app and configured release. Resolve the port conflict; do not weaken the version check merely to suppress it. |
| Configured image checkpoint missing | Check the file under `..\AI\ComfyUI\Models\checkpoints` and `config\local-runtime.json`. Startup checks discoverability, not a new full checkpoint hash verification. |
| ComfyUI busy / GPU memory error | Let existing image work finish and avoid competing GPU workloads. The helper's installed low-VRAM/FP32/CPU-VAE settings are intentional for this GPU. |
| Review missing or stale | Review the exact edited pack and write a new reviewed file. Do not copy an old digest onto changed content. |
| Beat text must exactly match | Join all beat `hi` strings with one space and compare with scene `hi`; repeat for `en`. Fix punctuation and whitespace before re-reviewing. |
| Output already exists | Pick a new `--name`, or resume the same inputs with the complete original command plus `--resume`. |
| Research/settings changed or output externally edited | Use a new name with valid reviewed inputs. Resume deliberately refuses incompatible or altered artifacts. |
| Illustration checksum/dimensions mismatch | Check the actual image, lowercase SHA-256, reviewed research digest, and minimum 1280 x 720 size. |
| Video has unexpected voice, pace, or visual style | Use `Aman`, `1.0`, and the intended visual style with a new output name. Existing completed Kokoro runs must be resumed with their original recorded voice/speed/options. |

For a failure, retain the command, full error, relevant log tail, and output directory. A startup path error occurs before the application runs and does not establish that the models or installation are broken.

## 13. Tests and maintenance

Run the default regression suite from the repository root:

```powershell
& '.\.venv\Scripts\python.exe' -m pytest -q -p no:cacheprovider
```

Default tests do not need internet or running AI models. Optional real-media integration is enabled separately:

```powershell
$env:HISTORYFORGE_MEDIA_TEST = '1'
try {
    & '.\.venv\Scripts\python.exe' -m pytest tests/test_production.py -m media -q -p no:cacheprovider
} finally {
    Remove-Item Env:HISTORYFORGE_MEDIA_TEST
}
```

The media test uses labelled synthetic audio with real FFmpeg; the accepted film uses actual Kokoro narration. The retained V6 verification workflow is:

```powershell
& '.\.venv\Scripts\python.exe' '.\scripts\verify_compact_pauses.py' --resume
```

That verifier is a maintenance workflow and may create test fixtures. See [compact-pause evidence](instructions/evidence/compact-pauses-v6/README.md) and [cleanup evidence](instructions/evidence/cleanup-v6/README.md) before removing generated files. Older verification scripts describe historical outputs that were deliberately deleted.

Preserve the complete V6 run/player, required assets/models/tools, offline dependencies, source research, and audit evidence. For implementation status, use the [roadmap](instructions/ROADMAP.md); for remaining topic-to-video work, use the [automation plan](instructions/AUTOMATION_PLAN.md).

### Verification of this guide

On 2026-09-25, the corrected `start` command and a subsequent runtime `status` both succeeded with Qwen3:8b, ComfyUI 0.36.0, the configured SD1.5 checkpoint, and the GTX 1660 Ti. Python reported 3.12.13; `doctor` returned `ready`; the included reviewed pack validated with four claims; and the retained V6 production state reported `complete` with the settings documented above. CLI help matched the listed commands. All 12 existing local-runtime unit tests passed. Across this guide, the README, and the runtime instructions, 39 PowerShell blocks parsed without syntax errors and 18 local links resolved; the contents anchors also matched. This documentation check did not rerun image inference, video production, or the full media verification workflow.


## Approved Aman narrator (2026-09-26)

The user approved Aman, consistent moderate pace, modern Hindi throughout, and commas at meaningful clause boundaries. RBI uses the approved spoken spelling from `.tools/voices/aman/Approval.json`. Preserve reviewed script meaning and existing Devanagari pronunciation spellings; Kokoro IPA overrides do not apply to Parler. New complete narration still needs listening review.

The model and isolated Python are reused from `G:\News - Channel`; their exact paths and runtime versions are in `config/voice.json`. No network inference or download occurs. If that installation moves, update the explicit paths and rerun doctor. Old Piper/Kokoro model assets are retired; their names remain in the CLI only to resume already-completed runs with unchanged settings. Existing narration and videos are retained. The fresh-setup helper installs FFmpeg and does not reinstall old voices.

## Shared installations after the 2026-10-25 cleanup

Both projects now use the managed CPython 3.12.13 under `AI-Software-Company/.tools/python` and the FFmpeg 9.0.1 binaries already installed in `HistoryForge/.tools/ffmpeg`. News Studio launches through `.venv-chatterbox`; its environment and HistoryForge's `.venv-parler` voice environment both point to that shared Python base. Their approved model packages remain separate because their pinned versions differ. Keep these locations in place. See the [workspace guide](../README.md) and [cleanup report](../CLEANUP_REPORT.md).
