# Coding Standards

## Python
- Target Python 3.12+
- Type public APIs
- Prefer cohesive modules
- Use pathlib
- Use typed models/dataclasses where appropriate
- Avoid global mutable state
- Use explicit domain errors
- Keep provider-specific logic behind interfaces
- Keep orchestration separate from prompts

## Filesystem
- Validate root before writes
- Never write outside approved workspace
- UTF-8
- Prefer atomic writes for critical state

## Dependencies
Before adding one:
1. standard library insufficient
2. maintained
3. reason documented
4. metadata updated
5. clean install tested

## Logging
Never log credentials, passwords, tokens, or secret-bearing environment variables.

## Scope
Do not refactor unrelated code as part of a task.
