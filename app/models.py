from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class Requirement:
    req_id: str
    text: str


@dataclass(slots=True)
class RequirementMatch:
    requirement: Requirement
    score: float
    matched_code_sections: list[str] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)
    improvement_suggestions: list[str] = field(default_factory=list)
    mandatory_test_cases: list[str] = field(default_factory=list)


@dataclass(slots=True)
class AnalysisInput:
    requirements_text: str
    code_text: str
    context_documents: list[Path] = field(default_factory=list)


@dataclass(slots=True)
class AnalysisReport:
    matches: list[RequirementMatch]
    overall_summary: str
    global_risks: list[str]
    output_path: Path | None = None
