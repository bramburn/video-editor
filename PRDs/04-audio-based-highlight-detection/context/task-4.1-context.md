# Task 4.1: Implement RMS Energy Analysis Service

## 1. Objective
Create a service that analyzes the RMS (Root Mean Square) energy of a given audio file to identify and return time-stamped segments of high energy. These segments serve as the first input for the highlight detection algorithm.

## 2. Research & Analysis

### Key Tool: `librosa`
The `librosa` library is the industry standard for audio analysis in Python. The core function for this task is `librosa.feature.rms()`.

- **Function:** `librosa.feature.rms(y, frame_length, hop_length)`
  - `y`: The audio time series (as a NumPy array).
  - `frame_length`: The number of samples per frame for analysis. A larger value gives smoother results but less temporal precision. `2048` is a common value.
  - `hop_length`: The number of samples to advance between frames. `512` is a common value.

### Detection Strategy
A simple and effective method for detecting "highlights" is to use a dynamic threshold.

1.  **Calculate RMS:** Compute the RMS energy for the entire audio clip.
2.  **Set Threshold:** Determine a threshold based on the audio's own characteristics. A value like `median(rms_values) * 1.5` is a good starting point, making it robust against clips with varying overall loudness.
3.  **Identify Peaks:** Iterate through the RMS values. Segments where the energy is consistently above the threshold are marked as high-energy zones.
4.  **Convert to Time:** Use `librosa.frames_to_time()` to convert the frame indices of the detected segments into seconds.

### Example Implementation
```python
import librosa
import numpy as np

def find_high_energy_segments(y: np.ndarray, sr: int, frame_length=2048, hop_length=512, threshold_multiplier=1.5) -> list[dict]:
    """
    Analyzes an audio time series and returns high-energy segments.

    Args:
        y (np.ndarray): The audio time series.
        sr (int): The sampling rate of the audio.
        frame_length (int): Length of the FFT window.
        hop_length (int): Number of samples between successive frames.
        threshold_multiplier (float): Multiplier for the median RMS to set the threshold.

    Returns:
        list[dict]: A list of dictionaries, each with 'start' and 'end' times in seconds.
    """
    rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop_length)
    
    threshold = np.median(rms) * threshold_multiplier
    
    segments = []
    in_segment = False
    start_time = 0

    for i, rms_val in enumerate(rms):
        if rms_val > threshold and not in_segment:
            start_time = times[i]
            in_segment = True
        elif rms_val <= threshold and in_segment:
            end_time = times[i]
            segments.append({'start': start_time, 'end': end_time})
            in_segment = False
            
    # If the segment is still open at the end of the audio
    if in_segment:
        segments.append({'start': start_time, 'end': times[-1]})
        
    return segments

# Wrapper function to handle file loading
def analyze_rms_from_file(audio_path: str, **kwargs) -> list[dict]:
    """Loads an audio file and analyzes it for high-energy segments."""
    y, sr = librosa.load(audio_path)
    return find_high_energy_segments(y, sr, **kwargs)

```

## 3. Implementation Plan

### File Structure
Based on the existing project structure, the new audio analysis components should be placed in a dedicated `audio` package.

1.  **Create New Module:**
    - `src/audio/energy_analyzer.py`

2.  **Implement the Service:**
    - Inside `energy_analyzer.py`, implement the `analyze_rms_from_file` and `find_high_energy_segments` functions as detailed in the research section.
    - The main service function should accept a file path and return the list of segment dictionaries.
    - Ensure the core logic is separate to allow for testing with `numpy` arrays directly.

3.  **Create Unit Tests:**
    - `tests/unit/audio/test_energy_analyzer.py`

4.  **Write Test Cases:**
    - Create a test file that **does not** depend on external audio files.
    - Generate a synthetic audio signal using `numpy`. For example, a simple sine wave that is quiet, then loud, then quiet again.
    - **Test 1: `test_find_high_energy_segments_with_synthetic_audio`**
        - Create a `numpy` array representing an audio signal with a clear peak.
        - Call `find_high_energy_segments` with this array.
        - Assert that the function returns exactly one segment.
        - Assert that the `start` and `end` times of the returned segment are within an acceptable tolerance of the synthetic peak's boundaries.
    - **Test 2: `test_no_segments_found_in_flat_signal`**
        - Create a `numpy` array with constant amplitude.
        - Assert that `find_high_energy_segments` returns an empty list.

### Example Test Structure:
```python
# tests/unit/audio/test_energy_analyzer.py
import numpy as np
import pytest
from src.audio.energy_analyzer import find_high_energy_segments

def test_find_high_energy_segments_with_synthetic_audio():
    sr = 22050  # Sample rate
    duration = 5  # seconds
    samples = int(sr * duration)
    
    # Create a quiet signal
    y = np.random.uniform(low=-0.1, high=0.1, size=(samples,))
    
    # Add a loud segment in the middle (from 2s to 3s)
    start_loud = int(sr * 2)
    end_loud = int(sr * 3)
    y[start_loud:end_loud] = np.random.uniform(low=-0.9, high=0.9, size=(end_loud - start_loud,))
    
    segments = find_high_energy_segments(y, sr, threshold_multiplier=1.5)
    
    assert len(segments) >= 1
    # Check if a segment covering the loud part was found
    found = any(s['start'] < 2.5 and s['end'] > 2.5 for s in segments)
    assert found, "Did not find the high-energy segment in the synthetic audio."

```
This plan provides a clear path to implementing the RMS energy analysis service in a way that is modular, testable, and consistent with the existing codebase.
