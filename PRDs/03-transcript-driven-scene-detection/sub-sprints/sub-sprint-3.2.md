# Sub-Sprint 3.2: Audio Analysis & Transcript Editing
**Duration:** Week 2 (5 days)
**Focus:** Implement audio processing features and transcript editing capabilities

## Overview
This sub-sprint builds on the transcription foundation to add audio analysis capabilities including silence detection, filler word removal, and transcript editing APIs that enable text-to-video mapping and clip extraction.

## Key Deliverables

### 1. Silence Detection Using librosa
- RMS energy analysis for pause identification
- Configurable silence thresholds (default: >1.5s)
- Natural pause detection vs. awkward silence
- Audio quality preservation during trimming

### 2. Filler Word Removal Service
- Common filler word identification ("um", "uh", "like", "you know")
- Audio smoothing algorithms for clean removal
- Click and artifact prevention
- Audio quality metrics monitoring

### 3. Transcript Editing API Development
- Text selection to video timestamp mapping
- Character position to time conversion
- Video segment extraction endpoints
- Real-time transcript editing capabilities

### 4. Audio Processing Pipeline
- Streamlined audio analysis workflow
- Batch processing capabilities
- Quality assurance checkpoints
- Performance optimization

## Acceptance Criteria

### AC1: Silence Detection
- [ ] RMS energy analysis implemented using librosa
- [ ] Identifies pauses longer than 1.5 seconds by default
- [ ] Configurable threshold settings (0.5s - 3.0s)
- [ ] Processing time <30 seconds for 10-minute video
- [ ] Natural pause detection reduces video length by 5-10%
- [ ] Audio sync preserved after silence trimming
- [ ] Quality check: Audio remains >25dB SNR

### AC2: Filler Word Removal
- [ ] Filler word dictionary with 20+ common fillers
- [ ] Audio smoothing algorithm removes clicks and artifacts
- [ ] Successfully removes 10 filler words without audio glitches
- [ ] Processing time <15 seconds for 5-minute transcript
- [ ] Audio quality maintains >25dB SNR after removal
- [ ] Configurable sensitivity settings for filler detection

### AC3: Transcript Editing API
- [ ] POST /api/transcript/edit - edit transcript with timestamps
- [ ] POST /api/videos/extract/text - extract video clip from text selection
- [ ] GET /api/transcript/{video_id}/segments - get available segments
- [ ] Text selection API accepts start/end character positions
- [ ] Video extraction maintains original quality (720p+)
- [ ] Text selection maps to precise video timestamps (±50ms)
- [ ] API response time <2 seconds for clip extraction

### AC4: Audio Processing Integration
- [ ] End-to-end pipeline from transcript to edited video
- [ ] Batch processing queue for multiple videos
- [ ] Progress tracking for long-running operations
- [ ] WebSocket notifications for processing status
- [ ] Error recovery and rollback capabilities

### AC5: Quality Assurance
- [ ] Unit tests for all audio processing functions
- [ ] Integration tests for API endpoints
- [ ] Performance benchmarks meeting targets
- [ ] Audio quality validation suite
- [ ] User acceptance testing with sample videos

## Technical Implementation Details

### Silence Detection Algorithm
```python
def detect_silence(audio_file, threshold=1.5, min_silence_db=-40):
    # Load audio with librosa
    y, sr = librosa.load(audio_file)

    # Calculate RMS energy
    rms = librosa.feature.rms(y=y)[0]

    # Convert to dB and identify silence
    rms_db = librosa.amplitude_to_db(rms)
    silence_frames = rms_db < min_silence_db

    # Convert frame indices to time
    silence_segments = librosa.frames_to_time(
        np.where(silence_frames)[0], sr=sr
    )

    # Filter segments longer than threshold
    return filter_long_silences(silence_segments, threshold)
```

