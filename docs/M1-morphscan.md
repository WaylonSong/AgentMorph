# M0/M1 — MorphScan implementation plan

Status: Proposed. See root CODEX_HANDOFF.md for constraints and definition of done.

| Task | Deliverable | Dependency |
|---|---|---|
| T01 | Inspect repository, Git and environment; reconcile docs | None |
| T02 | pyproject, src layout, CI, fixture package | T01 |
| T03 | Pydantic contracts: SourceRef, Signal, Candidate, Assessment, Diagnostic, ScanReport | T02 |
| T04 | RepositoryWalker: exclusions, symlink boundary, size limits | T03 |
| T05 | PythonAnalyzer: symbol discovery, regex/keyword/branch signals, protected indicators | T03 |
| T06 | Evidence validation, deterministic candidate decisions and stable ordering | T04/T05 |
| T07 | JSON+Markdown renderers, CLI, safe output path | T06 |
| T08 | Positive/negative/ambiguous/security fixtures, expected labels | T03 |
| T09 | Unit/CLI integration, actual scan, lint/typecheck, CI | T07/T08 |
| T10 | Update README quickstart and actual project state | T09 |

Suggested test cases: nested methods and duplicate symbol names, invalid Python, non-UTF-8 sources, symlinks outside root, .env exclusion, no execution of malicious import or comment, no network, determinism across repeated scans, out-of-range evidence, invalid output directory, false positive for regex validation and transaction/authorization protection.

Proposed command: `agentmorph scan ./examples/legacy-support --offline --output ./reports`. Do not advertise as available until executed successfully. Reports must distinguish verified observations from uncertain inferences. M1 completion does not imply validated semantic classification.
