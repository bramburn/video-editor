# PRD 03: Transcript-Driven Scene Detection

## 1. Title & Overview

**Project:** AI Video Repurposing Platform - Transcript-Driven Scene Detection
**Summary:** This sprint implements Assembly.ai integration for transcription with word-level timestamps, speaker diarization, and transcript parsing that maps text to video segments. It includes silence detection, filler word removal, and transcript editing API.
**Dependencies:** PRD 01: Environment & API Setup, PRD 02: Video Ingestion & Basic Resizing

## 2. Goals & Success Metrics

**Business Objectives:**
- Enable precise text-to-video mapping for accurate content selection
- Implement speaker identification for multi-person conversations
- Reduce video length naturally through intelligent silence removal
- Provide transcript editing capabilities for manual refinement
- Establish foundation for AI-powered content analysis

**Developer & System Success Metrics:**
- Transcribe 30-min video with <8% WER (Word Error Rate)
- Text selection maps to video with frame-level accuracy (±50ms)
- Remove 10 filler words without audio glitches
- Silence trimming reduces video length by 5-10% naturally
- Transcript editing API responds in <2s

## 3. User Personas

**David (Backend Developer):** Responsible for implementing transcription services and transcript-to-video mapping algorithms.

**Sarah (Video Editor):** Needs accurate transcripts with timestamps for precise editing and wants to select specific text segments to extract video clips.

**Alex (Content Creator):** Wants to automatically identify different speakers in videos and remove awkward pauses for better flow.

## 4. Requirements Breakdown

| Phase | Sprint | User Story | Acceptance Criteria | Duration |
|---------|---------|-------------|-------------------|----------|
| **Phase 1: Foundation** | **Sprint 3: Assembly.ai Integration** | As David, I want to integrate Assembly.ai for transcription with word-level timestamps so that I can map text to precise video segments. | 1. Assembly.ai SDK is installed and configured<br>2. Word-level timestamps are accurate within ±50ms<br>3. Transcription includes speaker diarization tags (Speaker 0, Speaker 1)<br>4. Processing time <3 min for 10-min video<br>5. Transcription results are stored in PostgreSQL with JSONB metadata | **2 Weeks** |
| | | As David, I want to implement transcript parser that maps text to video segments so that users can select text to extract corresponding clips. | 1. Parser creates time-coded transcript with word boundaries<br>2. Text selection API accepts start/end character positions<br>3. Video segment extraction maintains frame accuracy<br>4. Parser handles overlapping speakers correctly<br>5. API response time <500ms | |
| | | As Alex, I want to implement silence detection using librosa so that I can automatically trim long pauses from videos. | 1. RMS energy analysis identifies pauses >1.5s<br>2. Silence trimming maintains audio quality<br>3. Processing time <30s for 10-min video<br>4. Natural pause detection reduces video length by 5-10%<br>5. Audio sync is preserved after trimming | |
| | | As Sarah, I want filler word removal service so that I can clean up transcripts of verbal tics. | 1. Service identifies common filler words ("um", "uh", "like")<br>2. Audio smoothing removes clicks and artifacts<br>3. Processing removes 10 filler words without glitches<br>4. Audio quality remains >25dB SNR<br>5. Processing time <15s for 5-min transcript | |
| | | As Alex, I want transcript editing API so that I can select text and extract video clips programmatically. | 1. API endpoint accepts text selection with start/end positions<br>2. Video extraction maintains original quality<br>3. Text selection maps to precise video timestamps<br>4. API returns clip metadata with duration<br>5. Processing time <2s for clip extraction | |

## 5. Timeline & Sprints

**Total Estimated Time:** 2 Weeks
**Sprint 3:** Transcript-Driven Scene Detection (2 Weeks)

## 6. Risks & Assumptions

**Assumptions:**
- Assembly.ai provides reliable transcription service with word-level timestamps
- Users have clear audio quality for accurate transcription
- librosa can efficiently process audio files for silence detection
- PostgreSQL can handle JSONB metadata storage efficiently

**Risks:**
- Assembly.ai rate limits may be exceeded during processing
  - **Mitigation:** Implement job queuing and rate limiting
- Transcription accuracy may be poor for low-quality audio
  - **Mitigation:** Implement audio quality checks and user notifications
- Silence detection may remove important content
  - **Mitigation:** Provide user override options and conservative thresholds
- Large transcript files may slow down parsing and processing
  - **Mitigation:** Implement streaming processing and pagination

