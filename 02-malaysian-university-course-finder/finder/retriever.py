"""TF-IDF retriever built with scikit-learn.

Questions and chunks are turned into TF-IDF vectors (words and word pairs)
and compared with cosine similarity. Each chunk gets two scores:

- programme score: the question against the whole document, which finds the
  right course ("medicine", "data science in Penang")
- section score: the question against one section, which finds the right part
  of it ("fees", "IELTS")

A small synonym map bridges everyday words ("cost", "how long") to the words
the brochures use ("fees", "duration").
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .documents import Chunk

# Short forms rewritten first. Capital-only forms like "IT" are matched
# case-sensitively, so the everyday word "it" is left alone.
ALIASES = [
    (re.compile(r"\bIT\b"), "information technology"),
    (re.compile(r"\bCS\b"), "computer science"),
    (re.compile(r"\bKL\b"), "kuala lumpur"),
    (re.compile(r"\bmasters?\b", re.I), "master"),
]

SYNONYMS = {
    "cost": "fees tuition",
    "costs": "fees tuition",
    "price": "fees tuition",
    "expensive": "fees tuition",
    "cheap": "fees tuition",
    "pay": "fees tuition",
    "long": "duration years",
    "start": "intakes",
    "starts": "intakes",
    "when": "intakes",
    "requirements": "entry requirements",
    "requirement": "entry requirements",
    "qualify": "entry requirements",
    "into": "entry requirements",
    "apply": "entry requirements",
    "admission": "entry requirements",
    "ielts": "english ielts muet",
    "muet": "english ielts muet",
    "jobs": "careers graduates",
    "job": "careers graduates",
    "work": "careers graduates",
    "ai": "machine learning data",
    "doctor": "medicine mbbs",
    "degree": "bachelor",
}

# Words found in almost every question that say nothing about which
# programme or section is wanted.
DOMAIN_STOP_WORDS = {
    "course", "courses", "programme", "programmes", "program", "study", "studying",
    "university", "universities", "malaysia", "student", "students", "offer", "best",
}
STOP_WORDS = sorted(ENGLISH_STOP_WORDS | DOMAIN_STOP_WORDS)

# Words that point at a specific section. If a question uses none of them
# ("Can I study civil engineering in Johor?"), the overview is the best start.
SECTION_WORDS = {
    "duration", "years", "intakes", "entry", "requirements", "english", "ielts",
    "muet", "fees", "tuition", "careers", "graduates", "facilities", "progression",
    "internship", "progress", "intake",
}
OVERVIEW_BOOST = 0.1


def normalize_query(query: str) -> str:
    for pattern, replacement in ALIASES:
        query = pattern.sub(replacement, query)
    return query


def expand_query(query: str) -> str:
    query = normalize_query(query)
    words = re.findall(r"[a-z0-9]+", query.lower())
    extra = [SYNONYMS[w] for w in words if w in SYNONYMS]
    return " ".join([query, *extra])


def programme_query(query: str) -> str:
    """The question without its section words: the "which course" part.

    "How much is data science in Penang?" becomes "how much is data science
    in penang", minus words like "cost" or "fees" that every brochure shares.
    """
    words = re.findall(r"[a-z0-9]+", normalize_query(query).lower())
    return " ".join(w for w in words if w not in SYNONYMS and w not in SECTION_WORDS)


def section_query(query: str) -> str:
    """The question's section words only: the "which part" part.

    Falls back to the whole expanded question when it names no section, so a
    question like "internship in computer science" still finds sentences.
    """
    words = re.findall(r"[a-z0-9]+", expand_query(query).lower())
    picked = [w for w in words if w in SECTION_WORDS]
    return " ".join(picked) if picked else expand_query(query)


def wants_section(query: str) -> bool:
    words = set(re.findall(r"[a-z]+", expand_query(query).lower()))
    return bool(words & SECTION_WORDS)


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float  # relative relevance, 1.0 is the best match
    programme_score: float = 0.0
    section_score: float = 0.0


class Retriever:
    def __init__(self, chunks: list[Chunk], programme_weight: float = 0.65):
        if not chunks:
            raise ValueError("no chunks to index")
        self.chunks = chunks
        self.programme_weight = programme_weight
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2), sublinear_tf=True, stop_words=STOP_WORDS
        )
        self.vectorizer.fit(c.search_text for c in chunks)
        self.section_matrix = self.vectorizer.transform(c.section_text for c in chunks)

        doc_ids = sorted({c.doc_id for c in chunks})
        self.doc_matrix = self.vectorizer.transform(
            " ".join(c.search_text for c in chunks if c.doc_id == d) for d in doc_ids
        )
        doc_index = {d: i for i, d in enumerate(doc_ids)}
        self._chunk_doc = [doc_index[c.doc_id] for c in chunks]

    def search(self, query: str, k: int = 4, min_score: float = 0.06) -> list[Hit]:
        """Return the top k chunks for a question.

        Programme and section similarities live on different scales (whole
        documents are long, sections are short), so each is divided by its
        best value before mixing. The unscaled mix decides whether anything
        matched at all, so off-topic questions return no hits.
        """
        # The programme score ignores section words, so the course name is
        # not drowned out by words like "fees" that every document shares.
        section = cosine_similarity(
            self.vectorizer.transform([section_query(query)]), self.section_matrix
        )[0]
        programme = cosine_similarity(
            self.vectorizer.transform([programme_query(query)]), self.doc_matrix
        )[0][self._chunk_doc]

        w = self.programme_weight
        raw = w * programme + (1 - w) * section
        if raw.max() < min_score:
            return []
        rank = w * programme / max(programme.max(), 1e-9) + (1 - w) * section / max(
            section.max(), 1e-9
        )
        if not wants_section(query):
            rank = rank + [OVERVIEW_BOOST * (c.section == "Overview") for c in self.chunks]

        order = rank.argsort()[::-1][:k]
        best = rank[order[0]]
        return [
            Hit(self.chunks[i], float(rank[i] / best), float(programme[i]), float(section[i]))
            for i in order
            if raw[i] >= min_score
        ]

    def similarity(self, query: str, texts: list[str]) -> list[float]:
        """Score short texts (such as sentences) against the question."""
        query_vec = self.vectorizer.transform([expand_query(query)])
        return [float(s) for s in cosine_similarity(query_vec, self.vectorizer.transform(texts))[0]]
