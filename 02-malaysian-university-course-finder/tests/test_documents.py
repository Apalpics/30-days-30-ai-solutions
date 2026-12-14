import pytest

from finder.documents import load_chunks, parse_document

RAW = """---
title: Diploma in Testing
university: Sample University
location: Ipoh, Perak
level: Diploma
---
## Overview
A short course.
Second line.

## Fees
About RM 1,000.
"""


def test_parse_document_splits_sections():
    chunks = parse_document("sample", RAW)
    assert [c.section for c in chunks] == ["Overview", "Fees"]
    assert chunks[0].text == "A short course. Second line."
    assert chunks[1].id == "sample#1"
    assert chunks[1].location == "Ipoh, Perak"


def test_search_text_carries_programme_context():
    chunk = parse_document("sample", RAW)[1]
    assert "Diploma in Testing" in chunk.search_text
    assert "Ipoh" in chunk.search_text
    assert chunk.section_text == "Fees. About RM 1,000."


def test_missing_front_matter_is_an_error():
    with pytest.raises(ValueError):
        parse_document("bad", "## Overview\nNo header here.")


def test_missing_field_is_an_error():
    with pytest.raises(ValueError, match="location"):
        parse_document("bad", "---\ntitle: X\nuniversity: Y\nlevel: Z\n---\n## A\nb\n")


def test_sample_data_loads():
    chunks = load_chunks()
    assert len({c.doc_id for c in chunks}) == 8
    assert all(c.text for c in chunks)
