from enum import StrEnum
from pathlib import PurePosixPath
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Contract(BaseModel):
	model_config = ConfigDict(extra="forbid", frozen=True)


class Decision(StrEnum):
	KEEP = "keep"
	CANDIDATE = "candidate"
	REVIEW = "review_required"
	ABSTAIN = "insufficient_evidence"


class Severity(StrEnum):
	WARNING = "warning"
	ERROR = "error"


class SourceRef(Contract):
	path: str = Field(min_length=1)
	symbol: str = Field(min_length=1)
	start: int = Field(ge=1)
	end: int

	@model_validator(mode="after")
	def valid(self) -> Self:
		path = PurePosixPath(self.path)
		if path.is_absolute() or ".." in path.parts or self.end < self.start:
			raise ValueError("invalid source reference")
		return self


class Signal(Contract):
	kind: Literal["keyword", "regex", "branch", "protected", "calculation", "call"]
	line: int = Field(ge=1)


class Assessment(Contract):
	decision: Decision
	reason: str
	sufficient: bool


class Candidate(Contract):
	id: str
	source: SourceRef
	signals: tuple[Signal, ...]
	assessment: Assessment

	@model_validator(mode="after")
	def within_symbol(self) -> Self:
		if any(
			not self.source.start <= s.line <= self.source.end for s in self.signals
		):
			raise ValueError("evidence outside symbol")
		return self


class Diagnostic(Contract):
	path: str
	code: str
	severity: Severity = Severity.WARNING


class ScanReport(Contract):
	schema_version: Literal["1.0"] = "1.0"
	files_scanned: int = Field(ge=0)
	candidates: tuple[Candidate, ...]
	diagnostics: tuple[Diagnostic, ...]
