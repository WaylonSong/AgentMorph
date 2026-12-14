import argparse
from pathlib import Path
from urllib.parse import quote

from .contracts import ScanReport
from .scanner import scan


def markdown(report: ScanReport) -> str:
	lines = [
		"# MorphScan",
		"",
		f"Python files parsed: {report.files_scanned}. Static inferences require human validation.",
		"",
		"## Findings",
		"",
	]
	for c in report.candidates:
		r = c.source
		evidence = ", ".join(f"{s.kind} L{s.line}" for s in c.signals) or "none"
		lines.extend(
			[
				f"### `{r.symbol}` — {c.assessment.decision.value}",
				"",
				f"Source: `{quote(r.path)}:{r.start}-{r.end}`",
				"",
				f"Observed: {evidence}",
				"",
				f"Inference: {c.assessment.reason}",
				"",
			]
		)
	lines.extend(["## Diagnostics", ""])
	lines.extend(
		f"- {d.severity} `{quote(d.path)}` {d.code}" for d in report.diagnostics
	)
	return "\n".join(lines) + "\n"


def main() -> None:
	parser = argparse.ArgumentParser(prog="agentmorph")
	sub = parser.add_subparsers(required=True).add_parser("scan")
	sub.add_argument("root", type=Path)
	sub.add_argument("--offline", action="store_true", required=True)
	sub.add_argument(
		"--output", type=Path, required=True, help="New directory outside target"
	)
	args = parser.parse_args()
	try:
		if args.root.is_symlink():
			parser.error("refusing symlink root")
		root = args.root.resolve(strict=True)
		out = args.output.resolve()
		if out.is_relative_to(root) or args.output.is_symlink() or out.exists():
			parser.error("use a new output directory outside target")
		report = scan(root)
		out.mkdir(mode=0o700, parents=True, exist_ok=False)
		for name, content in [
			("report.json", report.model_dump_json(indent=2) + "\n"),
			("report.md", markdown(report)),
		]:
			with (out / name).open("x", encoding="utf8") as f:
				f.write(content)
			print(out / name)
	except (OSError, RuntimeError) as exc:
		parser.error(type(exc).__name__)
