# Task 4.3: Develop Highlight Detection Algorithm

## 1. Objective
Create the core highlight detection algorithm by combining the time-series data from the RMS energy analysis (Task 4.1) and the keyword scoring service (Task 4.2). The algorithm will produce a ranked list of the top 20 candidate highlight clips, each between 15 and 90 seconds long.

## 2. Research & Analysis

### Core Strategy
The goal is to find segments where both audio energy and keyword density are high. A robust way to achieve this is to normalize both signals, combine them into a single score, and then find peaks in the resulting combined signal. Using `pandas` is highly recommended for these time-series operations.

### Proposed Algorithm
1.  **Load Inputs:** The algorithm will take two inputs:
    - RMS energy timeline: `list[{'time': float, 'score': float}]`
    - Keyword score timeline: `list[{'time': float, 'score': float}]`

2.  **Create DataFrame:** Convert both timelines into a single `pandas.DataFrame` with 'time' as the index and columns for 'rms_score' and 'keyword_score'. Ensure the timelines are aligned.

3.  **Normalize Scores:** Raw RMS and keyword scores are on different scales. Normalize each to a 0-1 range to ensure they can be combined fairly.
    - `norm_score = (score - min_score) / (max_score - min_score)`

4.  **Calculate Combined Score:** Compute a unified score for each time step using a weighted sum. The weights can be configured to prioritize one signal over the other.
    - `combined_score = (w_rms * norm_rms_score) + (w_keyword * norm_keyword_score)`
    - Start with equal weights: `w_rms = 0.5`, `w_keyword = 0.5`.

5.  **Smooth the Signal:** To identify broader "hot zones" rather than noisy individual peaks, apply a rolling average to the `combined_score`. A window size of ~15 seconds is a good starting point.

6.  **Identify Candidate Segments:**
    - Set a dynamic threshold, for example, the 75th percentile of the smoothed scores.
    - Find contiguous blocks of time where the smoothed score is above this threshold.

7.  **Extract and Rank Highlights:**
    - For each candidate block, find the window (between 15-90s) with the highest average `combined_score`. This is the best highlight within that block.
    - A simpler, effective approach is to use a sliding window (e.g., 30 seconds) across the entire `combined_score` signal (before smoothing) and rank the windows by the sum of scores within them.

8.  **Merge and Select:**
    - After ranking the best highlight windows, merge any that overlap, keeping the one with the higher score.
    - Return the top 20 non-overlapping candidates.

### Example Implementation Sketch
```python
import pandas as pd

def detect_highlights(rms_timeline: list[dict], keyword_timeline: list[dict], top_n=20, min_len=15, max_len=90, w_rms=0.5, w_keyword=0.5) -> list[dict]:
    """
    Combines RMS and keyword scores to detect highlight clips.
    """
    # 1. Create and align DataFrame
    df_rms = pd.DataFrame(rms_timeline).set_index('time')
    df_keyword = pd.DataFrame(keyword_timeline).set_index('time')
    df = df_rms.join(df_keyword, how='outer').fillna(0).rename(columns={'score_x': 'rms_score', 'score_y': 'keyword_score'})

    # 2. Normalize scores
    df['rms_norm'] = (df['rms_score'] - df['rms_score'].min()) / (df['rms_score'].max() - df['rms_score'].min())
    df['keyword_norm'] = (df['keyword_score'] - df['keyword_score'].min()) / (df['keyword_score'].max() - df['keyword_score'].min())

    # 3. Calculate combined score
    df['combined_score'] = (w_rms * df['rms_norm']) + (w_keyword * df['keyword_norm'])

    # 4. Use a sliding window to find best segments
    best_segments = []
    window_size_frames = 30 # Example: 30s window
    
    # Assuming 1 frame per second from previous steps
    rolling_sum = df['combined_score'].rolling(window=window_size_frames).sum()

    # Find peaks in the rolling sum to identify candidate start times
    # (A more sophisticated peak finding or thresholding method would be used here)
    # For simplicity, let's just sort by score and manage overlaps.
    
    sorted_indices = rolling_sum.sort_values(ascending=False).index
    
    final_candidates = []
    for start_time in sorted_indices:
        if len(final_candidates) >= top_n:
            break
            
        end_time = start_time + window_size_frames
        score = rolling_sum[start_time]
        
        # Check for overlap with already selected candidates
        is_overlapping = any(
            max(c['start'], start_time) < min(c['end'], end_time)
            for c in final_candidates
        )
        
        if not is_overlapping:
            final_candidates.append({'start': start_time, 'end': end_time, 'score': score})

    return sorted(final_candidates, key=lambda x: x['start'])

```

## 3. Implementation Plan

### File Structure
1.  **Create New Module:**
    - `src/audio/highlight_detector.py`
2.  **Create Integration Tests:**
    - `tests/integration/audio/test_highlight_detector.py` (Integration test because it combines units)

### Implementation Steps
1.  **Implement the Algorithm:**
    - Inside `highlight_detector.py`, implement the `detect_highlights` function.
    - The function should accept the two timelines as arguments, along with configuration for weights and clip lengths.
2.  **Write Test Cases:**
    - This is an integration test, so it should test the collaboration of the components.
    - **Test 1: `test_highlight_detection_with_synthetic_data`**
        - Create two synthetic timelines (RMS and keyword).
        - Design them so there is a clear period where both signals are high (e.g., from t=30 to t=45).
        - Call `detect_highlights`.
        - Assert that the top returned candidate significantly overlaps with the synthetic "hot zone".
    - **Test 2: `test_no_highlights_when_signals_are_flat`**
        - Create two flat, low-value timelines.
        - Assert that `detect_highlights` returns an empty list or candidates with very low scores.
    - **Test 3: `test_merging_logic`**
        - Create synthetic data that would produce two high-scoring, overlapping windows.
        - Assert that only one of them (the one with the higher score) is present in the final output.

### Example Test Structure
```python
# tests/integration/audio/test_highlight_detector.py
import pytest
from src.audio.highlight_detector import detect_highlights

def generate_timeline(peak_start, peak_end, length=100):
    """Generates a simple timeline with a peak."""
    timeline = []
    for t in range(length):
        score = 0.0
        if peak_start <= t < peak_end:
            score = 1.0 # High score during peak
        timeline.append({'time': float(t), 'score': score + 0.1}) # Add baseline noise
    return timeline

def test_highlight_detection_with_aligned_peaks():
    # Both signals peak between 30s and 45s
    rms_timeline = generate_timeline(peak_start=30, peak_end=45, length=120)
    keyword_timeline = generate_timeline(peak_start=30, peak_end=45, length=120)
    
    candidates = detect_highlights(rms_timeline, keyword_timeline, top_n=1, min_len=15, max_len=30)
    
    assert len(candidates) == 1
    top_candidate = candidates[0]
    
    # The best 30s clip should heavily overlap with the 30-45s peak window
    assert top_candidate['start'] > 15
    assert top_candidate['end'] < 60
    assert (top_candidate['start'] + top_candidate['end']) / 2 == pytest.approx(37.5, abs=15)
```
This plan provides a robust framework for combining the analysis signals and producing meaningful highlight candidates.
