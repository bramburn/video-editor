# Task 4.2: Implement Keyword Scoring Service

## 1. Objective
Develop a service that processes a transcript with word-level timestamps to identify and score keywords. The service will calculate keyword density over time, producing a "keyword score timeline" that can be used by the highlight detection algorithm.

## 2. Research & Analysis

### Key Tool: `spaCy`
`spaCy` is a powerful NLP library ideal for this task. We will use a lightweight model like `en_core_web_sm`.

### Core Logic
1.  **Part-of-Speech (POS) Tagging:** Process the transcript text to identify each word's role (noun, verb, adjective, etc.).
2.  **Keyword Filtering:** We define "keywords" as nouns and verbs, as they typically carry the most semantic weight. We must also filter out common "stop words" (e.g., "the", "a", "is") and punctuation.
3.  **Lemmatization:** To count words accurately, we convert them to their root form (lemma). For example, "running" and "ran" both become "run". This prevents dilution of keyword scores.
4.  **Density Calculation:** Instead of a simple frequency count, we need to calculate keyword *density* over time. This involves bucketing the keywords into fixed time intervals (e.g., 1-second windows) and calculating a score for each bucket.

### Data Structures
- **Input:** The service must operate on a transcript with word-level timestamps, which is the expected output from the transcription service (PRD-03).
  - Format: `list[dict]`, where each dict is `{'word': str, 'start': float, 'end': float}`.
- **Output:** The service should produce a time series representing keyword density.
  - Format: `list[dict]`, where each dict is `{'time': float, 'score': float}`.

### Example Implementation Sketch
```python
import spacy
from collections import defaultdict

# Load the spaCy model once and reuse it
nlp = spacy.load("en_core_web_sm")

def score_keywords_from_transcript(transcript: list[dict], window_size: int = 1) -> list[dict]:
    """
    Calculates keyword density over time from a transcript with word-level timestamps.

    Args:
        transcript (list[dict]): A list of {'word': str, 'start': float, 'end': float}.
        window_size (int): The size of the time window in seconds for density calculation.

    Returns:
        list[dict]: A list of {'time': float, 'score': float} representing the keyword score timeline.
    """
    keyword_counts_by_window = defaultdict(int)
    max_time = 0

    full_text = " ".join([item['word'] for item in transcript])
    doc = nlp(full_text)

    # Create a map from token index to transcript item
    token_map = {i: item for i, item in enumerate(transcript)}

    for i, token in enumerate(doc):
        if token.pos_ in ["NOUN", "VERB"] and not token.is_stop and not token.is_punct:
            word_info = token_map.get(i)
            if word_info:
                # Assign the keyword to a time bucket
                time_bucket = int(word_info['start'] / window_size)
                keyword_counts_by_window[time_bucket] += 1
                if word_info['end'] > max_time:
                    max_time = word_info['end']

    # Create the timeline
    timeline = []
    num_buckets = int(max_time / window_size) + 1
    for i in range(num_buckets):
        time = i * window_size
        score = keyword_counts_by_window.get(i, 0)
        timeline.append({'time': float(time), 'score': float(score)})
        
    # Optional: Normalize scores (e.g., divide by max score)
    max_score = max(item['score'] for item in timeline) if timeline else 0
    if max_score > 0:
        for item in timeline:
            item['score'] /= max_score

    return timeline
```

## 3. Implementation Plan

### File Structure
1.  **Create New Module:**
    - `src/audio/keyword_scorer.py`
2.  **Create Unit Tests:**
    - `tests/unit/audio/test_keyword_scorer.py`

### Implementation Steps
1.  **Implement the Service:**
    - Inside `keyword_scorer.py`, implement the `score_keywords_from_transcript` function as detailed above.
    - Ensure the `spaCy` model is loaded efficiently (e.g., as a global variable in the module) to avoid reloading it on every call.
2.  **Write Test Cases:**
    - The test file should use a synthetic transcript data structure and **not** rely on an actual `spaCy` model during testing to keep tests fast and isolated. Mock the `nlp` object and its output.

### Example Test Structure
```python
# tests/unit/audio/test_keyword_scorer.py
import pytest
from unittest.mock import MagicMock, patch
from src.audio.keyword_scorer import score_keywords_from_transcript

# Mock spaCy's Token object
class MockToken:
    def __init__(self, text, pos_, is_stop=False, is_punct=False):
        self.text = text
        self.pos_ = pos_
        self.is_stop = is_stop
        self.is_punct = is_punct

@pytest.fixture
def mock_spacy_doc():
    # Simulate a doc where 'cat' and 'jump' are keywords
    tokens = [
        MockToken("A", "DET", is_stop=True),
        MockToken("cat", "NOUN"),
        MockToken("and", "CCONJ", is_stop=True),
        MockToken("a", "DET", is_stop=True),
        MockToken("dog", "NOUN"),
        MockToken(".", "PUNCT", is_punct=True),
        MockToken("I", "PRON", is_stop=True),
        MockToken("saw", "VERB"),
        MockToken("it", "PRON", is_stop=True),
        MockToken("jump", "VERB"),
    ]
    return tokens

@patch('src.audio.keyword_scorer.nlp')
def test_keyword_scoring_with_synthetic_data(mock_nlp):
    """
    Tests that keyword scores are higher in the correct time window.
    """
    # Arrange
    mock_nlp.return_value = mock_spacy_doc() # The mock nlp call returns our mock doc
    
    transcript = [
        {'word': 'A', 'start': 0.1, 'end': 0.2},
        {'word': 'cat', 'start': 0.3, 'end': 0.5}, # Keyword at ~0.3s
        {'word': 'and', 'start': 0.6, 'end': 0.7},
        {'word': 'a', 'start': 0.8, 'end': 0.9},
        {'word': 'dog', 'start': 1.1, 'end': 1.4}, # Keyword at ~1.1s
        {'word': '.', 'start': 1.4, 'end': 1.5},
        {'word': 'I', 'start': 3.2, 'end': 3.3},
        {'word': 'saw', 'start': 3.4, 'end': 3.6}, # Keyword at ~3.4s
        {'word': 'it', 'start': 3.7, 'end': 3.8},
        {'word': 'jump', 'start': 3.9, 'end': 4.2},# Keyword at ~3.9s
    ]

    # Act
    timeline = score_keywords_from_transcript(transcript, window_size=1)

    # Assert
    # Expected scores (unnormalized):
    # Bucket 0 (0-1s): 1 ('cat')
    # Bucket 1 (1-2s): 1 ('dog')
    # Bucket 2 (2-3s): 0
    # Bucket 3 (3-4s): 2 ('saw', 'jump')
    # Bucket 4 (4-5s): 0
    
    scores = {item['time']: item['score'] for item in timeline}
    max_score = 2.0 # From bucket 3
    
    assert scores.get(0.0) == 1.0 / max_score
    assert scores.get(1.0) == 1.0 / max_score
    assert scores.get(2.0) == 0.0
    assert scores.get(3.0) == 2.0 / max_score
    assert scores.get(4.0) == 0.0
```
This plan provides a clear path for creating a keyword scoring service that is robust, testable, and fits within the project's architecture.
