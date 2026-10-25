# ContentFactory: Set up from scratch

[All instructions](README.md)

Run terminal commands from the **ContentFactory project folder containing `Setup.cmd`**, one level above `Docs`. Do not run them from the Docs folder.

## What this project does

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

## Clone once, or open the clone you already have

If already cloned, skip to [check the pc and install missing dependencies](01-SETUP.md#check-the-pc-and-install-missing-dependencies). Otherwise:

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
not work there. Use a Git clone for the update workflow in [get updates after cloning](03-UPDATES-AND-BACKUPS.md#get-updates-after-cloning).

Check that you are in the right folder:

```powershell
Get-Location
Test-Path .\Setup.cmd
Test-Path .\HistoryForge
```

Both checks should say `True`. Paste commands without the surrounding Markdown
fences or a `PS C:\...>` prompt. All remaining terminal examples use PowerShell.

## Check the PC and install missing dependencies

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

## Confirm installation before making a video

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
