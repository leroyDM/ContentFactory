# ContentFactory workspace

The two active content projects are **HistoryForge** and **News Studio**.

**New PC or Windows reset:** start with [RESTORE.md](RESTORE.md), or double-click
`Setup.cmd`. It checks the PC, asks where to install missing dependencies, and
reuses compatible existing installations. [DEPENDENCIES.md](DEPENDENCIES.md)
lists the packages, tools and model manifests. Machine paths are kept out of Git.

After setup, open PowerShell in this folder and run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 doctor --root .
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-LocalAI.ps1
```

Then follow [HistoryForge's content and production guide](HistoryForge/USAGE.md).
News Studio has its own [repository](https://github.com/leroyDM/News-Channel): run
its `Setup.cmd`, then double-click `Open News Studio.vbs` in that cloned folder.
Your saved videos and private working data need a separate backup before a reset.

## Original local installation

The paths below describe the original PC before portable setup. New clones use
the paths saved in `.runtime.json` and the launchers above; they do not need a
`G:` drive or copies of the old virtual environments.

After setup, open PowerShell in this folder and run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 doctor --root .
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-LocalAI.ps1
```

Then follow [HistoryForge's content and production guide](HistoryForge/USAGE.md).
News Studio has its own [repository](https://github.com/leroyDM/News-Channel): run
its `Setup.cmd`, then double-click `Open News Studio.vbs` in that cloned folder.
Your saved videos and private working data need a separate backup before a reset.

## Original local installation

The paths below describe the original PC before portable setup. New clones use
the paths saved in `.runtime.json` and the launchers above; they do not need a
`G:` drive or copies of the old virtual environments.

| Project | Location | How to use it |
| --- | --- | --- |
| HistoryForge | `G:\ContentFactory\HistoryForge` | Follow [HistoryForge's guide](HistoryForge/README.md) to make a history video from reviewed content. |
| News Studio | `G:\News - Channel` | Double-click `Open News Studio.vbs` in that folder. The local website opens at `http://127.0.0.1:8765`. |
| AI Software Company | `G:\ContentFactory\AI-Software-Company` | Supporting framework and shared Python installation; required by HistoryForge. |

## Shared installations

Both projects use the existing **CPython 3.12.13** installation under
`AI-Software-Company\.tools\python\cpython-3.12.13-windows-x86_64-none`
and the pinned **FFmpeg 9.0.1** tools under `HistoryForge\.tools\ffmpeg`.
Ollama is the single existing service at `http://127.0.0.1:11434`.

The virtual environments hold different packages. Keep them:

- `HistoryForge\.venv`: HistoryForge application and media packages.
- `AI-Software-Company\.venv`: framework and development packages.
- `AI\ComfyUI\.venv`: local image generation.
- `G:\News - Channel\.venv-chatterbox`: News Studio and its approved News voice.
- `G:\News - Channel\.venv-parler`: the approved HistoryForge Aman narrator.

The two voice environments use different models and incompatible pinned package
versions. They share the Python installation, while retaining their approved
voice behavior. The installed Python under the Windows user profile is not needed
by these project launchers; it was not uninstalled because other applications may
use it.

## Check the projects

HistoryForge, in PowerShell:

```powershell
Set-Location -LiteralPath 'G:\ContentFactory\HistoryForge'
& '.\.venv\Scripts\python.exe' -B -m historyforge doctor --root .
```

News Studio, in PowerShell:

```powershell
Set-Location -LiteralPath 'G:\News - Channel'
& '.\.venv-chatterbox\Scripts\python.exe' -B -X utf8 '.\tools\check_news_setup.py'
& '.\.venv-chatterbox\Scripts\python.exe' -B -X utf8 '.\src\news\news_studio.py' --open
```

Keep the shared locations in place. News reads the FFmpeg path from
`src/news/paths.py`; HistoryForge's voice paths are in `config/voice.json`.

## Retained material

`HistoryProject` contains the original historical handoff documents. It is not a
second running application. The original notebook, source research, completed
videos, approved voice references, and audit records are retained.

See [the cleanup report](CLEANUP_REPORT.md) for removals and verification results.
