# Offline Requirements-to-Code Analyzer

A modular Python application that:
1. Accepts requirements text and source code input.
2. Optionally ingests contextual documents (text-based attachments).
3. Performs offline AI-driven requirement-to-code traceability analysis.
4. Produces improvement suggestions and mandatory test cases.
5. Writes a detailed markdown report.

## Architecture

- `app/gui_orchestrator.py`: Tkinter GUI orchestrator for input capture, attachments, and process execution.
- `app/orchestrator.py`: Central workflow orchestration and summary risk generation.
- `app/analysis_engine.py`: Core analysis module (TF-IDF + cosine similarity + AST section extraction).
- `app/report_orchestrator.py`: Persists full analysis and test case recommendations.
- `app/parsers.py`: Requirement parsing and contextual document ingestion.
- `app/models.py`: Data contracts for analysis payloads and report objects.

## Why this satisfies the constraints

- **No external API usage**.
- **No forced external model download**.
- Uses open-source local algorithms implemented in pure Python (TF-IDF + cosine similarity) plus Python static analysis (`ast`).

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Input format recommendation

Requirements can be entered as:

```text
REQ-1: User can sign in with valid credentials
REQ-2: User sees clear error message for invalid login
3. Password reset link should be available
```

Context documents can be added via **Add Context Documents** button.

## Output

- On-screen requirement-by-requirement analysis.
- Detailed markdown file under `outputs/analysis_report_*.md`.
