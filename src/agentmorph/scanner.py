import os
import stat
import warnings
from itertools import islice
from pathlib import Path

from .analyzer import analyze
from .contracts import Candidate, Diagnostic, ScanReport, Severity

MAX_BYTES = 256 * 1024
MAX_ENTRIES = 10000
MAX_TOTAL = 16 * 1024 * 1024
SKIP = {
	"vendor",
	"venv",
	"node_modules",
	"generated",
	"build",
	"dist",
	"__pycache__",
	"site-packages",
	"third_party",
}


def scan(root: Path) -> ScanReport:
	candidates: list[Candidate] = []
	issues: list[Diagnostic] = []
	files = total = 0
	remaining = MAX_ENTRIES

	def warn(path: str, code: str) -> None:
		issues.append(Diagnostic(path=path, code=code))

	def walk(fd: int, prefix: str, depth: int) -> None:
		nonlocal remaining, files, total
		with os.scandir(fd) as entries:
			names = list(islice((e.name for e in entries), remaining + 1))
		if len(names) > remaining or depth > 24:
			warn(prefix or ".", "traversal_limit")
			return
		remaining -= len(names)
		for name in sorted(names):
			low = name.lower()
			if (
				low.startswith(".")
				or low in SKIP
				or any(
					k in low
					for k in (
						"secret",
						"credential",
						"private_key",
						"api_key",
						"generated",
						"_pb2.",
						"password",
					)
				)
			):
				continue
			path = prefix + name
			if os.fsencode(path).decode("utf8", "replace") != path:
				warn(prefix or ".", "invalid_filename")
				continue
			try:
				mode = os.stat(name, dir_fd=fd, follow_symlinks=False).st_mode
				if stat.S_ISLNK(mode):
					warn(path, "symlink_skipped")
				elif stat.S_ISDIR(mode):
					child = os.open(
						name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd
					)
					try:
						walk(child, path + "/", depth + 1)
					finally:
						os.close(child)
				elif stat.S_ISREG(mode) and low.endswith(".py"):
					with os.fdopen(
						os.open(
							name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd
						),
						"rb",
					) as stream:
						if os.fstat(stream.fileno()).st_size > MAX_BYTES:
							warn(path, "file_limit")
							continue
						if total >= MAX_TOTAL:
							warn(path, "byte_budget")
							continue
						data = stream.read(min(MAX_TOTAL - total, MAX_BYTES) + 1)
					total += len(data)
					if len(data) > MAX_BYTES or total > MAX_TOTAL:
						warn(path, "byte_budget")
						continue
					source = (
						data.decode("utf-8-sig")
						.replace("\r\n", "\n")
						.replace("\r", "\n")
					)
					if (
						"generated" in source[:256].lower()
						and "do not edit" in source[:256].lower()
					):
						continue
					with warnings.catch_warnings():
						warnings.simplefilter("ignore")
						candidates.extend(analyze(path, source))
					files += 1
			except (
				SyntaxError,
				UnicodeError,
				ValueError,
				RecursionError,
				OSError,
			) as exc:
				issues.append(
					Diagnostic(
						path=path, code=type(exc).__name__, severity=Severity.ERROR
					)
				)

	fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
	try:
		walk(fd, "", 0)
	finally:
		os.close(fd)
	return ScanReport(
		files_scanned=files,
		candidates=tuple(
			sorted(candidates, key=lambda c: (c.source.path, c.source.start, c.id))
		),
		diagnostics=tuple(issues),
	)
