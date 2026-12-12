"""Glossary loading and term matching.

The glossary keeps key words consistent: if a sentence contains a glossary
term, the translation must use the agreed word on the other side.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@dataclass(frozen=True)
class Term:
    so: str
    en: str
    note: str | None = None

    def source(self, direction: str) -> str:
        return self.so if direction == "so-en" else self.en

    def target(self, direction: str) -> str:
        return self.en if direction == "so-en" else self.so


def load_glossary(path: Path | None = None) -> list[Term]:
    path = path or DATA_DIR / "glossary.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Term(t["so"], t["en"], t.get("note")) for t in raw["terms"]]


def normalize(text: str) -> str:
    """Lowercase, drop punctuation and squeeze spaces, so lookups are forgiving."""
    text = re.sub(r"[^\w\s']", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def _stem_match(word: str, term: str) -> bool:
    # Somali adds suffixes for the definite article (arday -> ardayda,
    # jaamacad -> jaamacadda), so accept a few letters of suffix after a term.
    return word == term or (len(term) >= 4 and word.startswith(term) and len(word) - len(term) <= 3)


def find_terms(text: str, glossary: list[Term], direction: str) -> list[Term]:
    """Return the glossary terms that appear in the text, longest terms first."""
    norm = normalize(text)
    words = norm.split()
    found: list[Term] = []
    for term in sorted(glossary, key=lambda t: -len(t.source(direction))):
        src = normalize(term.source(direction))
        if " " in src:
            hit = f" {src} " in f" {norm} "
        else:
            hit = any(_stem_match(w, src) for w in words)
        if hit and term not in found:
            found.append(term)
    return found
