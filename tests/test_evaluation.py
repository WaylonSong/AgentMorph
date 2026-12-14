import json
import subprocess
from pathlib import Path

import pytest

from agentmorph.evaluation import benchmark, evaluate
from agentmorph.scanner import scan

SUITE = Path(__file__).resolve().parents[1] / "benchmarks/v2"


def test_development_suite():
	result = benchmark(SUITE)
	assert result["total"] == 17
	assert result["correct"] == 17
	assert result["protected_total"] == 6
	assert result["true_positive"] == 5
	assert result["abstentions"] == 3


def test_missed_protection_and_undefined_recall(tmp_path):
	(tmp_path / "a.py").write_text(
		"def f(text):\n if 'aa' in text: return 1\n if 'bb' in text: return 2\n"
	)
	result = evaluate(scan(tmp_path), {"f": "protected"})
	assert result["protected_candidates"] == ["f"]
	assert result["protected_miss_rate"] == 1
	assert result["recall"] is None
	assert result["precision"] == 0


@pytest.mark.parametrize(
	"data", ["{}", '{"f":"bad"}', '{"f":"keep","f":"keep"}', '{"g":"keep"}']
)
def test_bad_labels(tmp_path, data):
	(tmp_path / "a.py").write_text("def f(): pass")
	(tmp_path / "expected.json").write_text(data)
	with pytest.raises(ValueError):
		benchmark(tmp_path)


def test_cli_mismatch(tmp_path):
	(tmp_path / "a.py").write_text("def f(): pass")
	(tmp_path / "expected.json").write_text('{"f":"candidate"}')
	run = subprocess.run(
		["agentmorph", "evaluate", "--benchmark", str(tmp_path)],
		capture_output=True,
		check=False,
	)
	assert run.returncode == 1
	assert json.loads(run.stdout)["false_negative"] == 1
