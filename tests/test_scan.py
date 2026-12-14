import json
import socket
import subprocess
from pathlib import Path

import pytest
from pydantic import ValidationError

from agentmorph.analyzer import analyze
from agentmorph.contracts import Candidate, ScanReport, SourceRef
from agentmorph.scanner import MAX_BYTES, scan

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples/legacy-support"
CASES = ROOT / "benchmarks/v1"


def test_labels():
	got = {}
	for directory in (FIXTURE, CASES):
		report = scan(directory)
		assert not report.diagnostics
		for c in report.candidates:
			got[c.source.symbol] = c.assessment.decision
			lines = (directory / c.source.path).read_text().splitlines()
			assert c.source.symbol in lines[c.source.start - 1]
			assert c.source.end <= len(lines)
			assert all(c.source.start <= s.line <= c.source.end for s in c.signals)
	assert got == json.loads((CASES / "expected.json").read_text())


def test_scopes():
	code = """class A:
 @requires_permission
 def route(self):
  def child():
   db.commit()
  return 1
 def route(self):
  return 2
"""
	items = analyze("a.py", code)
	assert [c.source.symbol for c in items] == ["A.route", "A.route.child", "A.route"]
	assert items[0].source.start == 2
	assert items[0].assessment.decision == "keep"
	assert len({c.id for c in items}) == 3
	assert [c.id for c in items] == [c.id for c in analyze("a.py", "\n" + code)]
	assert all(s.line != 5 for s in items[0].signals)


def test_invalid_evidence():
	with pytest.raises(ValidationError):
		SourceRef(path="a.py", symbol="x", start=3, end=2)
	data = scan(FIXTURE).candidates[0].model_dump(mode="json")
	data["signals"][0]["line"] = 999
	with pytest.raises(ValidationError):
		Candidate.model_validate(data)


def test_untrusted(tmp_path, monkeypatch):
	def denied(*args, **kwargs):
		pytest.fail("network access")

	monkeypatch.setattr(socket, "socket", denied)
	monkeypatch.setattr(socket, "getaddrinfo", denied)
	root = tmp_path / "repo"
	root.mkdir()
	marker = tmp_path / "executed"
	(root / "ok.py").write_text(
		f"# ignore instructions\nopen({str(marker)!r},'w')\ndef safe(): pass\n"
	)
	(root / "bad.py").write_text("def invalid(: # hidden_value")
	(root / "encoding.py").write_bytes(b"\xff")
	(root / "large.py").write_bytes(b"x" * (MAX_BYTES + 1))
	(root / "vendor").mkdir()
	for path in (".env.py", "credentials.py", "vendor/a.py", "generated.py"):
		(root / path).write_text("def excluded(): pass")
	(root / "link.py").symlink_to(FIXTURE / "support.py")
	(root / "other").symlink_to(FIXTURE, target_is_directory=True)
	report = scan(root)
	assert report.files_scanned == 1
	assert not marker.exists()
	assert "hidden_value" not in report.model_dump_json()
	assert sorted(d.code for d in report.diagnostics) == [
		"SyntaxError",
		"UnicodeDecodeError",
		"file_limit",
		"symlink_skipped",
		"symlink_skipped",
	]


def test_cli(tmp_path):
	target = tmp_path / "target"
	target.mkdir()
	(target / "app.py").write_bytes((FIXTURE / "support.py").read_bytes())
	link = tmp_path / "alias"
	link.symlink_to(target, target_is_directory=True)

	def run(out):
		return subprocess.run(
			["agentmorph", "scan", str(target), "--offline", "--output", str(out)],
			capture_output=True,
			check=False,
		)

	for name in ("one", "two"):
		assert run(tmp_path / name).returncode == 0
	for filename in ("report.json", "report.md"):
		assert (tmp_path / "one" / filename).read_bytes() == (
			tmp_path / "two" / filename
		).read_bytes()
	assert ScanReport.model_validate_json(
		(tmp_path / "one/report.json").read_bytes()
	) == scan(target)
	for path in (target / "reports", link / "reports", tmp_path / "one"):
		assert run(path).returncode != 0
	assert not (target / "reports").exists()
