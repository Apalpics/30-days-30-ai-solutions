from app.glossary import find_terms, load_glossary, normalize


GLOSSARY = load_glossary()


def test_normalize_strips_punctuation_and_case():
    assert normalize("  Subax   WANAAGSAN!! ") == "subax wanaagsan"


def test_finds_somali_terms_with_definite_suffix():
    found = {t.so for t in find_terms("Ardayda jaamacadda way imanayaan", GLOSSARY, "so-en")}
    assert {"arday", "jaamacad"} <= found


def test_finds_multi_word_english_term():
    found = [t.en for t in find_terms("I am learning the Somali language", GLOSSARY, "en-so")]
    assert "Somali language" in found


def test_short_words_need_exact_match():
    # "guri" (house) must not match unrelated longer words by accident
    assert find_terms("gurigeena", GLOSSARY, "so-en") == [] or all(t.so == "guri" for t in find_terms("gurigeena", GLOSSARY, "so-en"))


def test_glossary_has_no_duplicates():
    keys = [t.so for t in GLOSSARY]
    assert len(keys) == len(set(keys))
