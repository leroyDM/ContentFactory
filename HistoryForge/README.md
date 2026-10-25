# HistoryForge - start here

**Fresh GitHub clone:** use [the post-clone instructions](../INSTRUCTIONS.md) for portable commands, updates and testing. The older local paths below describe the original PC.

New PC or Windows reset? Start with [the restore guide](../RESTORE.md) and run
`Setup.cmd` in the ContentFactory root. It installs missing dependencies and saves
this PC's paths; use `Start-HistoryForge.ps1` afterwards.

HistoryForge helps you make history videos on your own computer.

The narrator is now **Aman**, with the approved steady pace and modern spoken Hindi.
[Listen to the approved voice](.tools/voices/aman/Hindi_Aman_Voice_Sample.mp3).
Existing V6 and my_first_video narration/videos remain unchanged. New runs use Aman; use a new output name.

You give it a prepared script and pictures. It creates the spoken Hindi/Hinglish
narration, adds movement to the pictures, adds English subtitles, and saves a
finished video.

**The project already includes a complete example about the Deccan before
Shivaji. Start with that example using the steps below.**

For a new topic, someone still needs to prepare and check the research, script,
translations, and pictures. Typing a topic and automatically getting a finished
video is a feature still to be built.

## Step 1: Open PowerShell in the project folder

In VS Code, choose **Terminal > New Terminal**. Make sure the terminal is
**PowerShell**.

Copy and run:

```powershell
Set-Location -LiteralPath 'G:\ContentFactory\HistoryForge'
```

Run every command below in this same terminal. Copy only the text inside the
command boxes.

## Step 2: Check that it is ready

The required software was installed on this computer during the earlier setup.
Check it with:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge doctor --root .
```

Look for **"status": "ready"** in the result. If you see it, go to Step 3.

<details>
<summary>If you are setting up a fresh copy, or the required files are missing</summary>

You need Windows, Python 3.12 or newer, and the `uv` installer.
Keep these two project folders beside each other:

```text
G:\ContentFactory\HistoryForge
G:\ContentFactory\AI-Software-Company
```

From the HistoryForge folder, run these commands one at a time:

```powershell
uv sync --extra media --frozen
& '.\.venv\Scripts\python.exe' '.\scripts\setup_media.py'
& '.\.venv\Scripts\python.exe' -m historyforge doctor --root .
```

The first command installs the project's Python packages. The second downloads
the video tools. Aman uses the already installed local runtime recorded in config/voice.json. The third checks that they are ready. Initial setup
needs internet access and time for the downloads.

On this PC, keep G:\News - Channel\.venv-parler and Models\IndicParler available; HistoryForge reuses that approved Aman installation. A fresh PC also needs those approved local assets and matching config/voice.json paths. The optional AI
image tools have a separate setup described in [the detailed guide](USAGE.md#4-installation-and-readiness).

</details>

## Step 3: Make your first video

Copy this **whole command** and run it:

```powershell
& '.\.venv\Scripts\python.exe' -m historyforge produce --root . --pack examples/deccan-offline-2d-reviewed.json --visuals assets/deccan-illustrated-v2/manifest-motion-comic-v5.json --visual-style motion-comic --voice Aman --speed 1.0 --pause-style compact --name my_first_aman_video
```

This uses the included Deccan script and pictures to:

1. Generate the narration.
2. Make a moving comic-style video.
3. Add English subtitles.
4. Save the finished video and check it.

Leave the terminal open while it works. Wait for the command to finish and the
PowerShell prompt to return. If it reports an error, use the help below before
continuing.

**You do not need to start Ollama or ComfyUI to make this included example.**
Its script and pictures are already prepared.

## Step 4: Watch your video

After Step 3 finishes successfully, run:

```powershell
Start-Process '.\Output\run_my_first_aman_video\documentary.mp4'
```

You can also open File Explorer and go to:

```text
G:\ContentFactory\HistoryForge\Output\run_my_first_aman_video
```

Your finished video is **documentary.mp4**. Listen to the narration and check the
subtitles and pictures. Keep the other files in that folder: the project uses
them to check or continue the video later.

To watch the previously accepted example immediately, without making a new copy:

```powershell
Start-Process '.\Output\run_deccan_motion_comic_v6\documentary.mp4'
```


## Step 5: What to do next

- **Make another copy:** change `my_first_aman_video` in Step 3 to a new name, such as
  `my_second_video`. Its video will be in `Output\run_my_second_video`.
- **Continue an interrupted attempt:** run the same Step 3 command with
  ` --resume` added at the very end. Keep the same name and options.
- **Make a video on a different topic:** prepare the facts and sources, the
  Hindi/Hinglish narration, English translations, and suitable pictures. These
  inputs need review before production. Follow
  [the new-episode instructions](USAGE.md#8-prepare-a-new-episode) when you reach
  this stage.

Changing only the video name does not change its topic. The included command
always uses the Deccan example.

## What does the "start" command do?

The command you tried earlier starts the local AI tools:

- **Ollama/Qwen** helps with text and scene planning.
- **ComfyUI** generates pictures.

To start them, run:

```powershell
Set-Location -LiteralPath 'G:\ContentFactory\HistoryForge'
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' start
```

It may take several minutes. Successful output lists `ollama` and
`comfyui`. **Starting these tools does not create a video.** Step 3 above is
the command that makes the included video.

If you want to test AI picture generation separately, run:

```powershell
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' smoke
```

This creates one test landscape picture and prints the folder containing it.
It can take several minutes. It does not create a full episode.

## If something goes wrong

- **"Command not recognized":** repeat Step 1, then copy the command exactly.
  The filename is `scripts\local_runtime.py`, with no extra slash before
  `_runtime.py`.
- **"Output already exists":** choose a new video name, or use `--resume`
  with the original command.
- **Missing software or files:** open the fresh-setup instructions under Step 2.
- **Another error:** keep the full error message and check
  [troubleshooting](USAGE.md#12-troubleshooting).

Start with Steps 1-4. The longer [USAGE.md](USAGE.md) is there when you need
additional options.
