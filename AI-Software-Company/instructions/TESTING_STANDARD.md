# Testing Standard

A task is complete only when required behavior has executable evidence.

## Layers
- Unit tests
- Integration tests
- Acceptance tests
- Regression tests for bugs

## Mandatory
- Never report PASS without running tests
- Capture command, exit code, and meaningful output
- Do not weaken assertions to force a pass
- Timeouts fail clearly
- External/provider tests separable from local/free tests
- Filesystem tests use temporary directories

## Minimum V1 gate
```text
import/start smoke test
+
unit tests
+
relevant integration tests
+
acceptance check
```

## Failure loop
Run → Fail → Collect evidence → Fix → Re-run

After repeated failure threshold: mark BLOCKED and escalate with evidence.

## Foundation commands

From the standalone root with the development environment installed:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/verify.py
```

The second command retains each command, exit code, stdout, and stderr in
`instructions/evidence/epic2-validation.json`. It also builds source/wheel
artifacts and verifies a fresh wheel installation independently of the source
checkout and exercises state commands across fresh processes in a temporary
workspace. Earlier milestone evidence is retained separately. Subprocesses have
180-second timeouts by default. The opt-in live chat uses twice its configured
HTTP deadline plus 10 seconds for the capability and generation calls.
Run outside restricted sandbox
execution when required for temporary-directory/link fixtures or build tooling.

Default provider tests use loopback HTTP fixtures, without Ollama or model
downloads. A live-marked test is skipped unless `--run-live` is provided. For a
focused real-model check, run `python -m pytest -q -m live --run-live`.
The verification script also checks installed provider capability/chat/failure
commands against fixtures. Pass `--live` to additionally run installed CLI
check/chat against the configured local model. Real generation remains opt-in;
evidence records `live_requested` and the live result when requested.
