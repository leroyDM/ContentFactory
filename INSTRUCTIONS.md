# ContentFactory: instructions after cloning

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

For Windows users. Updated 25 October 2026.

This is the starting guide for a **new GitHub clone**, including another PC.
Commands below run from the folder containing this file and `Setup.cmd`.
You do not need a `G:` drive, an old virtual environment, or files from the old PC
to produce the supplied demonstration. Your old completed videos are a separate backup.

## 1. What this project does

HistoryForge makes a documentary from research you have checked, Hindi/Hinglish
narration text, an English translation, and prepared visuals. It generates local
Aman narration, synchronizes subtitles, renders the video and checks the media.

The workflow is:

**Choose a topic → gather sources → write a research pack → review it → prepare
visuals → generate narration and video → watch and approve the result.**

It does not yet turn an arbitrary topic into a fully researched finished episode
in one command. Starting the AI services does not create an episode.
The `AI-Software-Company` folder is supporting software; keep it in the clone.
News Studio is a separate repository with its own instructions.

## 2. Clone once, or open the clone you already have

If already cloned, skip to section 3. Otherwise:

1. Install [Git for Windows](https://git-scm.com/install/windows), then open a new PowerShell window.
2. In File Explorer, create/open the parent folder where you want the projects.
   Any writable local drive is acceptable, for example `D:\Projects` if that drive exists.
3. Click Explorer's address bar, type `powershell`, and press Enter.
4. Run:

```powershell
git clone https://github.com/leroyDM/ContentFactory.git
Set-Location -LiteralPath '.\ContentFactory'
```

This repository is private. Complete GitHub's browser sign-in as `leroyDM` or
an account granted repository access. A Windows login alone does not grant access.
Do not put passwords or access tokens into the clone URL.

If you used Download ZIP, you can install the application, but `git pull` will
not work there. Use a Git clone for the update workflow in section 9.

Check that you are in the right folder:

```powershell
Get-Location
Test-Path .\Setup.cmd
Test-Path .\HistoryForge
```

Both checks should say `True`. Paste commands without the surrounding Markdown
fences or a `PS C:\...>` prompt. All remaining terminal examples use PowerShell.

## 3. Check the PC and install missing dependencies

For a hardware report without downloads:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Check-System.ps1
```

Then double-click **Setup.cmd** in Explorer, or run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1
```

The execution-policy setting applies only to this command. You normally do not
need an administrator terminal when installing into a folder you own.

Answer the installer prompts:

| Prompt | What to choose |
| --- | --- |
| Hardware rules or local AI advisor | Choose **1: Hardware rules** for the first test. This selection uses zero AI tokens. The optional advisor uses an already installed local model and falls back to rules if unavailable. |
| Larger visual model, on eligible PCs | Start with the current pipeline. Choose SDXL only if you want to test the larger illustration model. The approved narrator stays the same. |
| Main or Current drive | **Main** means the Windows drive. **Current** means the drive containing this clone. The choice controls missing dependencies; existing compatible installations are reused where they are. |
| Install using this plan? | Review the hardware/profile and destination, then enter `y` to proceed. |

"Without AI" here means **without AI advice for setup selection**. The
documentary workflow still uses its local speech model; it does not become a
model-free video editor. There are no paid/cloud AI calls in this installer.

For both projects to share dependencies, choose Main for both under the same
Windows account, or put both clones on the same drive and choose Current for both.
Current on two different drives selects two different runtime folders.
For an exact shared location, use the same command in each project's root:

```powershell
# Example only: choose a real writable drive/folder on your PC.
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1 -InstallRoot 'D:\ContentFactoryRuntime'
```

Setup downloads Python, packages, tools and selected model files as needed.
Large model downloads and checksum checks can take a long time. Keep the PC
awake and connected to power. Let setup finish; the double-click window pauses
at the end so you can read the result. An interrupted download is not activated;
rerun setup to reuse completed verified files.

### What the hardware profile means

| Profile | What you can expect |
| --- | --- |
| Core | Application/media tools. New narration and AI production are unavailable; this is not a full-production pass. |
| Standard | Approximately 16 GB RAM and a supported NVIDIA GPU with 6 GB+ VRAM. Approved Aman voice and SD1.5 illustration tools. |
| High | Approximately 32 GB RAM and a supported NVIDIA GPU with 12 GB+ VRAM. Optional SDXL illustrations with the same narrator. |

The current kit targets Windows 10 build 19041+ or Windows 11 on x64.
Its conservative GPU rules require compute capability 7.5–9.0 and NVIDIA driver
570.65+. Some newer GPUs are outside this tested catalogue despite having more
memory. AMD/Intel GPUs do not have a supported full-generation profile here.
Setup does not install display drivers or substitute lower-quality CPU speech.
Allow roughly 45 GiB for a fresh full installation, plus content/output space.
These are selection rules, not render-speed guarantees.

## 4. Confirm installation before making a video

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1 -Check
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 doctor --root .
```

For a full profile, setup should report components as ready/present rather than
missing, and the doctor should return `"status": "ready"`. A Core installation
can pass its limited setup checks while the narration doctor reports missing
voice capabilities. Do not count that as a successful full-video test.

The installer writes `.runtime.json` with this PC's paths and
`.setup/dependency-status.json` with its inventory. Keep these local.
The Python environment can be outside the clone: **a missing local `.venv` does
not by itself mean installation failed**. Use the root launchers below.

## 5. Make your first video using the supplied content

Use the supplied Deccan example first. It includes a reviewed research pack and
matching artwork; no new research or image generation is needed for this test.
The old PC's completed V6 MP4 is not in GitHub. You will render a new Aman version.

From the ContentFactory root, paste this as one line:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 produce --root . --pack examples/deccan-offline-2d-reviewed.json --visuals assets/deccan-illustrated-v2/manifest-motion-comic-v5.json --visual-style motion-comic --voice Aman --speed 1.0 --pause-style compact --name first_pc_test
```

The launcher runs inside `HistoryForge`, so `--pack`, `--visuals` and `--root .`
refer to that subfolder. You stay in the ContentFactory root for these commands.
Allow narration and encoding to finish. The first model load can be slow.
Do not run News generation or the image smoke test at the same time on a 6 GB GPU.

Watch and check the result:

```powershell
Start-Process '.\HistoryForge\Output\run_first_pc_test\documentary.mp4'
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 qa --root . --output Output/run_first_pc_test
```

Listen for complete speech, check pronunciation, read the English captions and
watch the full video. Automated QA checks media consistency, not historical truth
or human listening approval. New Aman timing can differ from the older V6 film.

For another independent test use a new name, for example `second_pc_test`.
To continue the same interrupted run, repeat its **identical** production command
with `--resume` added at the end. Changed research, assets or voice settings need a
new run name. Keep the entire run folder; deleting intermediate files can break resume.

## 6. Where your own stories come from and how they connect

You supply the research. Use sources with identifiable authors/publishers, dates
and page/section references. Check important claims against reliable material;
record disputed accounts as disputed. The existing `HistoryForge/Series` research
is preserved background material, not automatically verified evidence.

1. Copy `HistoryForge/examples/deccan-draft.json` to a **new** working file, such
   as `HistoryForge/my-topic-draft.json`. Preserve the original example.
2. Edit the topic, sources and claims. Each source has a unique ID, HTTPS URL,
   access date and a locator for the passage used. Each claim references source IDs.
3. Write the Hindi/Hinglish narration in `hi` and its matching English caption
   text in `en`. These are authored text, not instructions for an automatic writer.
4. Review the actual source passages, facts, translations and pronunciations.
5. Validate the draft, then record the review only after you have done it:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 validate --pack my-topic-draft.json --draft
```

After completing the review, replace the reviewer/notes with your real details:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 review --pack my-topic-draft.json --output my-topic-reviewed.json --reviewer 'YOUR NAME' --notes 'Describe the sources and translations you actually checked.'
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 validate --pack my-topic-reviewed.json
```

The review command records your attestation; it does not perform the review.
Editing content afterwards invalidates that recorded review.

For a first new-topic experiment, use title cards:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 produce --root . --pack my-topic-reviewed.json --voice Aman --speed 1.0 --name my_topic_test
```

For illustrations, the visual manifest connects each scene's ID to an image
and its SHA-256 checksum. Its research digest must match the reviewed pack.
Narration timing then determines scene/caption timing. Images must be at least
1280 × 720 and no more than 20 megapixels. A filename alone does not establish a match.
See [the full pack and visual schema](HistoryForge/USAGE.md#8-prepare-a-new-episode).

Some comic layouts and procedural actions contain Deccan-specific labels.
Changing the topic or swapping images alone does not make those layouts suitable
for another subject; review/adapt them before using that visual mode.

## 7. Use the optional local text/image services

These services are useful for storyboard planning and separate illustration work.
The supplied-artwork video test above does not require them to be running.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-LocalAI.ps1
```

Ollama uses `http://127.0.0.1:11434`; ComfyUI uses `http://127.0.0.1:8188`.
Open the latter in a browser if you want its image-workflow interface.
For status or one optional image smoke test, read the installed Python path:

```powershell
$runtime = Get-Content -LiteralPath .\.runtime.json -Raw | ConvertFrom-Json
& $runtime.app_python -B .\HistoryForge\scripts\local_runtime.py status
# Optional: actually runs local models and creates a reference PNG.
& $runtime.app_python -B .\HistoryForge\scripts\local_runtime.py smoke
```

The smoke command creates a reference image, not a finished episode or an
automatically approved production asset. Its output is under
`HistoryForge/.tools/local-runtime/smoke-*`; check the printed path.
Even the current High smoke dimensions are below the production illustration
minimum, so prepare appropriately sized, reviewed artwork for production.
There is no `stop` subcommand. Closing a terminal does not stop background services.

## 8. Everyday use and your files

Open PowerShell in this clone, run the launcher for your reviewed episode, then
watch and QA its output. Start local AI only when that workflow needs it.
You do not need to rerun setup before every episode.

| Location | What it contains |
| --- | --- |
| `HistoryForge/examples` | Supplied schema examples and reviewed demonstration inputs |
| `HistoryForge/assets` | Required reference artwork, manifests and approved voice references |
| `HistoryForge/Output/run_<name>` | MP4, narration, subtitles, research, timing, QA and recovery files |
| `HistoryForge/Series` | Existing research material requiring source review before new use |
| `.runtime.json` | Paths for this PC; not portable to another PC |
| `.setup` | Hardware/inventory reports and setup logs |
| Chosen shared runtime folder | Downloaded tools, environments, caches and models when newly installed |

Back up **complete Output folders**, your own research packs, new artwork and
anything else you created. GitHub does not automatically save these working files.
Do not copy old virtual environments or `.runtime.json` onto another PC; run its setup.

## 9. Get updates after cloning

Updating code and updating dependencies are two steps. Do this separately in
each project's clone. Finish active jobs first and close application processes.
If dependency files are locked by running AI services, exit those services or
restart Windows, then run setup before starting production again.

First inspect local changes:

```powershell
git status --short
git branch --show-current
```

For the normal user workflow the branch is `main`. If status lists changes,
back up your work and resolve/commit the intentional source edits before updating.
Do not use force/reset/clean commands to make the warning disappear.
Ignored output files will not appear in this status: keep their separate backup.

When the clone is ready to update:

```powershell
git pull --ff-only
if ($LASTEXITCODE -ne 0) { throw 'Update stopped. Resolve the Git message before continuing.' }
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1
if ($LASTEXITCODE -ne 0) { throw 'Setup stopped. Read its error before launching production.' }
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 doctor --root .
git log -1 --oneline
```

`--ff-only` refuses an update when local and remote history have diverged instead
of creating a merge. See [Git's pull documentation](https://git-scm.com/docs/git-pull).
If that happens, keep your local work and ask for help reconciling the commits.
Setup reuses matching dependencies and the saved installation root. Reselect your
preferred visual profile if prompted. Pulling code alone does not download models.
After an update, make a small new test run before starting a full production.

If Git says "not a git repository", you are in the wrong folder or a copied/ZIP
workspace. The original PC's development folders are not all root Git clones.
Use a proper clone in a new folder; do not overwrite working content to repair this.

## 10. Troubleshooting and your other-PC test checklist

| Problem | Next step |
| --- | --- |
| `git` is not recognized | Install Git, reopen PowerShell, run `git --version`. |
| Private repository not found | Check the GitHub account and repository access; then retry cloning. |
| `.venv\Scripts\python.exe` not recognized | Use `Setup.cmd` and `Start-HistoryForge.ps1`; the interpreter may be in the shared runtime folder. |
| `_runtime.py` not found | The actual file is `HistoryForge\scripts\local_runtime.py`. Prefer the root launcher. |
| Script execution blocked | Use the exact `powershell -NoProfile -ExecutionPolicy Bypass -File ...` command shown above. |
| Setup reports Core | Full narration is unsupported by this hardware/driver catalogue. Read the hardware report; do not force a profile to bypass it. |
| Download/connection failure | Restore connectivity and rerun setup. Preserve completed downloads. |
| Checksum mismatch | Keep the error and filename. Do not disable integrity checks or replace an approved model with arbitrary weights. |
| CUDA out of memory | Stop other generation jobs; test one project at a time and use Standard visuals where supported. |
| Output already exists | Use a new name, or resume the identical original command. |
| Reviewing a run from the old PC fails | Preserve it unchanged; machine paths/software changes can invalidate resume identity. Create a new test run. |

For today's test, record:

- [ ] Hardware profile, RAM, GPU and selected dependency location.
- [ ] Setup completed without an error; a second run reuses compatible dependencies.
- [ ] Doctor says ready for a full profile.
- [ ] `first_pc_test` renders, opens, has complete speech and synchronized captions.
- [ ] QA passes, and the identical command with `--resume` returns successfully.
- [ ] Optional AI services/image test passes, if you intend to use them.

If something fails, record the command, its exact error, the current stage and
the commit from `git rev-parse --short HEAD`. The useful files are
`.setup/system-report.json`, `.setup/hardware.json`, `.setup/dependency-status.json`
and the affected run's logs/`production.json`/`qa.json`. A failed first setup may
not have written every report. Review logs before sharing; omit credentials.

Prior verification covered project tests, clean Core installs, actual Git checkout
assets/paths, existing-PC GPU setup and media encoding. A completely fresh GPU/model
restore and high-end SDXL output still need hardware-specific testing.
For version pins and restore details, see [DEPENDENCIES.md](DEPENDENCIES.md)
and [RESTORE.md](RESTORE.md). Older nested guides describe the original PC's paths;
use this file's root launchers for a new clone.