### Filler Word Processing
```python
class FillerWordRemover:
    def __init__(self):
        self.filler_words = [
            'um', 'uh', 'like', 'you know', 'actually',
            'basically', 'literally', 'sort of', 'kind of'
        ]
        self.audio_smoother = AudioSmoother()

    def remove_fillers(self, transcript, audio_segments):
        # Identify filler words in transcript
        filler_segments = self.identify_fillers(transcript)

        # Apply audio smoothing
        cleaned_audio = self.audio_smoother.remove_segments(
            audio_segments, filler_segments
        )

        return cleaned_audio, updated_transcript
```

### Transcript Editing API
```python
@app.route('/api/videos/extract/text', methods=['POST'])
def extract_from_text():
    data = request.json
    video_id = data['video_id']
    start_char = data['start_character']
    end_char = data['end_character']

    # Convert character positions to timestamps
    start_time, end_time = char_to_time(
        video_id, start_char, end_char
    )

    # Extract video segment
    clip_path = extract_video_segment(
        video_id, start_time, end_time
    )

    return {
        'clip_url': clip_path,
        'duration': end_time - start_time,
        'start_time': start_time,
        'end_time': end_time
    }
```

### Database Schema Updates
```sql
-- Add audio analysis results
ALTER TABLE transcripts ADD COLUMN (
    silence_segments JSONB,
    filler_words JSONB,
    processing_status VARCHAR(50),
    audio_quality_score DECIMAL(4,2)
);

-- Track transcript edits
CREATE TABLE transcript_edits (
    id SERIAL PRIMARY KEY,
    transcript_id INTEGER REFERENCES transcripts(id),
    original_text TEXT,
    edited_text TEXT,
    start_character INTEGER,
    end_character INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Store extracted clips
CREATE TABLE video_clips (
    id SERIAL PRIMARY KEY,
    video_id INTEGER REFERENCES videos(id),
    start_time DECIMAL(10,3),
    end_time DECIMAL(10,3),
    text_selection TEXT,
    clip_path VARCHAR(500),
    created_at TIMESTAMP DEFAULT NOW()
);
```

## API Endpoints

### Audio Analysis
- `POST /api/audio/analyze-silence` - Analyze silence in audio
- `POST /api/audio/remove-fillers` - Remove filler words
- `GET /api/audio/quality/{video_id}` - Get audio quality metrics

### Transcript Editing
- `POST /api/transcript/edit` - Edit transcript with auto-timestamp updates
- `POST /api/videos/extract/text` - Extract video from text selection
- `GET /api/transcript/{video_id}/segments` - Get editable segments
- `PUT /api/transcript/{video_id}/words/{word_id}` - Update individual word

### Clip Management
- `GET /api/clips/{video_id}` - List all extracted clips
- `GET /api/clips/{clip_id}` - Get clip details
- `DELETE /api/clips/{clip_id}` - Delete extracted clip

## Dependencies
- Sub-Sprint 3.1 completed (transcription foundation)
- librosa library installed and configured
- FFmpeg for audio processing
- Sufficient storage for processed audio files
- Redis for job queue management

## Risks and Mitigations
- **Audio Quality Loss**: Implement quality checks and fallback options
- **Processing Time**: Use background jobs and progress notifications
- **Complex Audio**: Fallback to manual editing for difficult cases
- **Storage Requirements**: Implement cleanup policies and compression

## Success Metrics
- Silence detection accuracy >95% for clear audio
- Filler word removal with zero audio artifacts
- Text-to-video mapping accuracy ±50ms
- API response time <2s for clip extraction
- Audio quality >25dB SNR after processing
- User satisfaction score >4.0/5.0 for editing features

## Definition of Done
- All acceptance criteria met and tested
- Integration tests passing with >95% coverage
- Performance benchmarks meeting all targets
- API documentation complete and accurate
- User testing completed with positive feedback
- Code reviewed and merged to main branch
- Monitoring and alerting configured
- Rollback plan tested and documented