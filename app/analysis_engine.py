from __future__ import annotations

import ast
import math
import re
from collections import Counter

from .models import Requirement, RequirementMatch


class RequirementCodeAnalyzer:
    """Offline analyzer using only built-in Python algorithms.

    Uses token TF-IDF + cosine similarity + AST section extraction.
    """

    def __init__(self, similarity_threshold: float = 0.18) -> None:
        self.similarity_threshold = similarity_threshold

    def analyze(
        self,
        requirements: list[Requirement],
        code_text: str,
        context_text: str = "",
    ) -> list[RequirementMatch]:
        code_sections = self._extract_code_sections(code_text)
        code_corpus = [f"{title}\n{content}" for title, content in code_sections]
        if not code_corpus:
            code_corpus = [code_text or ""]
            code_sections = [("whole_code", code_text)]

        req_tokens = [self._tokenize(r.text) for r in requirements]
        code_tokens = [self._tokenize(c) for c in code_corpus]
        similarities = self._tfidf_similarity(req_tokens, code_tokens)

        matches: list[RequirementMatch] = []
        context_keywords = self._keywords(context_text)
        code_keywords = self._keywords(code_text)

        for idx, requirement in enumerate(requirements):
            row = similarities[idx]
            ranked = sorted(enumerate(row), key=lambda pair: pair[1], reverse=True)
            top_idx, top_score = ranked[0]

            section_hits = [
                f"{code_sections[i][0]} (score={score:.2f})"
                for i, score in ranked[:3]
                if score >= self.similarity_threshold
            ]

            gaps = self._detect_gaps(requirement.text, top_score, code_keywords, context_keywords)
            suggestions = self._build_suggestions(requirement.text, gaps)
            tests = self._build_test_cases(requirement.text, top_score)

            matches.append(
                RequirementMatch(
                    requirement=requirement,
                    score=float(top_score),
                    matched_code_sections=section_hits,
                    gaps=gaps,
                    improvement_suggestions=suggestions,
                    mandatory_test_cases=tests,
                )
            )

        return matches

    def _extract_code_sections(self, code_text: str) -> list[tuple[str, str]]:
        sections: list[tuple[str, str]] = []
        try:
            tree = ast.parse(code_text)
        except SyntaxError:
            chunks = re.split(r"\n\s*\n", code_text)
            return [(f"chunk_{i+1}", chunk) for i, chunk in enumerate(chunks) if chunk.strip()][:25]

        lines = code_text.splitlines()
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                start = getattr(node, "lineno", 1) - 1
                end = getattr(node, "end_lineno", start + 1)
                body = "\n".join(lines[start:end])
                sections.append((f"{node.__class__.__name__}:{node.name}", body))

        if not sections:
            return [("module", code_text)]
        return sections

    def _tokenize(self, text: str) -> list[str]:
        return re.findall(r"[a-z][a-z0-9_\-]{1,}", text.lower())

    def _tfidf_similarity(self, req_docs: list[list[str]], code_docs: list[list[str]]) -> list[list[float]]:
        all_docs = req_docs + code_docs
        df: Counter[str] = Counter()
        for doc in all_docs:
            df.update(set(doc))

        total_docs = len(all_docs)

        def tfidf_vector(tokens: list[str]) -> dict[str, float]:
            tf = Counter(tokens)
            vec: dict[str, float] = {}
            for term, count in tf.items():
                idf = math.log((1 + total_docs) / (1 + df[term])) + 1.0
                vec[term] = count * idf
            return vec

        req_vecs = [tfidf_vector(doc) for doc in req_docs]
        code_vecs = [tfidf_vector(doc) for doc in code_docs]

        matrix: list[list[float]] = []
        for r_vec in req_vecs:
            row: list[float] = []
            for c_vec in code_vecs:
                row.append(self._cosine_dict(r_vec, c_vec))
            matrix.append(row)
        return matrix

    def _cosine_dict(self, v1: dict[str, float], v2: dict[str, float]) -> float:
        common = set(v1) & set(v2)
        numerator = sum(v1[t] * v2[t] for t in common)
        denom_left = math.sqrt(sum(x * x for x in v1.values()))
        denom_right = math.sqrt(sum(x * x for x in v2.values()))
        if denom_left == 0 or denom_right == 0:
            return 0.0
        return numerator / (denom_left * denom_right)

    def _keywords(self, text: str, top_n: int = 40) -> set[str]:
        words = re.findall(r"[A-Za-z][A-Za-z0-9_\-]{2,}", text.lower())
        counts = Counter(words)
        return {word for word, _ in counts.most_common(top_n)}

    def _detect_gaps(
        self,
        req_text: str,
        top_score: float,
        code_keywords: set[str],
        context_keywords: set[str],
    ) -> list[str]:
        req_keywords = self._keywords(req_text, top_n=15)
        missing = sorted(req_keywords - code_keywords)

        gaps: list[str] = []
        if top_score < self.similarity_threshold:
            gaps.append("Low semantic alignment between requirement and code implementation.")
        if missing:
            gaps.append(f"Potentially missing requirement terms in code: {', '.join(missing[:8])}.")
        if context_keywords:
            uncovered_context = req_keywords - context_keywords
            if uncovered_context:
                gaps.append(
                    f"Context docs may not fully justify implementation for: {', '.join(sorted(uncovered_context)[:8])}."
                )
        return gaps

    def _build_suggestions(self, req_text: str, gaps: list[str]) -> list[str]:
        suggestions = [
            "Add explicit function/class names that reflect requirement language for traceability.",
            "Include input validation and error-handling paths tied to this requirement.",
            "Add requirement ID references in docstrings or comments near implementation.",
        ]
        if any("Low semantic alignment" in g for g in gaps):
            suggestions.insert(0, f"Implement or refactor logic directly addressing: '{req_text}'.")
        return suggestions

    def _build_test_cases(self, req_text: str, score: float) -> list[str]:
        base = [
            f"Positive flow: verify expected behavior for requirement '{req_text}'.",
            "Negative flow: validate invalid/edge inputs are rejected with deterministic errors.",
            "Boundary checks: run min/max/empty/null-like input combinations.",
            "Regression check: ensure adjacent features still pass after update.",
        ]
        if score < self.similarity_threshold:
            base.append("Coverage gate: require new/updated unit tests before merge due to low traceability score.")
        return base
