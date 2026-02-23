from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .models import AnalysisReport


class ReportOrchestrator:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def write_report(self, report: AnalysisReport) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = self.output_dir / f"analysis_report_{timestamp}.md"

        lines: list[str] = [
            "# Requirements vs Code Analysis Report",
            "",
            f"## Overall Summary\n{report.overall_summary}",
            "",
            "## Global Risks",
        ]
        lines.extend([f"- {risk}" for risk in report.global_risks] or ["- No global risks detected."])

        lines.append("\n## Requirement-wise Analysis")
        for match in report.matches:
            lines.extend(
                [
                    f"\n### {match.requirement.req_id}",
                    f"**Requirement**: {match.requirement.text}",
                    f"**Traceability Score**: {match.score:.2f}",
                    "**Matched Code Sections**:",
                ]
            )
            lines.extend([f"- {item}" for item in match.matched_code_sections] or ["- No strong match found."])
            lines.append("**Gaps**:")
            lines.extend([f"- {gap}" for gap in match.gaps] or ["- No obvious gaps."])
            lines.append("**Improvement Suggestions**:")
            lines.extend([f"- {s}" for s in match.improvement_suggestions])
            lines.append("**Mandatory Test Cases**:")
            lines.extend([f"- {t}" for t in match.mandatory_test_cases])

        path.write_text("\n".join(lines), encoding="utf-8")
        report.output_path = path
        return path
