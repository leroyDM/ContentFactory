# Local Qwen and artwork runtime

The A-012 setup installs the local dependencies requested on 2026-09-20.
Qwen writes text/plans; Stable Diffusion generates reference images; the existing
Aman/Pillow/FFmpeg pipeline supplies narration and motion-comic rendering.
This setup alone does not implement the topic-to-video coordinator in
`AUTOMATION_PLAN.md` or generate new character animation.

**Verified:** the live Qwen-to-image test passed on 2026-09-20. Qwen took
34.937 seconds; the first image took 273.438 seconds including checkpoint loading
(20 sampling steps took about 27 seconds). These are one-run measurements, not
a throughput promise. The inspected `HistoryForge/instructions/evidence/local-qwen-setup/smoke/reference.png` (local audit files)
is an interpretive illustrated landscape. It does not clearly depict every
requested element (notably the fort and river); production scene alignment and
quality gating remain necessary. Setup verification passes 114 tests and 16
subtests, with four optional media tests skipped; the existing V6 separately
passes all 11 media checks. See `HistoryForge/instructions/evidence/local-qwen-setup/VERIFICATION.md` (local audit files).

## Run from HistoryForge

Use **PowerShell**. For the complete operator workflow, see the
[usage guide](../../Docs/Reference/HISTORYFORGE.md).

```powershell
Set-Location -LiteralPath 'G:\ContentFactory\HistoryForge'
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' start
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' status
```

The optional smoke test generates a new reference image:

```powershell
& '.\.venv\Scripts\python.exe' '.\scripts\local_runtime.py' smoke
```

`local_runtime.py` is one filename, not `local\_runtime.py`. If PowerShell says
the command is not recognized, check the current folder and executable path
using the [startup troubleshooting steps](../../Docs/Reference/HISTORYFORGE.md#1-fix-the-startup-command).
Activation of `.venv` is unnecessary when using its executable directly.

`start` reuses running services or launches hidden local processes. It verifies
the selected Qwen model, ComfyUI release and image checkpoint availability.
ComfyUI opens at http://127.0.0.1:8188/ if you want to inspect its UI; no browser
opens automatically. Logs are in `.tools/local-runtime/`. There is no scheduled
task or system-service installation. After a restart, run `start` again.
Allow several minutes for the first startup; the launcher waits up to ten minutes
per newly launched service. `status` checks services but does not start them.
There are no `stop` or `restart` subcommands.

`smoke` uses Qwen3:8b to write a constrained scene prompt, unloads Qwen, then
submits a fixed image workflow to ComfyUI. It saves the exact prompt, reply,
workflow, job ID, history, image and timings in the printed smoke directory.
It refuses to interrupt an already busy image queue. On this 6 GiB GTX 1660 Ti,
models run sequentially; avoid other GPU jobs during generation. ComfyUI uses
FP32, low-VRAM loading, CPU VAE and 1 GiB reserved VRAM for compatibility.
The reference smoke image is 768 x 432; production artwork needs the separate
resolution/quality checks and manifest integration described in the automation plan.

Runtime uses local files and loopback APIs. Initial package/model downloads need
internet access; there are no cloud inference keys or paid services. Custom/API
nodes are disabled, and Hugging Face offline environment flags are set. These
settings are not an operating-system firewall. Keep generated historical images
as interpretive illustrations subject to editorial review.
The optional optimized comfy-kitchen CUDA/Triton kernels are not enabled on this
configuration; the tested workflow uses PyTorch's compatible eager implementation.

## Installed locations and reproducibility

- Text service: existing Ollama, `http://127.0.0.1:11434`, existing `qwen3:8b`.
- Image application: `../AI/ComfyUI/app`, official ComfyUI v0.36.0, commit
  `ee71d5c4993f29086b27fde1629a945ae48425bf`.
- Separate image Python environment: `../AI/ComfyUI/.venv`; existing HistoryForge
  environment and its Kokoro/ONNX/Pillow dependencies stay separate.
- GPU libraries: PyTorch 2.11.0, torchvision 0.26.0, torchaudio 2.11.0, CUDA 12.6 wheels.
- Checkpoint: `../AI/ComfyUI/Models/checkpoints/v1-5-pruned-emaonly.safetensors`,
  Stable Diffusion 1.5, 4,265,146,304 bytes. The retained SD1.5 Hugging Face repository
  is a mirror of the deprecated original; it does not claim affiliation with Runway.
- Model revision: `451f4fe16113bff5a5d2269ed5ad43b0592e9a14`.
- Checkpoint SHA-256: `6ce0161689b3853acaa03779ec93eafe75a02f4ced659bee03f50797806fa2fa`.
- Model license: CreativeML Open RAIL-M. Model source/card:
  https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5
- Exact resolved image packages: `evidence/local-qwen-setup/comfy-requirements.lock.txt`.
- Runtime settings: `../config/local-runtime.json`.

The official installation instructions and wheel matrix informed this setup:
https://docs.comfy.org/installation/manual_install
https://pytorch.org/get-started/previous-versions/

To recreate on this workspace layout, use a new empty image environment, clone
the pinned release and verify its commit, then install the retained package lock:

```powershell
git clone --depth 1 --branch v0.36.0 https://github.com/Comfy-Org/ComfyUI.git ../AI/ComfyUI/app
uv venv ../AI/ComfyUI/.venv --python .venv/Scripts/python.exe
uv pip install --python ../AI/ComfyUI/.venv/Scripts/python.exe -r instructions/evidence/local-qwen-setup/comfy-requirements.lock.txt --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match
uv pip check --python ../AI/ComfyUI/.venv/Scripts/python.exe
```

Do not run clone/venv creation over the working installation. Download the model
from the revision-pinned `/resolve/<revision>/v1-5-pruned-emaonly.safetensors` URL
under the model repository above; verify SHA-256 before giving it its final name.
The ComfyUI installation has its own dependency cache, model, output and user
folders under `../AI/ComfyUI/`. Existing FFmpeg and Kokoro installation remains
under HistoryForge `.tools/` and is verified by `historyforge doctor`.

## Scope remaining

New-topic source retrieval, grounded bilingual scripts, general comic layouts,
automatic artwork manifests and durable episode coordination still require the
A-011 implementation. Neither installed dependencies nor a successful smoke image
prove historical accuracy, narration acceptance or V6-equivalent artwork quality.
