# ContentFactory: Create and use your content

[All instructions](README.md)

Run terminal commands from the **ContentFactory project folder containing `Setup.cmd`**, one level above `Docs`. Do not run them from the Docs folder.

## Make your first video using the supplied content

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

## Where your own stories come from and how they connect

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
See [the full pack and visual schema](Reference/HISTORYFORGE.md#8-prepare-a-new-episode).

Some comic layouts and procedural actions contain Deccan-specific labels.
Changing the topic or swapping images alone does not make those layouts suitable
for another subject; review/adapt them before using that visual mode.

## Use the optional local text/image services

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

## Everyday use and your files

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

For safe storage and PC resets, see [updates and backups](03-UPDATES-AND-BACKUPS.md#get-updates-after-cloning).
