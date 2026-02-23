from __future__ import annotations

import re
from pathlib import Path

from .models import Requirement


def parse_requirements(requirements_text: str) -> list[Requirement]:
    """Parse requirements text into structured requirement objects.

    Supports lines such as:
    - REQ-1: user can login
    - 1. user can login
    - user can login
    """
    lines = [line.strip() for line in requirements_text.splitlines() if line.strip()]
    requirements: list[Requirement] = []

    for idx, line in enumerate(lines, start=1):
        match = re.match(r"^(?P<id>(?:REQ[-_\s]?\d+|\d+))[\)\.:\-\s]+(?P<text>.+)$", line, flags=re.IGNORECASE)
        if match:
            req_id = match.group("id").upper().replace(" ", "-").replace("_", "-")
            text = match.group("text").strip()
        else:
            req_id = f"REQ-{idx}"
            text = line
        requirements.append(Requirement(req_id=req_id, text=text))
    return requirements


def load_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def aggregate_context(paths: list[Path]) -> str:
    chunks: list[str] = []
    for path in paths:
        try:
            content = load_text_file(path)
        except OSError:
            continue
        chunks.append(f"\n[Context Document: {path.name}]\n{content}\n")
    return "\n".join(chunks)
