import json
from types import SimpleNamespace

import pytest

from app.translator import Translator, build_prompt, parse_reply
from app.glossary import load_glossary


@pytest.fixture
def demo():
    return Translator(api_key="")


def test_phrasebook_hit_somali_to_english(demo):
    r = demo.translate("subax wanaagsan", "so-en")
    assert r.translation == "Good morning"
    assert r.mode == "phrasebook"


def test_phrasebook_hit_english_to_somali(demo):
    r = demo.translate("Thank you!", "en-so")
    assert r.translation == "Mahadsanid"


def test_glossary_fallback_lists_terms(demo):
    r = demo.translate("Macallinka iyo ardayda", "so-en")
    assert r.mode == "glossary"
    assert "macallin = teacher" in r.translation
    assert any(g["source"] == "arday" for g in r.glossary)


def test_rejects_bad_direction(demo):
    with pytest.raises(ValueError):
        demo.translate("haa", "so-fr")


def test_prompt_includes_glossary_terms():
    terms = [t for t in load_glossary() if t.so == "arday"]
    prompt = build_prompt("Waxaan ahay arday", "so-en", terms)
    assert "arday = student" in prompt
    assert "JSON" in prompt


def test_parse_reply_reads_json_inside_text():
    reply = 'Here you go:\n{"translation": "I am a student", "explanation": "Waxaan is a focus marker."}'
    assert parse_reply(reply) == ("I am a student", "Waxaan is a focus marker.")


def test_ai_mode_uses_client_and_passes_glossary():
    calls = {}

    class FakeMessages:
        def create(self, **kwargs):
            calls.update(kwargs)
            body = json.dumps({"translation": "The students study.", "explanation": "Ardayda = the students."})
            return SimpleNamespace(content=[SimpleNamespace(text=body)])

    t = Translator(client=SimpleNamespace(messages=FakeMessages()))
    r = t.translate("Ardayda way bartaan", "so-en")
    assert r.mode == "ai"
    assert r.translation == "The students study."
    assert calls["model"] == "claude-sonnet-5-5"
    assert "arday = student" in calls["messages"][0]["content"]
