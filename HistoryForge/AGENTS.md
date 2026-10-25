# HistoryForge engineering

Latest user request (2026-10-25): consolidate both projects on News Channel's tested
Chatterbox Hindi Aman voice and remove the retired Parler environment/model.
Both use voice_python, chatterbox_model, voice_backend and voice_reference from
the root .runtime.json. setup/voice_engine.py is the common tested implementation;
setup installs one versioned copy. History approval is
assets/voices/chatterbox/Approval.json. Preserve all prior production artifacts
and reference approvals; use a new run name when changing narrator identity.
This supersedes older Parler-specific path/configuration instructions below.

Latest user request (2026-09-26): use the approved News Aman narrator in HistoryForge.
Remove old voice models and test samples only; preserve ALL existing narration and
production/video artifacts. This supersedes older instructions to keep Kokoro as
the new-production voice. Aman uses the approved caption/seed, speed 1.0 and natural
model pauses. Modern Hindi applies throughout; use meaningful commas and preserve
reviewed facts. Config: config/voice.json; approval: .tools/voices/aman/Approval.json.
Reuse the installed News Python/model read-only; no model download or cloud call.
Existing Kokoro completed-run resumes keep their recorded settings and hashes.


This is the first managed project of AI Software Company. Read `instructions/ROADMAP.md`.
Current A-011 requests topic-to-video automation. Read
`instructions/AUTOMATION_PLAN.md` for the actual gaps and implementation boundary.
Current A-012 explicitly authorizes installing all local Qwen workflow dependencies.
Use the existing Ollama model and a separate local ComfyUI environment; public
setup downloads are authorized. See `instructions/LOCAL_RUNTIME.md` and its
evidence. Source retrieval policy and full episode coordination remain pending.
No cloud inference or publishing is authorized by dependency installation. Retain V6 as
the accepted visual/narration reference while developing this requested workflow.
Latest A-010 accepts V6 and requests removal of superseded generated files.
Keep only the V6 production run/player in Output. Preserve source, research,
required assets/tools, offline dependencies and audit evidence. This supersedes
earlier instructions below to retain old rendered videos. Never delete the
hash-bound files inside the current production run; QA and resume use them.
The user's blanket approval A-004 in the framework repository covers this V1 work.
Preserve existing Series research as historical, unverified input; never overwrite
it with generated output. Keep original legacy APIs compatible while adding a
tested production pipeline. Reject unsourced or unreviewed claims for publication.
Use conversational Hinglish (Hindi mixed with English) and English subtitles by
default, per the user's review correction on 2026-09-19. The follow-up clarified
modern, Hindi-led everyday phrasing with familiar English loanwords and clear
Indian pronunciation; avoid frequent forced English switches. Latest correction
A-007 introduced actual articulated 2D character/object actions and a local
Ollama-compatible workflow. A-008 asks for richer graphics and explicitly
accepts moving images in comic style. Prefer the detailed motion-comic option
for this review; keep the articulated renderer and earlier outputs available.
A-009 accepted the V5 appearance and requested fewer unnecessary pauses.
Preserve its artwork, narration wording, voice, speed and pronunciation targets.
Use the compact pause profile for the new review; measure the resulting beat
durations and retime captions/animation. Retain standard spacing for old resumes.
Rendering must stay local. Be explicit that the comic sample reuses existing
artwork, originally generated earlier, and does not add offline image generation.
Use measured narration beats and explicit reviewed phoneme overrides where needed;
never claim pronunciation acceptance from automated signal checks alone.
Keep generated output in
new named output directories. Never publish externally without an explicit request.
