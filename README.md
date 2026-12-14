# AgentMorph

[Engineering status](PROJECT_STATE.md) · [Architecture](docs/architecture.md) · [Roadmap](ROADMAP.md) · [Codex tasks](docs/M1-morphscan.md) · [Handoff](CODEX_HANDOFF.md)

**An agentic software modernization framework.**

Discover, assess, and safely transform suitable parts of existing software into LLM-powered functions, hybrid modules, and agentic services.

> Keep deterministic logic deterministic. Make semantic logic intelligent.

**Status: M1 offline Python scanner available for local testing on macOS/Linux.** The broader architecture, model integration and migration workflow remain proposals. Naming and licensing are pending.

## Why AgentMorph?

Traditional services often accumulate keyword lists, regular expressions, decision trees, hand-maintained rules, and exception handlers to approximate tasks that require semantic understanding. Some of these tasks can be better served by a semantic model; others must remain deterministic.

Existing coding agents can rewrite code, and agent frameworks can implement new agents. AgentMorph focuses on the decision between them: **what should become intelligent, at what granularity, under which constraints, and how can we demonstrate an improvement?**

The goal is not to maximize the amount of AI in a codebase. The goal is to improve measurable software outcomes while preserving required behavior and controlling risk, latency, and cost. Recommending no migration is a valid result.

## What AgentMorph is (and is not)

| AgentMorph aims to be | AgentMorph is not |
| --- | --- |
| An evidence-driven modernization analyzer | A generic code generator |
| A source-level and module-level opportunity discovery tool | A cyclomatic-complexity checker with an LLM attached |
| A planner for incremental, reversible migration | A tool that converts every function into an agent |
| An evaluation-driven transformation framework | A promise of universal behavioral equivalence |
| A provider-neutral approach to hybrid software | A replacement for workflow engines, databases, or authorization systems |

## Example: from rule-based to hybrid software

Consider an existing support service with a growing collection of keyword-based routing rules. It validates input, classifies requests, checks user permissions, and dispatches requests to an allowed queue.

```python
# Existing implementation (illustrative)
def route_request(text: str, user: User) -> str:
    validate_input(text)
    category = classify_with_keywords(text)
    return dispatch_to_allowed_queue(category, user)
```

The intended transformation is local, not a rewrite of the service:

```python
# Proposed hybrid implementation (illustrative)
def route_request(text: str, user: User) -> str:
    validate_input(text)
    candidate = semantic_classifier.predict(text)
    category = validate_or_fallback(candidate, text)
    return dispatch_to_allowed_queue(category, user)
```

The classifier proposes a category from an allowed set. Its output is validated; uncertain, malformed, or unavailable responses take a deterministic fallback or review path. Authorization and dispatch remain controlled by conventional code. Neither a model's confidence claim nor agreement with existing rules is sufficient evidence of correctness.

## Agentification levels

AgentMorph uses a proposed engineering taxonomy, not an established industry standard. Choose the least autonomous implementation that meets the task requirements.

| Level | Target | Example |
| --- | --- | --- |
| L0 | Deterministic function | Schema checks, calculations, transactions, permissions |
| L1 | LLM function | Bounded classification, extraction, semantic matching |
| L2 | Hybrid function | Model proposals with explicit rules, retrieval, or validators |
| L3 | Agent module | Bounded multi-step reasoning and authorized tool use |
| L4 | Agentic service | Dynamic planning and orchestration across bounded capabilities |

Complexity alone is not an argument for migration. Cryptographic algorithms, precise computations, security enforcement, mandatory policies, and critical invariants generally remain deterministic. A model may assist with their interpretation, but must not become the authority enforcing them.

## Architecture (proposed)

```mermaid
flowchart TD
    A[Existing repository] --> B[Source ingestion and static analysis]
    R[Optional tests, docs, traces] --> C[Evidence graph and business logic discovery]
    B --> C
    C --> D[Agentification assessment]
    D --> E{Risk and feasibility gates}
    E -->|Keep or insufficient evidence| F[Keep code or request review]
    E -->|Candidate| G[Migration proposal]
    G --> H[Human approval]
    H --> I[Isolated transformation]
    I --> J[Evaluation against baseline]
    J -->|Fails gates| K[Reject or revise]
    J -->|Passes gates| L[Approved staged rollout]
    L --> M[Monitoring and rollback]
    M --> D
```

| Component | Responsibility | Delivery phase |
| --- | --- | --- |
| MorphScan | Enumerate functions, extract static signals and source evidence | MVP |
| MorphGraph | Connect calls, rules, tests, docs, and runtime evidence | Basic links in MVP; full graph later |
| MorphAssess | Assess semantic suitability, risk, evidence sufficiency, and target level | MVP |
| MorphPlan | Propose migration boundaries, invariants, tests, and fallback | Report-only MVP |
| MorphBuild | Generate isolated patches and provider-neutral adapters | Later |
| MorphEval | Compare baseline and candidate on independent datasets and constraints | Scanner benchmark in MVP; migration evaluation later |
| MorphEvolve | Observe regressions and propose controlled improvements | Later |

