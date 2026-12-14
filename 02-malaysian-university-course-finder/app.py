"""Streamlit UI for the course finder.

    streamlit run app.py
"""
from __future__ import annotations

import streamlit as st
from dotenv import load_dotenv

from finder.answerer import CourseFinder
from finder.documents import load_chunks

load_dotenv()
st.set_page_config(page_title="Course Finder", page_icon="🎓", layout="centered")

EXAMPLES = [
    "How much does the data science degree in Penang cost?",
    "What IELTS score do I need for medicine?",
    "Compare the fees for computer science and data science",
    "When does the foundation start?",
]

st.markdown(
    """
    <style>
      .block-container {max-width: 820px; padding-top: 2.2rem;}
      .badge {display:inline-block; padding:2px 10px; border-radius:999px;
              font-size:0.8rem; font-weight:600;}
      .badge.demo {background:#fff4d6; color:#8a5a00;}
      .badge.ai {background:#dff5e7; color:#14643a;}
      .answer {background:#f6f8fb; border-left:4px solid #2f6fdf; border-radius:8px;
               padding:14px 18px; margin:8px 0 18px; line-height:1.55;}
      .src-label {font-weight:600;}
      .score {color:#6b7280; font-size:0.85rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_finder() -> CourseFinder:
    return CourseFinder()


finder = get_finder()
mode = "ai" if finder.ai_enabled else "demo"
label = "AI mode (Claude)" if mode == "ai" else "Demo mode (offline)"

st.title("🎓 Malaysian University Course Finder")
st.markdown(
    f'Ask about programmes in plain English. Answers come only from the documents, '
    f'with sources. <span class="badge {mode}">{label}</span>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Documents")
    chunks = load_chunks()
    programmes = sorted({(c.title, c.university, c.location) for c in chunks})
    for title, uni, loc in programmes:
        st.markdown(f"**{title}**  \n{uni}, {loc}")
    st.caption(f"{len(programmes)} programmes, {len(chunks)} sections indexed. Sample data: the universities are fictional.")
    k = st.slider("Sources to retrieve", 2, 8, 4)

if "question" not in st.session_state:
    st.session_state.question = EXAMPLES[0]

cols = st.columns(2)
for i, example in enumerate(EXAMPLES):
    if cols[i % 2].button(example, key=f"example-{i}", use_container_width=True):
        st.session_state.question = example

question = st.text_input("Your question", key="question")

if question.strip():
    answer = finder.ask(question, k=k)
    st.subheader("Answer")
    body = answer.answer.replace("\n", "<br>")
    st.markdown(f'<div class="answer">{body}</div>', unsafe_allow_html=True)

    if answer.sources:
        st.subheader("Sources")
        for s in answer.sources:
            mark = " ✓ cited" if s.number in answer.cited else ""
            with st.expander(f"[{s.number}] {s.label}{mark}", expanded=s.number in answer.cited):
                st.markdown(f'<span class="score">relevance {s.score:.2f}</span>', unsafe_allow_html=True)
                st.write(s.text)
