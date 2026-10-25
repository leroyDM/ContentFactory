# Topic-to-video automation — A-011

Status: full episode automation is not yet implemented. A-012 now explicitly
authorizes installing the local Qwen workflow dependencies and public setup
downloads. Existing Qwen3:8b is retained; ComfyUI, CUDA PyTorch and SD1.5 are
installed separately. See `LOCAL_RUNTIME.md` and `evidence/local-qwen-setup/` for
the current runtime checks. Earlier local-LLM compatibility remains required.
Source retrieval policy remains separate; no paid/cloud inference is selected.

## Intended operator experience

Enter a topic and target duration, then start one job. A saved series preset
supplies modern Hindi/Hinglish, English subtitles, comic style, approved Aman, speed 1.0
and natural sentence/clause pauses. The application creates intermediate files itself and presents
the finished MP4, sources and an exception report. Final editorial/publishing
review is distinct from automatic production. No external publishing is included.

Proposed interface, NOT an existing command:

```text
historyforge auto --topic "The early life of Shivaji" --minutes 3
```

## Actual audit — 2026-09-20

| Stage | Existing implementation | Missing automation |
|---|---|---|
| Job entry | CLI has validate/review/script/produce/storyboard/doctor/qa/status | No topic-to-video command or episode coordinator |
| Research | Legacy Qwen draft generation and research-pack validation | Retrieval of actual sources, cached evidence, and supported-claim selection |
| Script | Compiler consumes already written bilingual narration | Generate modern-Hindi script, translations, beats and pronunciation data from evidence |
| Scene planning | Qwen chooses among nine procedural actions | General comic shot planning, continuity and generated per-beat labels |
| Artwork | Four existing reference plates and checksum validation | Installed image model/service, prompt-to-art jobs and automatic manifests |
| Comic renderer | Detailed accepted Deccan motion comic | Remove Deccan-specific masthead, locations and labels from reusable layouts |
| Media | Local Aman / Indic Parler-TTS, measured timing, captions, Pillow/FFmpeg and QA | Coordinate these automatically with upstream stages |
| Recovery | Production resume and artifact hashes | Persist upstream stages, bounded retries, cache invalidation and job progress |

At the initial audit, local Ollama reported qwen3:8b, qwen2.5:7b and qwen2.5-coder:1.5b-base. GPU is an
NVIDIA GTX 1660 Ti with 6144 MiB VRAM. `G:/ContentFactory/AI/ComfyUI` contains
empty Models and Workflows directories, with no application or model files.
This empty-directory finding is superseded by the A-012 installation above.
The framework's existing orchestrator manages software-engineering tasks; it is
not an episode-production coordinator. Do not claim it already supplies this flow.

Fresh baseline: 102 tests and 16 subtests passed; four media tests were not enabled.
The initial sandbox invocation produced 26 temporary-directory permission errors
(76 passed, four skipped), then the same suite passed in the owning user context.
No application code changed during this audit. V6 remains the accepted reference.

## Implementation sequence and acceptance

1. **Episode coordinator and preset.** Add the entry command, automatic run names,
   durable stage state, progress, bounded retries and resume. Stage identity binds
   topic, evidence, preset, model/workflow versions and generated artifact hashes.
   Acceptance: one command starts a job; interrupted jobs reuse completed work;
   changed inputs invalidate only dependent stages; no manual manifest creation.
2. **Evidence and script pipeline.** Retrieve from a configured source library or
   permitted online sources, cache provenance, generate structured supported claims,
   narration/translation/beat data and pronunciation entries with the local LLM.
   Validate schema and evidence links, retain contradictions and uncertainty, and
   distinguish automated checks from human review. Unsupported topics produce a
   clear exception rather than invented citations or fabricated human approval.
3. **Reusable comic planning.** Generate scene labels, panel layouts, locations and
   image prompts as validated data. Replace embedded Deccan-specific content with
   episode data. Keep the accepted palette, subtitle region and motion treatment.
   Acceptance: an unrelated topic renders without Deccan/Shivaji labels leaking in.
4. **Artwork provider.** Install/validate a local generator or configure the selected
   online provider, then automate prompt submission, progress, retrieval, dimensions,
   checksums and manifests. Lock a repeatable comic preset and retain provenance.
   On this GPU, schedule text and image models sequentially and benchmark actual
   memory/quality before setting output limits. Do not promise a runtime estimate
   or V6-equivalent image quality before testing the selected model.
5. **Unattended assembly and verification.** Feed successful stages into existing
   narration, timed comic rendering, subtitles and QA. Produce the review player
   automatically. Publish a latest-successful pointer only after all required
   checks pass; never replace the accepted film with a failed/partial job.
6. **End-to-end proof.** Execute an actual fresh topic with the selected source/art
   policy and no edited JSON, substituted hand-made assets or hidden manual repairs.
   Test malformed model output, unavailable evidence/services, interrupted image
   generation, resume and stale-input detection. Record automated vs editorial
   checks honestly. Clean disposable verification files after evidence is saved.

## Network choice

- **Strictly offline after installation:** local source library, local LLM,
  local artwork generator and existing local media tools. Sources/models require
  initial provisioning. New topics outside the library cannot be researched online.
- **Internet permitted:** retrieve current source material and optionally use an
  artwork service while retaining the local LLM/media pipeline. Choose actual
  providers and any budget explicitly; no paid service is assumed or purchased.

A local image generator can be driven programmatically: ComfyUI documents its
workflow queue, history, image retrieval and progress APIs:
https://docs.comfy.org/development/comfyui-server/comms_routes
https://docs.comfy.org/development/comfyui-server/comms_messages
Memory offloading is an available tradeoff, not a hardware-quality guarantee:
https://huggingface.co/docs/diffusers/optimization/memory

The artwork path is now local. New-topic research still needs an explicit source
library/retrieval policy. Continue the coordinator and general comic integration
without treating the dependency smoke test as full episode acceptance. This
document is a concrete plan and audited gap list; it is not a completion report.
