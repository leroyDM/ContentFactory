# ContentFactory: Update and back up your work

[All instructions](README.md)

Run terminal commands from the **ContentFactory project folder containing `Setup.cmd`**, one level above `Docs`. Do not run them from the Docs folder.

## What the update command does

`git pull --ff-only` downloads the latest committed project changes and applies
them when your local history can move straight to the remote version. It stops
if the histories have diverged. It does not install models or back up your videos.
Rerun `Setup.cmd` after updating to install any missing required dependencies.

## What to back up

Back up **complete Output folders**, your own research packs, new artwork and
anything else you created. GitHub does not automatically save these working files.
Do not copy old virtual environments or `.runtime.json` onto another PC; run its setup.


## Get updates after cloning

Updating code and updating dependencies are two steps. Do this separately in
each project's clone. Finish active jobs first and close application processes.
If dependency files are locked by running AI services, exit those services or
restart Windows, then run setup before starting production again.

First inspect local changes:

```powershell
git status --short
git branch --show-current
```

For the normal user workflow the branch is `main`. If status lists changes,
back up your work and resolve/commit the intentional source edits before updating.
Do not use force/reset/clean commands to make the warning disappear.
Ignored output files will not appear in this status: keep their separate backup.

When the clone is ready to update:

```powershell
git pull --ff-only
if ($LASTEXITCODE -ne 0) { throw 'Update stopped. Resolve the Git message before continuing.' }
powershell -NoProfile -ExecutionPolicy Bypass -File .\Setup.ps1
if ($LASTEXITCODE -ne 0) { throw 'Setup stopped. Read its error before launching production.' }
powershell -NoProfile -ExecutionPolicy Bypass -File .\Start-HistoryForge.ps1 doctor --root .
git log -1 --oneline
```

`--ff-only` refuses an update when local and remote history have diverged instead
of creating a merge. See [Git's pull documentation](https://git-scm.com/docs/git-pull).
If that happens, keep your local work and ask for help reconciling the commits.
Setup reuses matching dependencies and the saved installation root. Reselect your
preferred visual profile if prompted. Pulling code alone does not download models.
After an update, make a small new test run before starting a full production.

If Git says "not a git repository", you are in the wrong folder or a copied/ZIP
workspace. The original PC's development folders are not all root Git clones.
Use a proper clone in a new folder; do not overwrite working content to repair this.
