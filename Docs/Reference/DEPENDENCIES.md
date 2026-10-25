# Dependency inventory

[All instructions](../README.md)

Run terminal commands from the **ContentFactory project folder containing `Setup.cmd`**, one level above `Docs`. Do not run them from the Docs folder.

Run `Check-System.ps1` for hardware detection, `Setup.ps1 -Check` for a local
inventory, or `Setup.cmd` to install missing components. See [installation reference](INSTALLATION.md).

| Component | Pin / source of truth | Installed separately from Git |
| --- | --- | --- |
| Python | CPython 3.12.13 when missing; compatible existing Python 3.12 is reused | Yes |
| Installer | uv 0.13.5 download; compatible existing uv is reused | Yes |
| Media | FFmpeg/ffprobe 9.0.1, Gyan essentials build with pinned archive SHA-256 | Yes |
| History application | Local framework + HistoryForge source; Pillow pin in `setup/locks/history.txt` | Python packages only |
| Shared narrator (both projects) | Chatterbox Hindi; approved source/weight hashes in `setup/manifests/chatterbox-approval.json`; one environment from `setup/locks/chatterbox.txt` | Yes, installed once and reused by both |
| Local text models | Ollama; Qwen3:8b. News additionally needs Gemma4:e2b-it-qat | Yes |
| Artwork | ComfyUI 0.36.0 at a fixed commit; `setup/locks/comfyui.txt`; SD1.5 or optional SDXL | Yes |
| Fonts | Windows Arial family; read from the actual Windows directory | Provided by Windows |

`setup/dependencies.json` is the machine-readable download/version catalogue.
`setup/locks/*.txt` contains exact package versions captured from the working
environments. Torch wheels use separate official CUDA indexes per approved
environment; they are not merged into one conflicting package environment.
Model manifests include file names, revisions and hashes, not model contents.
Both projects use one Chatterbox runtime and weight folder. The shared component
registry is `<install-root>/runtime-components.json`; choose the same install root
when setting up each clone. Parler is no longer installed or required.

Main-drive defaults use the current user's local application-data folder on the
Windows drive. Current-drive defaults use `<clone-drive>:\ContentFactoryRuntime`.
The optional `-InstallRoot` chooses an exact folder. Shared runtimes, package
caches and downloaded weights stay there; project-owned data stays in the clone.

Official references: [uv Python installation](https://docs.astral.sh/uv/guides/install-python/),
[uv storage locations](https://docs.astral.sh/uv/reference/storage/),
[PyTorch wheel versions](https://pytorch.org/get-started/previous-versions/),
[Ollama Windows distribution](https://docs.ollama.com/windows),
[NVIDIA CUDA/driver compatibility](https://docs.nvidia.com/cuda/archive/12.8.0/cuda-toolkit-release-notes/index.html),
[Chatterbox Hindi](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-hi),
[SDXL](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0).

Model licenses and any access terms remain applicable. Setup does not bypass
access controls, install GPU drivers, or substitute unapproved weights after a
download or compatibility failure.
