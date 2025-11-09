# Task 4.5: Implement Clip Boundary Smoothing

## 1. Objective
Create a utility function that refines the start and end times of a highlight clip by "snapping" them to the nearest sentence boundaries. This ensures that clips do not begin or end awkwardly in the middle of a sentence, improving the final output's coherence.

## 2. Research & Analysis

### Core Strategy
The fundamental idea is to adjust a given timestamp to align with the start or end of a sentence from the video's transcript. We will assume the transcription service (from PRD-03) provides a list of sentences, each with its own start and end time.

The task is not to find the single *nearest* boundary, but to intelligently expand the clip to encompass full sentences.

### Proposed Algorithm
1.  **Input:**
    - A candidate clip dictionary: `clip = {'start': float, 'end': float}`.
    - A list of sentence dictionaries: `sentences = [{'text': str, 'start': float, 'end': float}, ...]`.

2.  **Smooth the Start Time:**
    - To ensure the clip starts at the beginning of a sentence, find the sentence boundary that occurs *just before or at* the clip's start time.
    - **Logic:** Find the sentence `s` with the largest `s['start']` that is less than or equal to `clip['start']`. The new, smoothed start time is this `s['start']`.

3.  **Smooth the End Time:**
    - To ensure the clip ends at the conclusion of a sentence, find the sentence boundary that occurs *at or just after* the clip's end time.
    - **Logic:** Find the sentence `s` with the smallest `s['end']` that is greater than or equal to `clip['end']`. The new, smoothed end time is this `s['end']`.

4.  **Final Check:** If the smoothing process results in an invalid clip (e.g., `end <= start`), the original clip boundaries should be returned as a fallback.

### Example Implementation Sketch
```python
def smooth_clip_boundaries(clip: dict, sentences: list[dict]) -> dict:
    """
    Adjusts a clip's start and end times to align with sentence boundaries.

    Args:
        clip (dict): A dictionary with 'start' and 'end' times.
        sentences (list[dict]): A list of sentence dictionaries with 'start' and 'end' times.

    Returns:
        dict: A new clip dictionary with the smoothed 'start' and 'end' times.
    """
    original_start, original_end = clip['start'], clip['end']
    
    # Find the best new start time
    possible_starts = [s['start'] for s in sentences if s['start'] <= original_start]
    new_start = max(possible_starts) if possible_starts else original_start

    # Find the best new end time
    possible_ends = [s['end'] for s in sentences if s['end'] >= original_end]
    new_end = min(possible_ends) if possible_ends else original_end

    # Fallback if smoothing creates an invalid clip
    if new_end <= new_start:
        return clip

    return {'start': new_start, 'end': new_end}
```

## 3. Implementation Plan

### File Structure
1.  **Create New Module:**
    - `src/audio/boundary_smoother.py`
2.  **Create Unit Tests:**
    - `tests/unit/audio/test_boundary_smoother.py`

### Implementation Steps
1.  **Implement the Utility:**
    - Inside `boundary_smoother.py`, implement the `smooth_clip_boundaries` function as detailed above.
    - This function should be pure, with no side effects, making it easy to test.
2.  **Integration:**
    - The `highlight_detector` (Task 4.3) should be updated to call this smoothing function on each candidate clip before returning the final list.

### Test Cases (`test_boundary_smoother.py`)
- Create a fixture for a sample list of sentence boundaries.
- **Test 1: `test_clip_fully_contained_in_one_sentence`**
    - Define a clip whose start and end are within a single sentence.
    - Assert that the new `start` is the sentence's start and the new `end` is the sentence's end.
- **Test 2: `test_clip_spanning_multiple_sentences`**
    - Define a clip that starts in one sentence and ends two sentences later.
    - Assert that the new `start` is the start of the first sentence and the new `end` is the end of the last sentence.
- **Test 3: `test_clip_start_aligns_with_sentence_start`**
    - Define a clip whose `start` is already perfectly aligned with a sentence start.
    - Assert that the `start` time does not change.
- **Test 4: `test_clip_end_aligns_with_sentence_end`**
    - Define a clip whose `end` is already perfectly aligned with a sentence end.
    - Assert that the `end` time does not change.
- **Test 5: `test_invalid_smoothing_returns_original`**
    - Provide a sentence list that would cause the new `end` to be before the new `start`.
    - Assert that the function returns the original, unmodified clip.

### Example Test Structure
```python
# tests/unit/audio/test_boundary_smoother.py
import pytest
from src.audio.boundary_smoother import smooth_clip_boundaries

@pytest.fixture
def sample_sentences():
    return [
        {'text': 'First sentence.', 'start': 0.5, 'end': 2.8},
        {'text': 'Second sentence.', 'start': 3.0, 'end': 5.5},
        {'text': 'Third one.', 'start': 5.6, 'end': 7.0},
        {'text': 'And the final sentence.', 'start': 7.2, 'end': 9.5},
    ]

def test_smooth_clip_spanning_multiple_sentences(sample_sentences):
    # Clip starts in the middle of the second sentence and ends in the third
    clip = {'start': 4.0, 'end': 6.5}
    
    smoothed_clip = smooth_clip_boundaries(clip, sample_sentences)
    
    assert smoothed_clip['start'] == 3.0  # Snapped back to the start of sentence 2
    assert smoothed_clip['end'] == 7.0    # Snapped forward to the end of sentence 3

def test_clip_start_is_very_close_to_boundary(sample_sentences):
    # Clip starts just after a sentence begins
    clip = {'start': 3.1, 'end': 4.5}
    
    smoothed_clip = smooth_clip_boundaries(clip, sample_sentences)
    
    assert smoothed_clip['start'] == 3.0 # Snapped back to the start of sentence 2
    assert smoothed_clip['end'] == 5.5   # Snapped forward to the end of sentence 2
```
This plan provides a clear and simple way to implement a crucial refinement step for improving the quality of the final video clips.
