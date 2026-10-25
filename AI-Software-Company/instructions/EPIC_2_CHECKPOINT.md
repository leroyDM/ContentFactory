# Epic 2 checkpoint — Provider Layer

Date: 2026-09-19. Approval: [A-003](APPROVALS.md).
Repository: `G:\ContentFactory\AI-Software-Company`.
Status: complete; stop before Epic 3.

## Audit and scope

Read ENGINEER_BOOTSTRAP and its governing documents, approvals, task board, source,
tests, packaging, and prior evidence. Starting commit df9bdab was clean. Ran the
actual baseline: 147 passed in 15.55s, exit 0. Foundation and state implementations
were present; providers were absent. No duplicate/obsolete production artifacts
required deletion. No graphify graph existed. HistoryForge and notebooks were
preserved. Local metadata checks found Ollama 0.34.2 and installed qwen3:8b Q4_K_M,
advertising completion/tools/thinking without remote-model metadata.

## Delivered

- F2-01: provider-neutral protocol, immutable text records, input validation,
  safe error codes, strict optional Ollama TOML settings and Qwen3:8B defaults.
- F2-02: loopback-only Ollama adapter, capability reporting, bounded HTTP requests,
  interruptible deadlines, response validation, truncation and usage reporting.
- F2-03: provider check/chat CLI, deterministic HTTP/error/deadline/CLI tests,
  opt-in live testing, installed-wheel acceptance, and provider documentation.

No third-party runtime dependency, automatic model download, paid service,
fallback/retry loop, agent, command executor, or managed-project mutation added.
No global Ollama/driver setting changed.

## Verification

First complete run: 254 passed, 1 skipped in 20.44s. Build, fresh offline wheel
install, installed foundation/state acceptance, and installed provider HTTP
acceptance passed. The explicitly requested real-model chat reached its original
120-second deadline. See [first-run evidence](evidence/epic2-first-validation.json).

Local diagnostics showed cold loading, 27/37 layers offloaded to the GTX 1660 Ti,
and GPU-discovery watchdog warnings. Raised the explicit request default to 300
seconds, keeping cancellation and no automatic retries; recorded D-015.
The verification wrapper now allows both HTTP deadlines for its opt-in live step.

The second live request completed and returned `READY.` (23 input / 3 output
tokens). Its additional period failed the unchanged exact-output smoke criterion.
See [second-run evidence](evidence/epic2-second-validation.json). Clarified the
sample prompt to explicitly forbid punctuation; did not weaken the assertion.

Final verification: **254 passed, 1 skipped in 22.37s**, exit 0. The source archive
and wheel built successfully; a fresh offline wheel install passed isolated
import/version/health, state persistence/stale-write checks, and provider
capability/chat/error acceptance. The installed real qwen3:8b call returned
exactly `READY`, no thinking text, finish reason `stop`, 34 input / 2 output tokens.
The verification script exited 0. Final results are retained in
[current evidence](evidence/epic2-validation.json).
The live pytest case is separate from the verification script's installed live
check; a skip in the default suite does not by itself indicate live failure.

Dependency lock check passes offline (9 development packages); runtime
dependencies remain empty. Documentation links and final package contents are
checked during closeout. No real `.company` database was created. The final
documentation/package refresh is recorded separately in
[closeout package evidence](evidence/epic2-closeout-package.json).

Engineering self-review: PASS for the approved provider boundary, including
input validation, local-only transport, deadline cancellation, malformed/error
responses, logging isolation, capabilities versus implemented features, and
package installation. This is not an independent agent review.

## Limits and next boundary

Only local non-streaming text and boolean thinking are exposed. Advertised tool
support does not mean the adapter can execute tools. The 1 MiB response / 16 KiB
input limits are byte limits, not token accounting. Each HTTP request has its
own deadline, and server cancellation after disconnect is not guaranteed.
Other models, platforms, long-context quality, and autonomous engineering are
unverified. Model timing depends on local resources. State approval records still
do not authenticate approvers, and workspace checks remain cooperating guards.

Stop at verified Epic 2 completion. The next milestone is **Epic 3 — Execution
Layer** and needs the next execution instruction. Remaining V1 epics and
HistoryForge's later roadmap approval remain unchanged.
