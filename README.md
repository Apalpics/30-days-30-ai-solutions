# 30 Days, 30 AI Solutions

I'm an IT student, and I'm challenging myself to build 30 high-quality projects in 30 days, one every day. I picked all 30 ideas around what I want to get better at: data, machine learning and practical AI tools. Each day I plan the project, try it out, review it and push it here.

Every project is small but complete: working code, tests, a README with setup steps, and a demo you can run.

I use Claude Code as my coding helper along the way.

## The plan

| Day | Project | What it does | Stack | Status |
|---|---|---|---|---|
| 1 | [Somali-English Translator Helper](01-somali-english-ai-translator-helper) | A small web app that translates and explains Somali and English sentences using an LLM, with a glossary that keeps key words consistent. | Python, FastAPI, HTML/CSS/JS | ✅ Done |
| 2 | [Malaysian University Course Finder (RAG demo)](02-malaysian-university-course-finder) | Ask questions about uni programmes in plain English and get answers with sources from a small set of documents. Shows retrieval-augmented generation. | Python, scikit-learn, Streamlit | ✅ Done |
| 3 | [Resume vs Job Description Matcher](03-resume-job-matcher) | Paste a CV and a job post to get a match score, missing skills and better bullet points. | TypeScript, Node.js | ✅ Done |
| 4 | [Data Cleaning Assistant for CSV Files](04-csv-data-cleaning-assistant) | Upload a messy CSV and get a report on missing values, duplicates and wrong types, plus a cleaned file. | Python, pandas, CLI | ✅ Done |
| 5 | Personal Expense Dashboard (Streamlit) | Upload bank-style CSV exports and see charts by category and month. Uses sample data only, never real bank details. | Python, Streamlit, Plotly | ⏳ Coming up |
| 6 | Mini Sentiment Analyzer for Product Reviews | Train a small ML model on public reviews and show accuracy, a confusion matrix and a live demo. | Python, scikit-learn, Jupyter | ⏳ Coming up |
| 7 | Claude Skill: Meeting Notes to Action Items | A reusable AI skill that turns messy meeting notes into tasks, owners and deadlines. | Claude Skill (Markdown) | ⏳ Coming up |
| 8 | Prompt Library Manager | A simple app to save, tag, version and test prompts side by side. | TypeScript, React, Vite | ⏳ Coming up |
| 9 | Simple AI Agent with Tools | A small agent that can use a calculator, read a file and search notes, showing how tool calling works step by step. | Python, Anthropic tool use | ⏳ Coming up |
| 10 | LLM Output Evaluator | Scores AI answers against an expected answer with simple metrics and an LLM judge, then saves a report. | Go | ⏳ Coming up |
| 11 | PDF Study Notes Summarizer | Drop in lecture PDFs and get short notes, key terms and practice questions. | Python, PDF parsing | ⏳ Coming up |
| 12 | Quiz Generator from Any Text | Turns a paragraph or chapter into multiple choice questions with answers. | TypeScript, Node.js CLI | ⏳ Coming up |
| 13 | Claude Skill: Code Review Checklist | A skill that reviews a Python file for readability, bugs and security basics. | Claude Skill (Markdown) | ⏳ Coming up |
| 14 | Token and Cost Calculator for LLM APIs | Paste text and see token count and estimated API cost across models. | Rust CLI | ⏳ Coming up |
| 15 | Kuala Lumpur Weather Trends Dashboard | Pulls public weather data and charts rain and heat trends with a simple forecast. | Python, Plotly, public API | ⏳ Coming up |
| 16 | Student Grade Predictor | A small regression model on a public student dataset with an explanation of which features matter. | Python, scikit-learn | ⏳ Coming up |
| 17 | Image Classifier Demo with Transfer Learning | Classifies a few image categories using a pretrained model, with a notebook and a small web demo. | Python, PyTorch, Gradio | ⏳ Coming up |
| 18 | Text Similarity Search Engine | Search a set of notes by meaning using embeddings, not just keywords. | Python, embeddings | ⏳ Coming up |
| 19 | SQL Query Helper from Plain English | Ask a question in English about a sample database and get the SQL plus the result. | Java, SQLite | ⏳ Coming up |
| 20 | Data Story Generator | Upload a CSV and get three charts plus a short written summary of what the data says. | Python, matplotlib | ⏳ Coming up |
| 21 | Spam vs Not Spam Email Classifier | Classic ML project with clean code, metrics and a small demo. | Rust | ⏳ Coming up |
| 22 | Somali Text Tools (Python library) | Small helpers for Somali text: cleaning, word counts and common spelling normalization. | Python library (pip-installable) | ⏳ Coming up |
| 23 | Islamic Prayer Time CLI for Malaysia | Command line tool showing today's prayer times for a chosen Malaysian zone, using JAKIM's official e-solat times. | Go CLI | ⏳ Coming up |
| 24 | Arabic-English Vocabulary Flashcards with AI Examples | Flashcards that generate example sentences for each word. Could tie into the Tafsir studies. | TypeScript, React | ⏳ Coming up |
| 25 | Pomodoro and Study Tracker with Weekly Report | Logs study sessions and charts focus time per subject. | Go | ⏳ Coming up |
| 26 | Smart To-Do Sorter | Paste a messy task list and AI sorts it into Now, Next, Waiting and Later. | TypeScript, Node.js | ⏳ Coming up |
| 27 | Website Accessibility Checker | Scans a web page for missing alt text, low contrast and heading problems. | Python, BeautifulSoup | ⏳ Coming up |
| 28 | README Generator for Any Repo | Reads a project folder and drafts a clear README. | Rust CLI | ⏳ Coming up |
| 29 | Claude Skill: Email Reply Drafter in a Polite Professional Tone | A skill that drafts short, clear replies from a few bullet points. | Claude Skill (Markdown) | ⏳ Coming up |
| 30 | Portfolio Index Page | A clean GitHub Pages site that lists all 30 projects with demos. Built last, ties everything together. | HTML, CSS, JavaScript | ⏳ Coming up |

## How the projects are set up

- Each day has its own folder, named by day number, with its own README.
- I use a different stack across the month (Python, TypeScript, Go, Rust, Java) so each day stretches a different skill. The Stack column shows the plan for each day.
- Projects that use an AI model read the API key from a local `.env` file that is never committed, and they all have a demo mode that works without a key.
- Only sample, public or synthetic data. No personal details.

Follow along in my [challenge log](PROGRESS.md).
