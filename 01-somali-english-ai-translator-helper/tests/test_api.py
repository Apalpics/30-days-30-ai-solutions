from fastapi.testclient import TestClient

from app import main
from app.translator import Translator

main.translator = Translator(api_key="")
client = TestClient(main.app)


def test_index_serves_ui():
    r = client.get("/")
    assert r.status_code == 200
    assert "Somali-English Translator Helper" in r.text


def test_status_reports_demo_mode():
    assert client.get("/api/status").json() == {"mode": "demo"}


def test_translate_endpoint():
    r = client.post("/api/translate", json={"text": "Mahadsanid", "direction": "so-en"})
    assert r.status_code == 200
    assert r.json()["translation"] == "Thank you"


def test_translate_validates_direction():
    r = client.post("/api/translate", json={"text": "haa", "direction": "xx"})
    assert r.status_code == 422


def test_glossary_endpoint():
    terms = client.get("/api/glossary").json()
    assert {"so": "arday", "en": "student", "note": "Plural: ardayda (the students)."} in terms
