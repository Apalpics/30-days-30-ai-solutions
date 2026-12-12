"""Translation engine.

With an ANTHROPIC_API_KEY it asks Claude for a translation plus a short
explanation, and passes the matching glossary terms so key words stay
consistent. Without a key it runs in demo mode: a phrasebook lookup plus a
word-by-word glossary gloss, so the app always works offline.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .glossary import DATA_DIR, Term, find_terms, load_glossary, normalize

MODEL = "claude-sonnet-5-5"
DIRECTIONS = {"so-en": ("Somali", "English"), "en-so": ("English", "Somali")}


@dataclass
class Result:
    translation: str
    explanation: str
    direction: str
    mode: str  # "ai", "phrasebook" or "glossary"
    glossary: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def load_phrasebook(path: Path | None = None) -> list[dict]:
    path = path or DATA_DIR / "phrasebook.json"
    return json.loads(path.read_text(encoding="utf-8"))["phrases"]


def build_prompt(text: str, direction: str, terms: list[Term]) -> str:
    src, tgt = DIRECTIONS[direction]
    lines = [f"Translate this {src} text into {tgt}.", "", f"Text: {text}", ""]
    if terms:
        lines.append("Use these glossary translations exactly:")
        lines += [f"- {t.source(direction)} = {t.target(direction)}" for t in terms]
        lines.append("")
    lines += [
        "Reply with JSON only, in this shape:",
        '{"translation": "...", "explanation": "2 or 3 short sentences on grammar or word choice, for a learner"}',
    ]
    return "\n".join(lines)


def parse_reply(reply: str) -> tuple[str, str]:
    match = re.search(r"\{.*\}", reply, re.S)
    if not match:
        return reply.strip(), ""
    data = json.loads(match.group(0))
    return data.get("translation", "").strip(), data.get("explanation", "").strip()


class Translator:
    def __init__(self, api_key: str | None = None, client=None):
        self.glossary = load_glossary()
        self.phrasebook = load_phrasebook()
        self.api_key = api_key if api_key is not None else os.getenv("ANTHROPIC_API_KEY")
        self._client = client

    @property
    def ai_enabled(self) -> bool:
        return bool(self._client or self.api_key)

    def _client_or_new(self):
        if self._client is None:
            import anthropic

            self._client = anthropic.Anthropic(api_key=self.api_key)
        return self._client

    def translate(self, text: str, direction: str = "so-en") -> Result:
        text = text.strip()
        if direction not in DIRECTIONS:
            raise ValueError(f"direction must be one of {sorted(DIRECTIONS)}")
        if not text:
            raise ValueError("text is empty")
        terms = find_terms(text, self.glossary, direction)
        used = [{"source": t.source(direction), "target": t.target(direction), "note": t.note} for t in terms]

        if self.ai_enabled:
            msg = self._client_or_new().messages.create(
                model=MODEL,
                max_tokens=500,
                system="You are a careful Somali-English translator and language tutor.",
                messages=[{"role": "user", "content": build_prompt(text, direction, terms)}],
            )
            translation, explanation = parse_reply(msg.content[0].text)
            return Result(translation, explanation, direction, "ai", used)

        return self._demo(text, direction, used)

    def _demo(self, text: str, direction: str, used: list[dict]) -> Result:
        src_key, tgt_key = ("so", "en") if direction == "so-en" else ("en", "so")
        key = normalize(text)
        for p in self.phrasebook:
            if normalize(p[src_key]) == key:
                return Result(p[tgt_key], p.get("explain", ""), direction, "phrasebook", used)
        if used:
            gloss = ", ".join(f"{u['source']} = {u['target']}" for u in used)
            return Result(
                gloss,
                "Demo mode: this sentence is not in the phrasebook, so here are the glossary words it contains. "
                "Add an API key for full sentence translation.",
                direction,
                "glossary",
                used,
            )
        return Result(
            "",
            "Demo mode: no phrasebook or glossary match. Add an API key for full sentence translation.",
            direction,
            "glossary",
            used,
        )
