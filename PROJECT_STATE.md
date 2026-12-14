# AgentMorph · 2026-12-14

M0 in progress. The original ten files are preserved at 1d51551. The complete archive was unavailable, so additional material such as the Chinese README and full related-work comparison still needs reconciliation. No remote configured.

## Verified locally

Python 3.11.13 with setuptools, wheel and pytest preinstalled in a local venv.

```sh
uv --no-cache pip install --offline --no-build-isolation -e '.[test]'
.venv/bin/python -m pytest -q
```

Two tests passed for package import and AST fixture boundaries. GitHub Actions is configured but unverified. Ruff and mypy have not run. No scanner, model, benchmark results or migration implementation yet.

## Next Codex task

Read AGENTS.md, CODEX_HANDOFF.md and docs/M1-morphscan.md. Start T03 with versioned Pydantic contracts and tests for invalid ranges and stable IDs. Continue T04–T10 in dependency order. Keep source scanning offline, read-only and independent of fixture imports. Add lint and type checks to CI when available. Record actual outcomes here.
