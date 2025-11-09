# Sub-Sprint 3.1: Assembly.ai Integration & Transcription Foundation
**Duration:** Week 1 (5 days)
**Focus:** Establish transcription foundation with Assembly.ai API integration

## Overview
This sub-sprint implements the core transcription infrastructure including Assembly.ai API integration, word-level timestamp processing, speaker diarization, and database schema design for transcript storage.

## Key Deliverables

### 1. Assembly.ai API Integration
- Assembly.ai SDK installation and configuration
- API authentication and rate limiting implementation
- Transcription job submission and monitoring
- Error handling and retry mechanisms

### 2. Word-Level Timestamp Processing
- Transcript parser for word-level timestamps
- Time-coded transcript data structure
- Character position to video timestamp mapping
- Validation of timestamp accuracy (±50ms)

### 3. Speaker Diarization Implementation
- Speaker identification and labeling (Speaker 0, Speaker 1, etc.)
- Speaker change detection in transcript
- Multi-speaker conversation handling
- Speaker metadata storage

### 4. Database Schema Design
- PostgreSQL tables for transcript storage
- JSONB metadata structure for word-level data
- Indexes on video_id, timestamps, speaker labels
- Migration scripts and schema validation

## Acceptance Criteria

### AC1: Assembly.ai Integration
- [ ] Assembly.ai SDK v3.0+ installed and configured
- [ ] API key securely stored in environment variables
- [ ] Transcription submission accepts video/audio file URLs
- [ ] Job status polling implemented with exponential backoff
- [ ] Rate limiting respects Assembly.ai API limits (60 requests/minute)
- [ ] Error handling covers network failures, API errors, and file format issues

### AC2: Transcription Processing
- [ ] Word-level timestamps extracted with ±50ms accuracy
- [ ] Processing time <3 minutes for 10-minute video
- [ ] Transcript format includes word, start_time, end_time, confidence
- [ ] Handles multiple audio formats (MP3, WAV, M4A)
- [ ] Automatic retry for failed transcription jobs (max 3 attempts)

### AC3: Speaker Diarization
- [ ] Speaker labels applied to transcript segments
- [ ] Minimum 90% accuracy for clear audio samples
- [ ] Handles 2-4 speakers per transcript
- [ ] Speaker change boundaries identified within 0.5 seconds
- [ ] Speaker metadata stored with confidence scores

### AC4: Database Implementation
- [ ] transcripts table with video_id, raw_transcript, metadata JSONB
- [ ] words table with word, start_time, end_time, speaker_id, confidence
- [ ] speakers table with speaker_id, gender_estimate, confidence_score
- [ ] Indexes created on video_id, start_time, end_time, speaker_id
- [ ] Migration script version 3.1.0 created and tested

### AC5: API Endpoints
- [ ] POST /api/transcriptions - submit transcription job
- [ ] GET /api/transcriptions/{job_id} - check transcription status
- [ ] GET /api/transcriptions/{video_id} - retrieve completed transcript
- [ ] GET /api/transcriptions/{video_id}/words - get word-level data
- [ ] GET /api/transcriptions/{video_id}/speakers - get speaker information

## Technical Implementation Details

### Assembly.ai Integration
```python
# Key integration components
- assemblyai.Client configuration
- TranscriptionConfig with speaker_labels=True
- Word timestamps enabled via config
- Auto-chapters for content segmentation
- Sentiment analysis for future features
```

### Database Schema
```sql
-- Core tables for transcript foundation
CREATE TABLE transcripts (
    id SERIAL PRIMARY KEY,
    video_id INTEGER REFERENCES videos(id),
    raw_transcript TEXT,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE words (
    id SERIAL PRIMARY KEY,
    transcript_id INTEGER REFERENCES transcripts(id),
    word TEXT NOT NULL,
    start_time DECIMAL(10,3),
    end_time DECIMAL(10,3),
    speaker_id INTEGER,
    confidence DECIMAL(4,3)
);
```

### API Response Format
```json
{
    "transcript_id": 123,
    "video_id": 456,
    "words": [
        {
            "word": "Hello",
            "start": 1.234,
            "end": 1.567,
            "speaker": 0,
            "confidence": 0.956
        }
    ],
    "speakers": [
        {
            "speaker_id": 0,
            "segments": 15,
            "total_duration": 45.67
        }
    ]
}
```

## Dependencies
- Assembly.ai API account and credits
- PostgreSQL database with JSONB support
- PRD 01: Environment & API Setup completed
- PRD 02: Video Ingestion & Basic Resizing completed

## Risks and Mitigations
- **Rate Limiting**: Implement job queue and processing delays
- **API Failures**: Circuit breaker pattern and fallback transcription services
- **Audio Quality**: Pre-processing validation and quality checks
- **Large Files**: Streaming upload and chunked processing

## Success Metrics
- Transcription accuracy <8% WER for clear audio
- Processing time <3 min for 10-min video
- API response time <500ms for transcript retrieval
- 99.9% uptime for transcription endpoints
- Zero data loss in transcript storage

## Definition of Done
- All acceptance criteria met and tested
- Code reviewed and merged to main branch
- Database migrations applied to staging
- API documentation updated
- Integration tests passing with >90% coverage
- Performance benchmarks meeting targets
- Security scan completed with no critical issues