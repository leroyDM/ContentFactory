# AI Software Company — Project Context

Current repository: `G:\ContentFactory\AI-Software-Company`.
Authoritative documents: its `instructions/` directory. The HistoryProject
instruction pack is preserved as historical handoff material. See APPROVALS.md
and TASK_BOARD.md for the approved execution boundary and current milestone.

## Purpose
AI Software Company is a reusable, local-first software delivery framework that lets one human act as CEO/Product Owner while AI agents plan, build, test, review, document, and maintain software projects.

This is not merely an AI coding assistant. It is intended to behave like a small software company with explicit roles, approval boundaries, project memory, roadmaps, tasks, engineering standards, and autonomous execution.

The first real project to be managed by the framework is **HistoryForge**.

## Target experience
1. CEO provides the project objective.
2. Project Manager inspects the repository and creates/updates the roadmap.
3. CEO approves the roadmap and material scope/architecture changes.
4. Orchestrator turns approved milestones into atomic tasks.
5. Engineer implements tasks, creates files, runs tests, fixes failures, and documents work.
6. Reviewer validates the implementation.
7. Tester validates behavior.
8. Project Manager closes the milestone and moves to the next approved milestone.

The CEO should intervene only for approvals, scope changes, architectural changes, blockers, or repeated failures.

## Development philosophy
- Version 1 first.
- Working software before polish.
- Build → Test → Validate → Move on.
- No unnecessary refactoring.
- Atomic tasks, not giant prompts.
- Every task has acceptance criteria.
- Every milestone produces a tangible capability.
- Providers and execution engines must remain replaceable.
- Documentation is living project state.

## Why this exists
HistoryForge development became too manual: file-by-file coding, copy/paste review loops, too much architecture discussion, and too little autonomy. The new direction is to build the AI Software Company first, then use it to complete HistoryForge and future projects.

## Technology direction
Current local-first stack:
- Windows 11
- Python 3.12+
- VS Code
- Ollama
- Qwen3:8B
- Continue
- Codex
- Git
- pytest

The architecture must not permanently depend on Qwen, Ollama, Continue, or Codex.

Future provider options may include Claude, OpenAI/Codex, Gemini, and other Ollama models.

## gstack influence
gstack was reviewed as an external reference. Useful ideas include role-based workflows, Markdown skills, review discipline, testing/evals, persistent memory, and project-aware routing. gstack remains external reference material rather than the base repository.

## Repository separation
Recommended structure:

```text
G:\ContentFactory\
├── AI-Software-Company\
├── HistoryForge\
└── gstack\
```

## HistoryForge current state

V1 integration now includes a packaged CLI, reviewed bilingual research packs,
traceable scripts/image prompts, local Hindi speech, English subtitles, original
graphics, MP4 assembly and measured QA. The original research is preserved as
unverified input. See the HistoryForge README and this repository's V1 checkpoint.

### Historical pre-integration baseline
HistoryForge already contains working or partially working components including:
- SeriesCreator
- ResearchPromptBuilder
- ResearchPlanner
- ResearchGenerator
- ResearchConsolidator
- Ollama LLM client
- layered research prompts
- Series metadata/project structure

HistoryForge should be audited before further development. Working code should be reused rather than rewritten without evidence.

## HistoryForge cleanup rules
Codex/Engineer may identify:
- dead code
- duplicates
- obsolete files
- abandoned experiments
- temporary test files
- empty unused files
- inconsistent naming

Deletion is allowed only after proving the item is unused and the project still builds/tests.

## Version 1 goal
The AI Software Company should support:
1. Project registration
2. Repository inspection
3. Roadmap generation
4. CEO approval checkpoint
5. Milestone/task generation
6. Engineer execution
7. Command execution
8. Testing
9. Automatic retry/fix loops
10. Review
11. Documentation updates
12. Status/checkpoints
13. Pause/resume/status
14. Completion reporting

## Version 1 non-goals
Do not block V1 on GUI dashboards, cloud orchestration, many concurrent agents, Slack, Kubernetes, plugin marketplaces, advanced telemetry, or SaaS hosting.

## Success definition
V1 succeeds when the CEO can point the system at HistoryForge, approve a roadmap once, allow autonomous execution, and receive tested, reviewed, documented results with reliable status and pause/resume controls.
