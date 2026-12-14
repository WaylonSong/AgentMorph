import ast
from pathlib import Path

import agentmorph


def test_package_installed():
	assert agentmorph.__name__ == "agentmorph"


def test_fixture_boundaries():
	root = Path(__file__).resolve().parents[1]
	source = (root / "examples/legacy-support/support.py").read_text(encoding="utf-8")
	functions = [
		n.name for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)
	]
	assert functions == ["classify_request", "can_dispatch"]
