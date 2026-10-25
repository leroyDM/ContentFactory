# Provider contract and usage

V1 extends `ChatRequest` with optional `json_mode`, a bounded immutable JSON-schema
string (`json_schema`, object schema up to 8192 bytes), and `max_output_tokens`
(1–4096, capped by provider configuration). Ollama forwards structured formats;
role results are still checked by deterministic code. Other provider adapters
must implement or explicitly reject unsupported requested behavior. The runtime
uses these fields for separate PM/engineer/reviewer/tester roles; the provider
itself still never executes output. See V1_RUNTIME.md for role resource budgets.

Epic 2 supplies text generation as data. It does not run agents, execute model
output, modify managed repositories, or update project state.

## Interface

`providers/base.py` defines the structural `Provider` protocol:

- `capabilities() -> ProviderCapabilities`: inspect the selected model.
- `chat(ChatRequest) -> ChatResponse`: generate one non-streaming text response.

An alternate provider implements these methods without importing Ollama types.
Records are frozen dataclasses. A request contains a tuple of 1–64 `ChatMessage`
records with system/user/assistant roles. The system message, if present, comes
first; the final message must be from the user. Total content is limited to
16 KiB of UTF-8. Blank content, NUL, invalid Unicode, and malformed types fail
before any request. Text is omitted from record reprs.

The response contains provider, model, content, separate thinking text, finish
reason (`stop` or `length`), and optional input/output token counts. `truncated`
is true for `length`, including a thinking-only response that exhausts its token
budget. Callers must inspect this flag; a partial answer is not a completed task.
Provider output remains untrusted text and never becomes executable instructions.

## Ollama behavior

`providers/ollama.py` uses standard-library HTTP with no runtime third-party
dependency. Before each chat it calls `/api/show` to check capabilities and reject
models reporting a remote host/model. `/api/chat` sends `stream=false`, explicit
thinking, context/output limits, and `truncate=false` / `shift=false`. The tested
daemon supports these fields; older versions are not certified. Byte limits are
not token estimates, and the server may reject a prompt that exceeds its context.

Capability reports separate advertised `model_capabilities` from what this
adapter exposes. Text and boolean thinking are supported; tool calls, streaming,
and images are false even if the model advertises them. Unexpected tool/image
output is rejected. Unknown extra response fields are ignored for API evolution;
required completion/message/model/finish/usage fields are validated.

Only HTTP at `127.0.0.1`, `localhost`, or `[::1]` with an explicit port is accepted.
`localhost` is pinned to 127.0.0.1. URL credentials, query/fragment data, remote
hosts, and API path prefixes are rejected. Connections bypass proxy environment
settings; redirects are rejected. No automatic model pulls, service startup,
cloud calls, retries, fallback models, or configuration/environment overrides.
The local daemon is trusted; capability inspection is not a sandbox against a
compromised server or a concurrent model replacement.

Each HTTP request has its own deadline covering connection, headers, and body;
an interrupt timer shuts down stalled or slow-dripping sockets. A chat includes
two requests, so its total network time can approach twice the configured limit.
Responses are capped at 1 MiB; invalid UTF-8/JSON, duplicate keys, non-finite JSON
numbers, compression, and incomplete data are rejected. Timed-out requests are
disconnected; this does not guarantee the server has stopped inference.

## Configuration

The optional `[ollama]` table in `company.toml` accepts only:

| Setting | Default | Accepted values |
|---|---|---|
| base_url | http://127.0.0.1:11434 | Loopback HTTP with explicit port |
| model | qwen3:8b | Local name, optional namespace and tag, up to 128 characters |
| timeout_seconds | 300 | Finite number, 0.05–600 seconds per HTTP request |
| num_ctx | 4096 | Integer, 512–32768 |
| num_predict | 512 | Integer, 1–4096 and less than num_ctx |
| temperature | 0.0 | Finite number, 0–2 |
| think | false | Boolean; a request can override it |
| keep_alive_seconds | 0 | Integer, 0–300; zero requests unload after generation |

These defaults suit short sequential local requests; they are not a guarantee of
memory capacity or model quality. Existing configurations without this table use
the defaults. Health/state commands remain offline and do not load a model.

## CLI

From the framework repository in PowerShell:

```powershell
.\.venv\Scripts\ai-company.exe provider check --root . --workspace G:\ContentFactory
.\.venv\Scripts\ai-company.exe provider chat --root . --workspace G:\ContentFactory --file examples/provider-prompt.txt
```

`check` reads model metadata without generation. `chat` reads an explicit guarded
UTF-8 prompt file (BOM accepted) and sends it as one user message. Both validate
workspace identity and configuration before network I/O. Chat files must be
inside the framework root. API users can supply multi-message conversations.

JSON goes to stdout, with ASCII escapes for Windows terminal compatibility.
Response content and thinking are intentionally returned to the caller; do not
redirect sensitive output to public artifacts. Logs on stderr contain only fixed
events (`provider.checked`, `provider.completed`, `provider.failed`). The adapter
does not persist prompts/responses or include raw server errors in exceptions.
Exit codes: 0 for a valid result (including explicitly marked `truncated`), 1 for
domain failure, 2 for CLI usage errors. Missing/configuration/workspace failures
use the existing safe framework errors.

## Provider errors

`ProviderError` contains a stable `code`, fixed safe message, and `retryable` flag.
Retryability is advisory; there is no retry loop in this milestone.

| Code | Meaning | Retryable |
|---|---|---|
| invalid_request | Malformed/oversized text request | No |
| unavailable | Connection failure or broken HTTP transport | Yes |
| timeout | Deadline, socket timeout, HTTP 408/504 | Yes |
| model_not_found | HTTP 404; model or endpoint absent | No |
| rejected | Other non-success status, including redirects | No |
| busy | HTTP 429/503 | Yes |
| server_error | Other HTTP 5xx | Yes |
| invalid_response | Malformed, oversized, or incomplete response | No |
| unsupported | Remote model, absent required capability, or non-text output | No |

## Verification and sources

Default `python -m pytest -q` uses local HTTP fixtures and skips the live test.
No installed Ollama model is required. `python -m pytest -q -m live --run-live`
explicitly enables the real qwen3:8b test. `python scripts/verify.py --live` also
checks a fresh installed wheel against the real service, using the harmless
sample prompt; without `--live` it uses only fixtures. Evidence records which
mode ran. Passing the short live smoke does not certify engineering competence,
long prompts, tool use, or HistoryForge production quality.

API sources checked on 2026-09-19: [chat API](https://docs.ollama.com/api/chat),
[errors](https://docs.ollama.com/api/errors),
[thinking](https://docs.ollama.com/capabilities/thinking), and
[upstream request/show types](https://github.com/ollama/ollama/blob/main/api/types.go).
See [Epic 2 checkpoint](EPIC_2_CHECKPOINT.md) for this machine's measured results.
