# AgentMorph · 2026-12-14

M1 offline scanner implemented locally. Remote origin is WaylonSong/AgentMorph. No remote CI result verified. The original archive reconciliation remains open.

## Verification

Python 3.11.13, Pydantic 2.14.4, Ruff 0.17.5 and mypy 1.17.1. Dependencies were available from local caches. Public package index access was unavailable.

```sh
source .venv/bin/activate
uv --no-cache pip install --offline --no-build-isolation -e .
ruff check src tests benchmarks
python -m mypy src
python -m pytest -q
agentmorph scan ./examples/legacy-support --offline --output ./reports
```

Lint passed, five source modules type checked, seven tests passed. A separate staged source export also passed seven tests and the CLI after an offline package build with existing dependencies. No clean online dependency installation was tested.

The example reports classify_request (4–10) as candidate and can_dispatch (13–14) as keep. Synthetic labels cover seven functions. No real-world performance claims.

## Changes and priorities

Added src/agentmorph/{contracts,analyzer,scanner,cli}.py, benchmarks/v1/{cases.py,expected.json} and tests/test_scan.py. Updated tests/test_foundation.py formatting, pyproject.toml, .github/workflows/test.yml, README.md, ROADMAP.md, docs/architecture.md and PROJECT_STATE.md.

1. Verify remote CI and supported Python versions after publication.
2. Expand independent fixtures for aliases, decorators, implicit authorization and false positives. Report precision, recall and abstention.
3. Isolate parsing under resource limits before handling hostile repositories. Current checks assume stable files and trusted output parents. POSIX only, UTF-8 only, no interprocedural analysis.

## M1 benchmark follow-up

GitHub Actions push run 49317037162 passed for 0016da4. The new evaluation CLI, analyzer changes, v2 and challenge fixtures, tests, workflow and evaluation notes were verified locally with Python 3.11.13.

- python -m pytest -q — 14 passed
- ruff check src tests benchmarks — passed
- python -m mypy src — 6 modules passed
- agentmorph evaluate --benchmark benchmarks/v2 — 17/17, exit 0
- agentmorph evaluate --benchmark benchmarks/challenge — 5/8, exit 1 as expected

See docs/evaluation.md for limitations, metrics and next actions. Model-assisted evaluation remains deferred.
