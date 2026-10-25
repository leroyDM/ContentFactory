# ContentFactory: all instructions

Create historical documentaries from reviewed sources, Hindi/Hinglish scripts, English captions and prepared artwork.

**New here? Follow the four guides in order.** If setup is already complete, start at guide 2.

| Guide | What you will find |
| --- | --- |
| [1. Set up from scratch](01-SETUP.md) | Clone, check the PC, install missing dependencies and confirm readiness |
| [2. Create content](02-CREATE-CONTENT.md) | Where content comes from, how inputs are paired, your first video and everyday use |
| [3. Updates and backups](03-UPDATES-AND-BACKUPS.md) | What `git pull --ff-only` does, updating safely and what to save before a reset |
| [4. Troubleshooting](04-TROUBLESHOOTING.md) | Common errors, useful logs and the other-PC test checklist |

Use the supplied Deccan example for your first video, then prepare your own reviewed topic.

**How the content connects:** Sources → reviewed research pack → matching visuals → narration and captions → video.

## Where to run commands

Open PowerShell in the project folder containing `Setup.cmd`, rather than in `Docs`.
These guides work after cloning onto another drive; they do not require a `G:` drive.

## Shared dependencies

Run each project's `Setup.cmd` one at a time and select the **same installation
drive/root**. Both reuse the tested News Chatterbox voice and shared tools. Run one
GPU generation job at a time on the current 6 GB GPU. Exact locations and model
choices are in the [installation reference](Reference/INSTALLATION.md).

## Look up a specific detail

- [Dependency list and version files](Reference/DEPENDENCIES.md)
- [Installer options and shared locations](Reference/INSTALLATION.md)
- [HistoryForge commands, research schemas and visual modes](Reference/HISTORYFORGE.md)
- [Engineering notes and project history](Engineering/README.md)

The numbered guides are the current user instructions. Engineering notes record implementation decisions and earlier work.
