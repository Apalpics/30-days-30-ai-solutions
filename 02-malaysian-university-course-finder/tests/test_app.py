from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def test_app_answers_the_default_question(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    html = " ".join(m.value for m in at.markdown)
    assert "Demo mode" in html
    assert "RM 26,500" in html


def test_example_button_changes_the_question(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.button(key="example-1").click().run()
    assert at.text_input[0].value == "What IELTS score do I need for medicine?"
    html = " ".join(m.value for m in at.markdown)
    assert "MUET Band 4.5" in html
