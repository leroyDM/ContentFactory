# Local media assets

## Motion-comic addition — A-008

The V5 sample reuses the four existing `deccan-illustrated-v2` images, with their
original generation provenance below. Local Pillow processing supplies print/ink
styling, panels, close-ups, camera movement and graphic effects; no original
image files are changed and no new image service is called. It is moving artwork,
not newly synthesized character animation. Rendering is offline once assets and
dependencies are installed. New artwork generation from arbitrary prompts offline
is not supplied by this renderer. Narration remains hm_psi at speed 1.10 with
the reviewed V4 pronunciation targets.

Verified 2026-09-19 against the publishers' sources:

- [FFmpeg official download page](https://ffmpeg.org/download.html) links to
  [Gyan Windows builds](https://www.gyan.dev/ffmpeg/builds/). The pinned 9.0.1
  essentials archive is GPL-3.0; its license is retained in `.tools/ffmpeg/LICENSE`.
- [Kokoro-82M model card](https://huggingface.co/hexgrad/Kokoro-82M) declares
  Apache-2.0. The [Hindi voice list](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)
  includes `hm_omega`, used by this project.
- [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) is the MIT-licensed
  wrapper. Model and voice files come from its pinned `model-files-v1.1` release;
  official GitHub asset digests are embedded in `scripts/setup_media.py`.
- Phonemization uses eSpeak NG through `phonemizer` and `espeakng-loader`; their
  installed package notices remain with the private environment. eSpeak NG is
  GPL-3.0. Pillow supplies code-generated graphics. Windows Arial is used locally.

The initial Piper candidate was not adopted: its Hindi Pratham model card
identified a CC-BY-NC-SA dataset. No Piper audio appears in the validation film.
Kokoro was selected after inspecting its own published model and wrapper terms.

The generated visual cards are original editorial graphics. No museum image,
music recording, celebrity voice clone or reconstructed historical portrait is
included. Model and dependency licenses do not authenticate historical content
or substitute for an editorial release review. The repository does not redistribute
downloaded model binaries, Windows fonts, or FFmpeg builds.

Each production output contains source references and production credits.
Exact local binary hashes are recorded in `.tools/media-manifest.json` and copied
into its QA report. Dependency versions are locked in `uv.lock`.

## Illustrated Hinglish revision — 2026-09-19

The user requested reference illustrations and 2D animation after reviewing the
title-card sample. Four new images in `assets/deccan-illustrated-v2/` were generated
with the built-in `image_gen` tool: plateau, composite court, cultural exchange
and artisan workshop. Their complete prompts and hashes are retained alongside
the assets. They are interpretive historical scenes, not museum reproductions or
authenticated depictions of named people or monuments. On-screen labels identify
AI illustrations and schematic diagrams. The earlier title-card film is retained.

Animation uses original Pillow frame composition and FFmpeg encoding. Narration
uses the same local voice with Hindi/English phonemes, configurable synthesis
pace, shorter pauses and measured segments. No new runtime dependency was added.

## Modern Hindi voice revision — 2026-09-19

The current review sample uses Kokoro's already installed `hm_psi` Hindi male
voice, with the original `hm_omega` retained as an opening-scene comparison.
Both appear in the publisher's [voice list](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md).
That source rates both Hindi male voices C overall and notes limited non-English
support; a changed voice is not evidence of listener-approved clarity. No new
model, cloud narration service, voice clone or dependency was introduced.
The exact runtime voice and pace are recorded in each run's `production.json`,
`timing.json`, `speech-timing.json` and credits. The installation manifest's
historical `voice` label refers to the initial sample, not every later run.
# Offline articulated 2D addition — A-007

The V4 action renderer draws original stylised sets, jointed figures, tools and
objects using Pillow. It reads no source illustrations and uses no image-generation
service. Historical scenes are interpretive, not exact reconstructions. Local
Qwen3:8b drafts action choices; final choices were editorially corrected. Existing
Kokoro/ONNX, eSpeak NG, FFmpeg and font attribution below continues to apply.
