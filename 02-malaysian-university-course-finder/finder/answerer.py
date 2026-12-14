"""Answer questions from retrieved chunks.

With an ANTHROPIC_API_KEY the top chunks are sent to Claude as numbered
sources, and the model must answer only from them and cite them like [1].
Without a key the finder runs in demo mode: it picks the best matching
sentence from each top source (extractive answering), so it still gives a
grounded, cited answer offline.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from .documents import Chunk, load_chunks
from .retriever import Hit, Retriever, wants_section

MODEL = "claude-sonnet-5-5"
NOT_FOUND = "I couldn't find that in the programme documents. Try naming a course, a city or a topic such as fees or entry requirements."

SYSTEM_PROMPT = (
    "You help students compare Malaysian university programmes. Answer only "
    "from the numbered sources you are given. Cite every fact with its source "
    "number in square brackets, like [1]. If the sources do not contain the "
    "answer, say so plainly. Keep the answer under 120 words."
)


@dataclass
class Source:
    number: int
    label: str
    text: str
    score: float


@dataclass
class Answer:
    question: str
    answer: str
    mode: str  # "ai", "demo" or "none"
    sources: list[Source] = field(default_factory=list)

    @property
    def cited(self) -> list[int]:
        """Source numbers the answer actually cites, ignoring made-up ones."""
        valid = {s.number for s in self.sources}
        return sorted(cited_numbers(self.answer) & valid)


def build_prompt(question: str, hits: list[Hit]) -> str:
    lines = ["Sources:"]
    for n, hit in enumerate(hits, start=1):
        c = hit.chunk
        lines.append(f"[{n}] {c.title}, {c.university}, {c.location}. {c.section}: {c.text}")
    lines += ["", f"Question: {question}"]
    return "\n".join(lines)


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def cited_numbers(answer: str) -> set[int]:
    return {int(n) for n in re.findall(r"\[(\d+)\]", answer)}


class CourseFinder:
    def __init__(self, chunks: list[Chunk] | None = None, api_key: str | None = None, client=None):
        self.retriever = Retriever(chunks or load_chunks())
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

    def ask(self, question: str, k: int = 4) -> Answer:
        question = question.strip()
        if not question:
            raise ValueError("question is empty")
        hits = self.retriever.search(question, k=k)
        sources = [
            Source(n, h.chunk.label, h.chunk.text, round(h.score, 3))
            for n, h in enumerate(hits, start=1)
        ]
        if not hits:
            return Answer(question, NOT_FOUND, "none")
        if self.ai_enabled:
            return Answer(question, self._ai_answer(question, hits), "ai", sources)
        return Answer(question, self._demo_answer(question, hits), "demo", sources)

    def _ai_answer(self, question: str, hits: list[Hit]) -> str:
        reply = self._client_or_new().messages.create(
            model=MODEL,
            max_tokens=500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_prompt(question, hits)}],
        )
        return "".join(b.text for b in reply.content if b.type == "text").strip()

    def _demo_answer(self, question: str, hits: list[Hit], max_programmes: int = 2) -> str:
        """Extractive answer: one best sentence for each strong programme.

        Programmes are taken in ranking order. A second programme is only
        included when it is nearly as relevant as the first, so a clear
        question gets one answer and a broad one ("courses in Penang") gets a
        short comparison. Within a programme, the retrieved section that best
        matches the question wins, and within it the best sentence.
        """
        numbered = list(enumerate(hits, start=1))
        top = hits[0].programme_score
        overview_first = not wants_section(question)
        parts, seen = [], set()
        for _, hit in numbered:
            doc = hit.chunk.doc_id
            if doc in seen or len(parts) == max_programmes:
                continue
            seen.add(doc)
            if hit.programme_score < 0.8 * top or hit.score < 0.6:
                continue
            own = [(n, h) for n, h in numbered if h.chunk.doc_id == doc]
            if overview_first and any(h.chunk.section == "Overview" for _, h in own):
                n, chosen = next((n, h) for n, h in own if h.chunk.section == "Overview")
                sentence = split_sentences(chosen.chunk.text)[0]
            else:
                n, chosen = max(own, key=lambda item: item[1].section_score)
                sentences = split_sentences(chosen.chunk.text)
                scores = self.retriever.similarity(question, sentences)
                sentence = sentences[max(range(len(sentences)), key=lambda i: (scores[i], -i))]
            c = chosen.chunk
            parts.append(f"{c.title} at {c.university} ({c.location}): {sentence} [{n}]")
        return "\n\n".join(parts)
