"""FastAPI app: a JSON API plus a small single-page UI."""
from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .translator import Translator

load_dotenv()

STATIC = Path(__file__).resolve().parent / "static"
app = FastAPI(title="Somali-English Translator Helper")
app.mount("/static", StaticFiles(directory=STATIC), name="static")
translator = Translator()


class TranslateIn(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    direction: str = "so-en"


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/api/status")
def status() -> dict:
    return {"mode": "ai" if translator.ai_enabled else "demo"}


@app.get("/api/glossary")
def glossary() -> list[dict]:
    return [{"so": t.so, "en": t.en, "note": t.note} for t in translator.glossary]


@app.get("/api/phrases")
def phrases() -> list[dict]:
    return translator.phrasebook


@app.post("/api/translate")
def translate(body: TranslateIn) -> dict:
    try:
        return translator.translate(body.text, body.direction).to_dict()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
