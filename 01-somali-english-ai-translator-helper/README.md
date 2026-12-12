# Somali-English Translator Helper

Day 1 of my 30-day project challenge.

A small web app that translates between Somali and English, explains *why* a sentence is said that way, and uses a shared glossary so key words are translated the same way every time.

![Screenshot of the translator](demo/screenshot.png)

## Why I built it

Somali is my first language, and most translation tools treat it as an afterthought. They give a translation with no explanation, and the same word can come out differently from one sentence to the next. For learners, and for anyone writing documents in both languages, that inconsistency is the real problem. I wanted a tool that teaches a little with every answer and keeps terms like *arday* (student) or *jaamacad* (university) consistent.

## Features

- Somali → English and English → Somali, with a one-click swap
- A short learner-friendly explanation of grammar and word choice
- A glossary of key terms, detected in the text (including Somali definite forms such as *ardayda* and *jaamacadda*) and passed to the model so it must use the agreed translation
- A demo mode that works fully offline: a starter phrasebook plus a word-by-word glossary gloss
- A clean JSON API, so the same engine can power other apps

## How it works

```
browser (HTML/CSS/JS)
   │  POST /api/translate {text, direction}
   ▼
FastAPI  ──►  glossary.find_terms()  ──►  matching key terms
   │
   ├─ API key set  ──►  Claude (claude-sonnet-5-5) with the glossary in the prompt, JSON reply
   └─ no key       ──►  phrasebook lookup, then glossary gloss
```

- `app/glossary.py` normalises text and matches glossary terms. Somali adds suffixes for the definite article, so a Somali word may carry up to three extra letters and still match (for terms of four letters or more).
- `app/translator.py` builds the prompt, parses the model's JSON reply, and falls back to demo mode when there is no key.
- `app/main.py` exposes `/api/translate`, `/api/glossary`, `/api/phrases` and `/api/status`, and serves the UI.

## Setup

```bash
cd 01-somali-english-ai-translator-helper
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # optional: add your ANTHROPIC_API_KEY for full AI mode
uvicorn app.main:app --reload
```

Open http://localhost:8000. Without a key, the badge shows **Demo mode** and the app uses the phrasebook and glossary.

## API example

```bash
curl -X POST localhost:8000/api/translate \
  -H "content-type: application/json" \
  -d '{"text": "Waxaan ahay arday", "direction": "so-en"}'
```

```json
{
  "translation": "I am a student",
  "explanation": "'Waxaan' is a focus marker with 'I'. 'Ahay' means 'am'. 'Arday' is student.",
  "direction": "so-en",
  "mode": "phrasebook",
  "glossary": [{"source": "arday", "target": "student", "note": "Plural: ardayda (the students)."}]
}
```

## Demo

- [demo/screenshot.png](demo/screenshot.png): the app translating *Waxaan ahay arday* in demo mode.
- [demo/sample-output.json](demo/sample-output.json): real API responses for a phrasebook hit and a glossary fallback.

## Tests

```bash
pytest -q
```

17 tests cover glossary matching, the demo engine, prompt building, JSON parsing, the AI path (with a fake client, so no key or network is needed) and the API endpoints.

## Customising

Add your own terms to `data/glossary.json` and phrases to `data/phrasebook.json`. The glossary is the single source of truth, so a team can agree on terms once and every translation follows them.

## What I learned

- Morphology matters for matching: Somali definite suffixes (*-da*, *-ka*, *-ta*) break naive word matching, so I used a small, bounded suffix rule instead of exact lookups.
- Asking the model for strict JSON and parsing only the `{...}` block makes the output reliable enough to render directly in the UI.
- Designing a real offline mode from the start made the app easy to test and demo without spending API credits.

## Next steps

- Grow the glossary by topic (education, health, business)
- Let users save their own glossary in the browser
- Add a side-by-side mode for longer documents
