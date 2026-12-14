# MorphScan offline evaluation

Each synthetic suite is a directory of UTF-8 Python sources and one expected.json mapping unique qualified symbols to candidate, keep, review_required, insufficient_evidence or protected. The last label expects keep and marks the protection subset. Do not merge suites with duplicate symbols. Scan diagnostics, missing cases, extra symbols or ambiguous keys invalidate scoring.

Candidate precision is TP / (TP + FP). Recall is TP / (TP + FN). Undefined ratios are null. Protection misses include any protected case without keep, even abstentions. Protected candidates are reported separately. The report compares decisions, not whether the reason for a keep was correct.

| Suite | Agreement | TP / FP / FN | Precision | Recall | Protection misses | Protected candidates |
|---|---:|---:|---:|---:|---:|---:|
| v2 before, 0016da4 | 7/17 | 2 / 5 / 3 | 28.6% | 40% | 4/6 | 2 |
| v2 after | 17/17 | 5 / 0 / 0 | 100% | 100% | 0/6 | 0 |
| Challenge after | 5/8 | 2 / 1 / 1 | 66.7% | 66.7% | 1/3 | 0 |

The v2 suite informed rule changes. The challenge cases were authored after tuning by the same developer. Neither suite estimates performance on independent repositories. The v1 examples remain in pytest.

## Open errors

- protocol uses dictionary keys for deterministic protocol handling. The name message led to a false candidate.
- queue routes human tickets. An unfamiliar variable name triggered abstention.
- visible compares creator identity. The scanner abstained and missed the ownership rule.

Next, model collection types and provenance, distinguish ownership predicates and assess on independently labeled repositories. Keep protection decisions deterministic and retain separate held-out examples before tuning again.
