# ContentFactory: Troubleshooting and test checklist

[All instructions](README.md)

Run terminal commands from the **ContentFactory project folder containing `Setup.cmd`**, one level above `Docs`. Do not run them from the Docs folder.

## Troubleshooting and your other-PC test checklist

| Problem | Next step |
| --- | --- |
| `git` is not recognized | Install Git, reopen PowerShell, run `git --version`. |
| Private repository not found | Check the GitHub account and repository access; then retry cloning. |
| `.venv\Scripts\python.exe` not recognized | Use `Setup.cmd` and `Start-HistoryForge.ps1`; the interpreter may be in the shared runtime folder. |
| `_runtime.py` not found | The actual file is `HistoryForge\scripts\local_runtime.py`. Prefer the root launcher. |
| Script execution blocked | Use the exact `powershell -NoProfile -ExecutionPolicy Bypass -File ...` command in the [setup guide](01-SETUP.md). |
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
For version pins and restore details, see [dependency list](Reference/DEPENDENCIES.md)
and [installation reference](Reference/INSTALLATION.md). Use the root launchers in these guides for a new clone; the command reference also includes older local-PC examples.
