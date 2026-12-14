"""Load programme documents and split them into section chunks.

Each document is a Markdown file with a small front-matter header
(title, university, location, level) followed by `## Section` blocks.
Every section becomes one chunk, so a retrieved source is short and
specific, such as "Fees" or "Entry requirements".
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "programmes"
_FRONT_MATTER = re.compile(r"^---\n(.*?)\n---\n", re.S)


@dataclass(frozen=True)
class Chunk:
    id: str
    doc_id: str
    title: str
    university: str
    location: str
    level: str
    section: str
    text: str

    @property
    def section_text(self) -> str:
        """The section on its own, used to find the right part of a programme."""
        return f"{self.section}. {self.text}"

    @property
    def search_text(self) -> str:
        """The section with its programme context, used for programme matching."""
        return (
            f"{self.title}. {self.university}, {self.location}. {self.level}. "
            f"{self.section}. {self.text}"
        )

    @property
    def label(self) -> str:
        return f"{self.title}, {self.university} ({self.section})"


def parse_document(doc_id: str, raw: str) -> list[Chunk]:
    match = _FRONT_MATTER.match(raw)
    if not match:
        raise ValueError(f"{doc_id}: missing front matter")
    meta = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    missing = {"title", "university", "location", "level"} - meta.keys()
    if missing:
        raise ValueError(f"{doc_id}: missing fields {sorted(missing)}")

    body = raw[match.end():]
    chunks = []
    for i, block in enumerate(re.split(r"^## ", body, flags=re.M)[1:]):
        heading, _, text = block.partition("\n")
        text = " ".join(text.split())
        if text:
            chunks.append(
                Chunk(
                    id=f"{doc_id}#{i}",
                    doc_id=doc_id,
                    title=meta["title"],
                    university=meta["university"],
                    location=meta["location"],
                    level=meta["level"],
                    section=heading.strip(),
                    text=text,
                )
            )
    return chunks


def load_chunks(data_dir: Path | None = None) -> list[Chunk]:
    data_dir = data_dir or DATA_DIR
    chunks: list[Chunk] = []
    for path in sorted(data_dir.glob("*.md")):
        chunks += parse_document(path.stem, path.read_text(encoding="utf-8"))
    return chunks