## 7. Success Metrics

- Transcribe 30-min video with <8% WER (Word Error Rate)
- Text selection maps to video with frame-level accuracy (±50ms)
- Remove 10 filler words without audio glitches
- Silence trimming reduces video length by 5-10% naturally
- Transcript editing API responds in <2s
- Processing time <3 min for 10-min video
- Speaker diarization accuracy >90% for clear audio

## 8. Dependencies & Technical Requirements

**Previous PRDs:**
- PRD 01: Environment & API Setup (required for Assembly.ai integration)
- PRD 02: Video Ingestion & Basic Resizing (required for video processing)

**External APIs:**
- Assembly.ai API (transcription, speaker diarization, word-level timestamps)

**Python Libraries:**

***Core Transcription & Audio Processing***
- **Assembly.ai SDK**: Official Python client for transcription services (v0.20.0+)
- **librosa**: Audio analysis for silence detection and processing (v0.10.0+)
- **soundfile**: Audio file loading and saving support (v0.12.0+)
- **numpy**: Numerical computing for audio processing arrays (v1.24.0+, inherited from PRD 02)

***NLP & Text Processing***
- **spaCy**: NLP processing for transcript parsing and text analysis (v3.7.0+, inherited from PRD 01)
- **en_core_web_sm**: spaCy English language model for NLP (inherited from PRD 01)
- **LangChain**: AI workflow orchestration for transcript processing (v0.1.0+, inherited from PRD 01)

***Testing & Development***
- **pytest**: Testing framework for unit and integration tests (v7.4.0+, inherited from PRD 01)
- **pytest-asyncio**: Async testing support for transcription services (v0.21.0+, inherited from PRD 01)
- **pytest-cov**: Coverage reporting for pytest (v4.1.0+, inherited from PRD 01)
- **respx**: Mock HTTP responses for Assembly.ai API testing (v0.20.0+)
- **factory-boy**: Factory pattern for test data generation (v3.3.0+, inherited from PRD 01)

**Database Requirements:**
- PostgreSQL with JSONB column for transcript storage
- Indexes on video_id, timestamps, and speaker labels

**Audio Processing:**
- librosa for RMS energy analysis
- Audio smoothing algorithms for filler word removal
- Sample rate handling for various input formats

## Integration Points

This PRD enables subsequent functionality:
- PRD 04: Audio-Based Highlight Detection (requires transcript and audio analysis)
- PRD 05: Assembly.ai Deep Analysis (requires transcription foundation)
- PRD 06: Transcript-Driven B-Roll Engine (requires text-to-video mapping)
- PRD 08: Auto Clipping Orchestration (requires transcript editing capabilities)
## Implementation Context

### Existing Codebase Analysis

#### Assembly.ai Integration Foundation
**Found Components:**
- **Client Wrapper**: [`src/api_clients/assemblyai_client.py`](src/api_clients/assemblyai_client.py:1) - Basic Assembly.ai SDK integration with API key management
- **Webhook Handler**: [`src/webhooks/assemblyai_webhook.py`](src/webhooks/assemblyai_webhook.py:1) - FastAPI router for transcription callbacks
- **Configuration**: [`src/config/settings.py`](src/config/settings.py:44-46) - Centralized settings with Assembly.ai API key support

**Enhancement Requirements:**
- Extend [`AssemblyAIClient.submit_transcription()`](src/api_clients/assemblyai_client.py:18) with word-level timestamp support
- Add speaker diarization configuration options
- Implement proper error handling and retry logic
- Enhance webhook payload processing with signature verification

#### API Architecture Patterns
**Existing Patterns:**
- **Optional Import Pattern**: Graceful degradation when FastAPI/SDKs not installed
- **Router Pattern**: Modular FastAPI router inclusion in [`src/api/app.py`](src/api/app.py:25-30)
- **Settings Pattern**: Environment variable configuration with validation

**Implementation Strategy:**
- Follow existing router pattern for new API endpoints
- Maintain optional import pattern for new dependencies
- Use centralized settings management for audio processing configuration

### New Implementation Requirements

#### Audio Processing Services (librosa Integration)
**Files to Create:**
- [`src/services/audio_analysis.py`](src/services/audio_analysis.py) - librosa-based silence detection and audio processing
- [`src/services/transcript_processor.py`](src/services/transcript_processor.py) - Filler word detection and removal
- [`src/services/video_processor.py`](src/services/video_processor.py) - Video segment extraction and processing

