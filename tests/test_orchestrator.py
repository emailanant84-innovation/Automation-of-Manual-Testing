from pathlib import Path

from app.models import AnalysisInput
from app.orchestrator import AnalysisOrchestrator


def test_analysis_generates_report(tmp_path: Path) -> None:
    orchestrator = AnalysisOrchestrator(output_dir=tmp_path)
    payload = AnalysisInput(
        requirements_text="REQ-1: add two numbers\nREQ-2: reject non-numeric values",
        code_text="""
def add(a, b):
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise TypeError('numeric only')
    return a + b
""",
        context_documents=[],
    )

    report = orchestrator.run(payload)

    assert len(report.matches) == 2
    assert report.output_path is not None
    assert report.output_path.exists()
