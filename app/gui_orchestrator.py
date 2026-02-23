from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext

from .models import AnalysisInput
from .orchestrator import AnalysisOrchestrator


class GUIOrchestrator(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Offline Requirements-to-Code Analyzer")
        self.geometry("1200x780")

        self.context_files: list[Path] = []
        self.analysis_orchestrator = AnalysisOrchestrator()

        self._build_layout()

    def _build_layout(self) -> None:
        tk.Label(self, text="Requirements Input", font=("Arial", 12, "bold")).pack(anchor="w", padx=8, pady=(8, 2))
        self.requirements_input = scrolledtext.ScrolledText(self, height=11, wrap=tk.WORD)
        self.requirements_input.pack(fill="both", expand=False, padx=8)

        tk.Label(self, text="Code Input", font=("Arial", 12, "bold")).pack(anchor="w", padx=8, pady=(8, 2))
        self.code_input = scrolledtext.ScrolledText(self, height=15, wrap=tk.NONE)
        self.code_input.pack(fill="both", expand=False, padx=8)

        controls = tk.Frame(self)
        controls.pack(fill="x", padx=8, pady=10)

        tk.Button(controls, text="Add Context Documents", command=self._pick_context_files).pack(side="left")
        tk.Button(controls, text="Run Analysis", command=self._run_analysis, bg="#2d6cdf", fg="white").pack(side="left", padx=8)

        self.context_label = tk.Label(controls, text="No context documents selected.")
        self.context_label.pack(side="left", padx=12)

        tk.Label(self, text="Analysis Results", font=("Arial", 12, "bold")).pack(anchor="w", padx=8)
        self.results = scrolledtext.ScrolledText(self, height=18, wrap=tk.WORD)
        self.results.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def _pick_context_files(self) -> None:
        selected = filedialog.askopenfilenames(
            title="Choose contextual documents",
            filetypes=[("Text Files", "*.txt *.md *.rst *.log *.csv *.json *.yaml *.yml"), ("All Files", "*.*")],
        )
        if selected:
            self.context_files = [Path(item) for item in selected]
            self.context_label.configure(text=f"{len(self.context_files)} context document(s) selected")

    def _run_analysis(self) -> None:
        requirements = self.requirements_input.get("1.0", tk.END).strip()
        code = self.code_input.get("1.0", tk.END).strip()

        if not requirements or not code:
            messagebox.showerror("Missing Inputs", "Please provide both requirements and code content.")
            return

        payload = AnalysisInput(
            requirements_text=requirements,
            code_text=code,
            context_documents=self.context_files,
        )
        report = self.analysis_orchestrator.run(payload)

        global_risks = [f"- {risk}" for risk in report.global_risks] or ["- None"]
        report_text = [
            report.overall_summary,
            "\nGlobal Risks:",
            *global_risks,
            "\nRequirement Breakdown:",
        ]

        for match in report.matches:
            matched_sections = [f"    - {sec}" for sec in match.matched_code_sections] or ["    - No match"]
            gaps = [f"    - {g}" for g in match.gaps] or ["    - None"]
            tests = [f"    - {t}" for t in match.mandatory_test_cases]
            report_text.extend(
                [
                    f"\n[{match.requirement.req_id}] {match.requirement.text}",
                    f"  Score: {match.score:.2f}",
                    "  Matched Code Sections:",
                    *matched_sections,
                    "  Gaps:",
                    *gaps,
                    "  Mandatory Tests:",
                    *tests,
                ]
            )

        if report.output_path:
            report_text.append(f"\nDetailed report written to: {report.output_path}")

        self.results.delete("1.0", tk.END)
        self.results.insert(tk.END, "\n".join(report_text))


def launch_gui() -> None:
    app = GUIOrchestrator()
    app.mainloop()