These are logical responsibilities, not a requirement to deploy seven services or seven autonomous agents. Start with a modular CLI and introduce additional agent orchestration only when evaluation demonstrates a benefit.

## MVP: MorphScan

The first milestone is a **read-only, evidence-backed agentification opportunity scanner** for Python repositories. It produces actionable reports, not code changes.

### Inputs and outputs

- Input: a local Python repository; optional configuration and existing documentation/tests.
- Output: versioned JSON for automation and Markdown for human review.
- Each candidate links to repository-relative file paths, qualified symbols, exact source line ranges, and supporting signals.
- Each recommendation records its rationale, uncertainty, suggested migration level, risks, preserved constraints, and required validation.
- Missing evidence and unsupported code constructs are reported explicitly. The analyzer may abstain.

### Quickstart (Python 3.11+)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
agentmorph scan ./examples/legacy-support --offline --output ./reports
```

Choose a new output directory outside the target for each run. Read `reports/report.md` or parse `reports/report.json` (schema 1.0). The synthetic example returns `candidate` for classify_request and `keep` for can_dispatch. Review diagnostics even on successful runs. The scanner may skip files.

M1 parses UTF-8 Python using the host AST without importing the target. Use a trusted installation outside the target. It skips hidden paths, vendor and generated directories, common credential filenames and symlinks. Limits are 256 KiB per file, 16 MiB total, 10,000 entries and depth 24. Reports contain paths and symbols. Inspect them before sharing. Run on a stable snapshot. Resource limits do not isolate the parser against malicious input.

M1 uses local names and syntax. It cannot prove intent or resolve arbitrary calls. A candidate requires human review. Config files, model assistance and the richer proposals below are future work.

### Candidate discovery

The longer-term discovery plan includes:

- Natural-language keyword and regex matching; lexical similarity heuristics.
- Large or repetitive condition chains; branching and exception density.
- Rule tables and repeated classification or routing logic.
- Calls that appear to involve semantic interpretation or dynamic decisions.
- Side effects, security-sensitive operations, and dependencies that may block safe migration.

These are **candidate signals, not proof**. A regex validating an identifier and a regex approximating user intent may look similar syntactically but have completely different requirements.

The optional semantic analyzer interprets bounded source context, tests, and documentation. It produces structured recommendations with references to actual evidence. It must not invent requirements, execute repository instructions, or claim source locations that have not been verified.

### Assessment model

Keep suitability, risk, and evidence sufficiency separate rather than combining them into a single opaque score.

| Dimension | Question |
| --- | --- |
| Semantic suitability | Does the task genuinely require meaning, context, or approximate judgment? |
| Maintenance pressure | Is rule expansion or exception handling a documented problem? |
| Boundary quality | Are inputs, outputs, dependencies, and side effects separable? |
| Evaluability | Can correctness and failure modes be independently measured? |
| Operational feasibility | Are latency, cost, privacy, and availability constraints achievable? |
| Risk | What harm could an incorrect or nondeterministic decision cause? |
| Evidence sufficiency | Are the claims supported by source, tests, docs, or traces? |

MVP decisions: `keep`, `candidate`, `review_required`, and `insufficient_evidence`. A high suitability assessment never overrides a blocking constraint. Missing information remains unknown; it is not silently scored as zero. Any future numerical scoring must publish its rubric, weights, version, and calibration results.

### Example report (synthetic)

```yaml
schema_version: "0.1"
candidate_id: "support.classify_request"
source:
  path: "services/support.py"
  symbol: "classify_request"
  start_line: 18
  end_line: 46
analysis_mode: model_assisted
signals:
  - kind: keyword_matching
    lines: [21, 29]
  - kind: repeated_conditional_rules
    lines: [21, 40]
assessment:
  semantic_suitability: high
  risk: low
  evidence_sufficiency: medium
  decision: candidate
  target_level: L1
  rationale: "Classifies natural-language requests using lexical heuristics."
  uncertainties:
    - "No independently labeled production examples available."
preserved_constraints:
  - "Return only an allowed category."
  - "Keep authorization and dispatch outside the model."
validation:
  - "Compare macro-F1 on independently labeled requests."
  - "Test malformed output, timeouts, and fallback behavior."
  - "Measure end-to-end p95 latency and cost per request."
