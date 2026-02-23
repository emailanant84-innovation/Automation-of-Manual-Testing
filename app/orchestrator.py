from __future__ import annotations

from pathlib import Path

from .analysis_engine import RequirementCodeAnalyzer
from .models import AnalysisInput, AnalysisReport
from .parsers import aggregate_context, parse_requirements
from .report_orchestrator import ReportOrchestrator


class AnalysisOrchestrator:
    def __init__(self, output_dir: Path | None = None) -> None:
        self.analyzer = RequirementCodeAnalyzer()
        self.report_writer = ReportOrchestrator(output_dir=output_dir or Path("outputs"))

    def run(self, payload: AnalysisInput) -> AnalysisReport:
        requirements = parse_requirements(payload.requirements_text)
        context_text = aggregate_context(payload.context_documents)
        matches = self.analyzer.analyze(requirements=requirements, code_text=payload.code_text, context_text=context_text)

        scores = [m.score for m in matches] or [0.0]
        avg_score = sum(scores) / len(scores)
        overall = (
            f"Analyzed {len(matches)} requirements. Average traceability score: {avg_score:.2f}. "
            "Higher scores imply stronger requirement-code alignment."
        )

        global_risks: list[str] = []
        if avg_score < 0.3:
            global_risks.append("Overall implementation appears weakly aligned to the provided requirements.")
        if any(m.score < 0.22 for m in matches):
            global_risks.append("One or more requirements are missing direct, testable implementation evidence.")

        report = AnalysisReport(matches=matches, overall_summary=overall, global_risks=global_risks)
        self.report_writer.write_report(report)
        return report
