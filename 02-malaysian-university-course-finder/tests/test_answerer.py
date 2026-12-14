from types import SimpleNamespace

import pytest

from finder.answerer import MODEL, NOT_FOUND, CourseFinder, build_prompt, cited_numbers, split_sentences


@pytest.fixture(scope="module")
def demo():
    return CourseFinder(api_key="")


class FakeClient:
    def __init__(self, reply):
        self.reply = reply
        self.calls = []
        self.messages = self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=self.reply)])


def test_demo_answer_quotes_the_document_with_a_citation(demo):
    answer = demo.ask("How much does the data science degree in Penang cost?")
    assert answer.mode == "demo"
    assert "RM 26,500" in answer.answer
    assert answer.cited == [1]
    assert answer.sources[0].label.endswith("(Fees)")


def test_demo_answer_compares_two_programmes(demo):
    answer = demo.ask("Compare the fees for computer science and data science", k=6)
    assert "RM 22,000" in answer.answer and "RM 26,500" in answer.answer
    assert len(answer.cited) == 2


def test_demo_answer_for_a_broad_question_uses_overviews(demo):
    answer = demo.ask("Which courses are in Penang?")
    assert "Data Science" in answer.answer and "Business Administration" in answer.answer


def test_unknown_question_says_not_found(demo):
    answer = demo.ask("Do you have a pharmacy course in Sabah?")
    assert answer.mode == "none"
    assert answer.answer == NOT_FOUND
    assert answer.sources == []


def test_empty_question_is_rejected(demo):
    with pytest.raises(ValueError):
        demo.ask("   ")


def test_ai_mode_sends_numbered_sources_and_returns_reply():
    client = FakeClient("The MBBS needs IELTS 6.0 with no band below 5.5 [1].")
    finder = CourseFinder(client=client)
    answer = finder.ask("What IELTS score do I need for medicine?")

    assert answer.mode == "ai"
    assert answer.cited == [1]
    call = client.calls[0]
    assert call["model"] == MODEL == "claude-sonnet-5-5"
    prompt = call["messages"][0]["content"]
    assert prompt.startswith("Sources:\n[1] Bachelor of Medicine")
    assert "Question: What IELTS score do I need for medicine?" in prompt
    assert "only from the numbered sources" in call["system"]


def test_ai_mode_is_not_called_when_nothing_matches():
    client = FakeClient("should not be used")
    answer = CourseFinder(client=client).ask("hello")
    assert answer.mode == "none" and client.calls == []


def test_cited_ignores_numbers_that_are_not_sources():
    client = FakeClient("Fees are RM 22,000 [1], see also [9].")
    answer = CourseFinder(client=client).ask("computer science fees")
    assert answer.cited == [1]


def test_helpers():
    assert split_sentences("One. Two? Three!") == ["One.", "Two?", "Three!"]
    assert cited_numbers("a [1] b [3] c [1]") == {1, 3}
    assert build_prompt("q", []) == "Sources:\n\nQuestion: q"