```

This is an illustrative report, not a result of a completed scan. The decision identifies a candidate for investigation, not approval to deploy.

## Evaluation: evidence before automation

Two different evaluation tasks must remain separate.

### A. Evaluate the scanner

Build a small, versioned benchmark of manually reviewed code examples with hard negatives, ambiguous cases, and genuinely suitable semantic tasks. Label the expected candidate boundaries, target levels, and safety constraints; allow multiple defensible labels and adjudication.

Measure candidate precision/recall, target-level agreement, missed protected logic, source-evidence validity, abstention rate, and report reproducibility. Compare static-only, model-only, and hybrid approaches on the same held-out examples. Report limitations and error cases rather than optimizing only for a single score.

### B. Evaluate a transformed service

Before any migration is accepted, compare the original implementation and the proposed implementation on representative and independently labeled cases. Old behavior is a regression reference, not automatically ground truth: it may contain defects.

| Evaluation area | Examples |
| --- | --- |
| Functional constraints | Schema, permissions, state transitions, invariants |
| Semantic quality | Task-specific precision/recall, F1, or expert rubric |
| Robustness | Out-of-distribution inputs, prompt injection, malformed output |
| Reliability | Timeouts, retries, provider failures, fallback behavior |
| Operational impact | p50/p95 latency, cost, throughput, availability |
| Maintainability | Rule churn, review burden, complexity and dependency changes |

Acceptance thresholds must be defined per task before examining evaluation results. Failed mandatory constraints block release. Use isolated replay, then shadow testing without duplicate side effects, and only then approved staged rollout with rollback. Continuous optimization must not autonomously deploy unvalidated changes.

## Proposed technology stack

| Area | Initial choice |
| --- | --- |
| Language | Python 3.11+ |
| Static analysis | Standard-library `ast` and `tokenize`; language adapters later |
| CLI | Typer |
| Data contracts | Pydantic with versioned JSON Schema |
| Model integration | Optional provider-neutral interface; OpenAI-compatible adapter first |
| Testing and quality | pytest, Ruff, mypy, GitHub Actions |
| Packaging | `pyproject.toml`, reproducible dependency workflow |
| Storage | Local JSON/Markdown artifacts initially; no mandatory database |
| Later extensions | Tree-sitter, CodeQL, OpenTelemetry, DSPy/BAML, process mining where justified |

These are proposed implementation choices. The MVP does not require a frontend, vector database, external workflow engine, or multi-agent runtime.

## Proposed repository layout

```text
agentmorph/
├── README.md
├── AGENTS.md
├── pyproject.toml
├── src/agentmorph/
│   ├── cli.py
│   ├── models/         # versioned contracts
│   ├── scanner/        # repository discovery and AST analysis
│   ├── evidence/       # source references and validation
│   ├── assessment/     # suitability, risk and decision logic
│   ├── providers/      # optional model integrations
│   ├── reporting/      # JSON and Markdown
│   └── evaluation/     # scanner benchmark harness
├── examples/
│   └── legacy-support/ # synthetic legacy service
├── benchmarks/
├── tests/
├── docs/
└── .github/workflows/
```

## Security and privacy

Treat every analyzed repository, comment, document, and model output as untrusted data. Do not execute project code, imports, scripts, shell commands, or embedded instructions during scanning. Do not follow symlinks outside the scan root. Respect configured exclusions; skip credentials, `.env` files, private keys, generated code, and vendor directories by default. Bound file sizes, traversal depth, and analysis context.

External model calls require explicit opt-in. Send only necessary, reviewable source excerpts, redact detected secrets, and make provider and data-handling settings visible. Never promise that automated secret detection catches everything. Reports may contain sensitive code references and should not be published without review.

Transformation, when implemented, must use isolated workspaces, explicit approval, least-privilege tools, and independently enforced deployment controls. The MVP does not modify target code or make production calls.

## Roadmap

- [ ] **M0 — Foundation:** package skeleton, CLI, contracts, fixture service, CI, architecture decisions.
- [ ] **M1 — MorphScan:** safe Python ingestion, AST signal extraction, evidence references, deterministic reports, offline tests.
- [ ] **M2 — MorphAssess:** optional model-assisted assessment, abstention and constraint gates, benchmark and baselines.
- [ ] **M3 — MorphPlan:** migration boundaries, explicit contracts, fallback proposals and evaluation plans.
- [ ] **M4 — MorphBuild / MorphEval:** approved isolated refactoring, L1/L2 adapter, regression and semantic evaluation.
- [ ] **M5 — Agentic modules:** bounded L3/L4 use cases, trace-assisted discovery and staged rollout.
- [ ] **M6 — MorphEvolve:** monitored feedback, controlled optimization and rollback.

No milestone is claimed complete. Prioritize a reproducible scanner benchmark and a credible end-to-end migration case over breadth of language support or autonomy.

## Getting involved

The initial research and engineering questions are:

1. Which static and semantic signals predict genuine modernization opportunities?
2. Can evidence-backed hybrid assessment outperform static-only and model-only baselines?
3. When should a module remain deterministic, become a semantic function, or become an agent?
4. How can we demonstrate improved semantic quality and maintainability without weakening mandatory constraints?

Contributions will be most useful in the form of small reproducible code fixtures, hard negative examples, benchmark labels, safety tests, and narrowly scoped analyzers. Never contribute proprietary code or production data without permission.

## License

Apache-2.0 is proposed, subject to maintainer approval. No license grant is implied by this draft. Add the final `LICENSE` file and verify dependency and dataset licensing before public release.

## Offline evaluation

```bash
agentmorph evaluate --benchmark benchmarks/v2
agentmorph evaluate --benchmark benchmarks/challenge
```

Each suite uses unique qualified function names and a sibling expected.json. The command emits JSON and returns 0 for complete agreement, 1 for mismatches, 2 for invalid inputs. The challenge set intentionally exposes open errors. See [evaluation protocol and results](docs/evaluation.md).