**Implementation Details:**
- Use librosa for RMS energy analysis (silence detection >1.5s)
- Implement audio smoothing algorithms for filler word removal
- Create configurable thresholds for silence detection
- Maintain audio quality >25dB SNR after processing

#### Database Schema Design
**Files to Create:**
- [`src/models/transcript.py`](src/models/transcript.py) - SQLAlchemy models for transcript storage
- [`migrations/versions/001_create_transcripts.py`](migrations/versions/001_create_transcripts.py) - Database migration scripts

**Schema Requirements:**
- JSONB columns for word-level timestamps and metadata
- Speaker diarization data storage with confidence scores
- Indexes on video_id, timestamps, and speaker labels
- Support for transcript editing and versioning

#### API Endpoints Development
**Files to Create:**
- [`src/api/v1/transcriptions.py`](src/api/v1/transcriptions.py) - Transcription job management
- [`src/api/v1/audio.py`](src/api/v1/audio.py) - Audio analysis endpoints
- [`src/api/v1/videos.py`](src/api/v1/videos.py) - Video segment extraction

**Endpoint Specifications:**
- POST /api/v1/transcriptions - Submit transcription jobs
- GET /api/v1/transcriptions/{job_id} - Monitor transcription status
- POST /api/v1/audio/analyze-silence - Silence detection analysis
- POST /api/v1/audio/remove-fillers - Filler word removal
- POST /api/v1/videos/extract/text - Text-to-video segment extraction

### Architectural Patterns to Follow

#### Service Layer Pattern
**Implementation:**
- Separate business logic from API controllers
- Create dedicated service classes for each domain (audio, transcript, video)
- Implement proper error handling and logging in service layer
- Use dependency injection for service management

#### Repository Pattern
**Implementation:**
- Abstract database operations behind repository interfaces
- Create repository classes for transcript, speaker, and audio data
- Implement proper transaction management and connection handling
- Use SQLAlchemy ORM with proper session management

#### Background Job Pattern
**Implementation:**
- Use background processing for long-running transcription jobs
- Implement job queuing with Redis (from PRD 01)
- Create job status tracking and progress monitoring
- Handle job failures and retry logic

#### Error Handling Pattern
**Implementation:**
- Consistent error response format across all endpoints
- Proper HTTP status codes for different error types
- Detailed error logging with correlation IDs
- Graceful degradation for external service failures

### File Structure for Implementation

```
src/
├── api_clients/
│   └── assemblyai_client.py (enhance existing)
├── models/
│   └── transcript.py (new)
├── services/
│   ├── audio_analysis.py (new)
│   ├── transcript_processor.py (new)
│   └── video_processor.py (new)
├── api/
│   └── v1/
│       ├── transcriptions.py (new)
│       ├── audio.py (new)
│       └── videos.py (new)
└── webhooks/
    └── assemblyai_webhook.py (enhance existing)
```

### Dependencies to Add

#### Python Packages
- `librosa` (v0.10.0+) for audio analysis
- `soundfile` (v0.12.0+) for audio I/O
- `sqlalchemy` (v2.0+) for database models
- `alembic` (v1.12+) for database migrations
- `ffmpeg-python` (v0.2.0+) for video processing

#### Database Requirements
- PostgreSQL with JSONB column support
- Indexes on video_id, timestamps, speaker labels
- Migration scripts for schema updates

### Integration Points

#### Existing Code to Enhance
1. [`src/api_clients/assemblyai_client.py`](src/api_clients/assemblyai_client.py:1) - Add word-level timestamp support
2. [`src/webhooks/assemblyai_webhook.py`](src/webhooks/assemblyai_webhook.py:1) - Add proper payload processing
3. [`src/config/settings.py`](src/config/settings.py:1) - Add audio processing configuration
4. [`src/api/app.py`](src/api/app.py:1) - Include new API routers

#### New Code to Create
1. Audio analysis services with librosa integration
2. Transcript database models and migrations
3. API endpoints for transcript editing
4. Video segment extraction functionality

### Performance Considerations

#### Assembly.ai Integration
- Implement job queuing for rate limit management
- Add caching for transcription results using Redis
- Background processing for long audio files
- Proper timeout and retry logic

#### Audio Processing
- Streaming audio processing for large files
- Efficient silence detection algorithms
- Memory management for audio buffers
- Configurable processing thresholds

#### Database Operations
- Optimized JSONB queries for transcript retrieval
- Proper indexing for timestamp-based searches
- Connection pooling for concurrent operations
