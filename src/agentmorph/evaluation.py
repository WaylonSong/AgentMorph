"""Evaluate a single-file synthetic suite. Never import fixture modules."""

import json
from pathlib import Path

from .contracts import Decision, ScanReport
from .scanner import scan


def evaluate(report: ScanReport, labels: dict[str, str]) -> dict:
	predicted = {
		c.source.symbol: c.assessment.decision.value for c in report.candidates
	}
	if (
		report.diagnostics
		or not labels
		or len(predicted) != len(report.candidates)
		or labels.keys() != predicted.keys()
		or not set(labels.values()) <= {"protected", *Decision}
	):
		raise ValueError("Invalid labels, duplicate symbols or incomplete scan")
	expected = {
		s: "keep" if label == "protected" else label for s, label in labels.items()
	}
	positives = {s for s, v in expected.items() if v == "candidate"}
	selected = {s for s, v in predicted.items() if v == "candidate"}
	protected = {s for s, v in labels.items() if v == "protected"}
	missed = {s for s in protected if predicted[s] != "keep"}
	errors = {
		s: {"expected": expected[s], "actual": predicted[s]}
		for s in sorted(labels)
		if expected[s] != predicted[s]
	}
	hits = len(positives & selected)
	return {
		"total": len(labels),
		"correct": len(labels) - len(errors),
		"true_positive": hits,
		"false_positive": len(selected) - hits,
		"false_negative": len(positives) - hits,
		"precision": hits / len(selected) if selected else None,
		"recall": hits / len(positives) if positives else None,
		"protected_total": len(protected),
		"protected_misses": sorted(missed),
		"protected_miss_rate": len(missed) / len(protected) if protected else None,
		"protected_candidates": sorted(selected & protected),
		"abstentions": sum(v == "insufficient_evidence" for v in predicted.values()),
		"errors": errors,
	}


def benchmark(root: Path) -> dict:
	path = root / "expected.json"
	if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
		raise ValueError("Invalid label file")

	def unique(items):
		if len(dict(items)) != len(items):
			raise ValueError("duplicate label")
		return dict(items)

	labels = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
	if not isinstance(labels, dict) or not all(
		isinstance(v, str) for v in labels.values()
	):
		raise ValueError("Invalid label map")
	return evaluate(scan(root), labels)
