# Malaysian University Course Finder (RAG demo)

Day 2 of my 30-day project challenge.

Ask questions about university programmes in plain English, such as *"How much does the data science degree in Penang cost?"*, and get a short answer that comes only from a set of programme documents, with numbered sources you can check.

![Screenshot of the course finder](demo/screenshot.png)

## Why I built it

I study in Malaysia, and I often help students from East Africa compare programmes. The information is spread across long brochures, and the questions are always the same: how much, how long, what IELTS, when is the intake. A plain chatbot will happily invent a fee. Retrieval-augmented generation (RAG) fixes that by finding the right passages first and answering only from them, so I wanted to build the whole pipeline myself and see where it breaks.

## Features

- Plain-English questions over 8 sample programme documents (46 sections)
- Answers with numbered citations like `[1]`, and the sources shown underneath with a relevance score
- Two-level retrieval: it finds the right **programme** first, then the right **section** (fees, intakes, English requirement)
- Says *"I couldn't find that"* for off-topic questions instead of guessing
- AI mode with Claude, and a demo mode that works fully offline with extractive answers
- Streamlit web app and a command-line tool

## How it works

```
question ──► query rewriting (IT → information technology, cost → fees tuition)
         │
         ├─ programme part ──► TF-IDF vs whole documents  ─┐
         └─ section part   ──► TF-IDF vs single sections  ─┴─► mix, rank top k chunks
                                                                 │
                     API key set ──► Claude (claude-sonnet-5-5) answers from numbered sources, cites [n]
                     no key      ──► best sentence from the best section of each strong programme
```

- `finder/documents.py` reads Markdown files with a small front-matter header and splits them into one chunk per `## Section`.
- `finder/retriever.py` uses scikit-learn's `TfidfVectorizer` (words and word pairs) and cosine similarity. A question is split into its programme words (*data science, Penang*) and its section words (*fees*). Each chunk gets a programme score and a section score; both are scaled to their best value before mixing, because whole documents and short sections score on very different scales. The unscaled score decides whether anything matched at all.
- `finder/answerer.py` builds the prompt with numbered sources and a system prompt that tells the model to answer only from them. Citations in the reply are checked against the real source numbers. In demo mode it picks one sentence per programme, and only adds a second programme when it is nearly as relevant as the first, so comparison questions get both sides.

## Setup

```bash
cd 02-malaysian-university-course-finder
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # optional: add your ANTHROPIC_API_KEY for AI mode
streamlit run app.py
```

Open http://localhost:8501. Without a key the badge shows **Demo mode (offline)**.

From the terminal:

```bash
python -m finder.cli "What IELTS score do I need for medicine?"
python -m finder.cli --demo -k 6 "Compare the fees for computer science and data science"
```

## Example

```
$ python -m finder.cli --demo "Compare the fees for computer science and data science"
Q: Compare the fees for computer science and data science
Mode: demo

Bachelor of Computer Science (Hons) at Universiti Teknologi Seri Bayu (Shah Alam,
  Selangor): Tuition for international students is about RM 22,000 per year. [1]

Bachelor of Data Science (Hons) at Universiti Pelangi Utara (George Town, Penang):
  Tuition for international students is about RM 26,500 per year. [2]
```

## Demo

- [demo/screenshot.png](demo/screenshot.png): the Streamlit app answering a comparison question in demo mode.
- [demo/terminal-transcript.txt](demo/terminal-transcript.txt): real CLI output for five questions, including one it correctly cannot answer.

## Data

The documents in [data/programmes](data/programmes) describe **fictional** universities with synthetic fees and requirements, written in the style of Malaysian university brochures. They are sample data for the demo, not real offers. To use your own, drop in Markdown files with the same header (`title`, `university`, `location`, `level`) and `## Section` headings.

## Tests

```bash
pytest -q
```

30 tests cover document parsing, retrieval (the right programme and section for typical questions, and no hits for off-topic ones), the demo answers, the AI path with a fake client (so no key or network is needed), citation checking, the CLI and the Streamlit app through Streamlit's `AppTest`.

## What I learned

- Mixing scores needs scaling. My first version added document and section similarities directly, and short sections always won because a short text with one matching word scores high. Normalising each score by its best value fixed most of the wrong answers.
- Query words do different jobs. "medicine" says *which programme*, "IELTS" says *which section*. Splitting the question and scoring each part against the right index worked better than one big query with synonyms, which drowned out the course name.
- An honest "not found" is a feature. Keeping the unscaled score as a threshold stopped the finder from answering "pharmacy in Sabah" with an unrelated passage, and the AI is not even called in that case.

## Next steps

- Swap TF-IDF for embeddings and compare the two on a small labelled question set
- Add filters for level (foundation, bachelor, master) and state
- Load real brochures from PDF, with the source page in each citation
