import pytest

from finder.documents import load_chunks
from finder.retriever import Retriever, expand_query, normalize_query, programme_query, section_query


@pytest.fixture(scope="module")
def retriever():
    return Retriever(load_chunks())


def top(retriever, question):
    return retriever.search(question, k=4)[0].chunk


@pytest.mark.parametrize(
    "question, doc_id, section",
    [
        ("How much does the data science degree in Penang cost?", "pelangi-data-science", "Fees"),
        ("What IELTS score do I need for medicine?", "cahaya-medicine", "English requirement"),
        ("When does the foundation start?", "bayu-foundation-science", "Duration and intakes"),
        ("masters in IT entry requirements", "lestari-masters-it", "Entry requirements"),
        ("How long is the MBBS?", "cahaya-medicine", "Duration and intakes"),
        ("Can I study civil engineering in Johor?", "lestari-civil-engineering", "Overview"),
        ("What jobs can I get after computer science?", "bayu-computer-science", "Facilities and careers"),
    ],
)
def test_finds_the_right_programme_and_section(retriever, question, doc_id, section):
    chunk = top(retriever, question)
    assert (chunk.doc_id, chunk.section) == (doc_id, section)


@pytest.mark.parametrize("question", ["hello", "what is the weather today", "pharmacy in Sabah"])
def test_off_topic_questions_return_nothing(retriever, question):
    assert retriever.search(question) == []


def test_scores_are_relative_and_sorted(retriever):
    hits = retriever.search("fees for computer science", k=5)
    scores = [h.score for h in hits]
    assert scores[0] == pytest.approx(1.0)
    assert scores == sorted(scores, reverse=True)
    assert len(hits) <= 5


def test_query_helpers():
    assert normalize_query("Masters in IT") == "master in information technology"
    assert normalize_query("is it good") == "is it good"
    assert "fees tuition" in expand_query("how much does it cost")
    assert programme_query("fees for data science") == "for data science"
    assert section_query("fees for data science") == "fees"
    assert section_query("data science in Penang") == "data science in Penang"


def test_empty_index_is_rejected():
    with pytest.raises(ValueError):
        Retriever([])
