from __future__ import annotations

import pytest


def test_spacy_model_load_or_skip():
    try:
        import spacy  # type: ignore
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        pytest.skip("spaCy model not installed")
    doc = nlp("This is a test.")
    assert len(doc) > 0

