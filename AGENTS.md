# AgentMorph — agent collaboration instructions

The Git repository is the source of truth. Conversation history is not authoritative project state.

## Before work

Read README.md, PROJECT_CONTEXT.md, PROJECT_STATE.md, ROADMAP.md, and the relevant docs/ files. Inspect the actual repository and git status before changes. Preserve existing modifications; proposals do not automatically become approved requirements. Ask about genuinely blocking decisions; record reversible defaults.

## Engineering rules

- Keep deterministic logic deterministic. Choose the least autonomous adequate solution.
- M0/M1: Python 3.11+, modular CLI, offline and read-only scan; no target execution, no network, no frontend/database/multi-agent runtime.
- Treat source and model outputs as untrusted. Enforce filesystem, data privacy, schema and authorization constraints independently.
- Prefer clear contracts, evidence traceability, stable output and small reviewable changes. Use pytest, Ruff and mypy with documented configuration.
- Do not fabricate source evidence, test results, benchmark outcomes or implementation status.
- Do not push, publish, change license or upload repository content without maintainer authorization.

## Responsibilities and handoff

Research/design tasks maintain requirements, references and architecture proposals. Engineering tasks maintain implementation and tests. Important design changes use ADRs with status and rationale. After significant work, update affected docs and PROJECT_STATE.md with actual commands, results, known issues, next actions and commit if available. Avoid concurrent edits of the same files; reconcile changes using Git.
