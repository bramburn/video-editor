# Dependencies: Transcript-Driven Scene Detection

## Previous PRDs
- PRD 01: Environment & API Setup (required for Assembly.ai integration)
- PRD 02: Video Ingestion & Basic Resizing (required for video processing pipeline)

## External APIs
- **Assembly.ai**: Transcription service with word-level timestamps, speaker diarization, and sentiment analysis

## Python Libraries

### Core Transcription & Audio Processing
- **Assembly.ai SDK**: Official Python client for transcription services (v0.20.0+)
- **librosa**: Audio analysis for silence detection and processing (v0.10.0+)
- **soundfile**: Audio file loading and saving support (v0.12.0+)
- **numpy**: Numerical computing for audio processing arrays (v1.24.0+, inherited from PRD 02)

### Database & ORM
- **SQLAlchemy**: ORM for transcript database models (v2.0+, new)
- **Alembic**: Database migration management (v1.12+, new)
- **asyncpg**: Async PostgreSQL driver (v0.29.0+, inherited from PRD 01)

### Video Processing
- **ffmpeg-python**: Video processing and segment extraction (v0.2.0+, new)
- **MoviePy**: Video editing and composition (v1.0.3+, inherited from PRD 01)

### NLP & Text Processing
- **spaCy**: NLP processing for transcript parsing and text analysis (v3.7.0+, inherited from PRD 01)
- **en_core_web_sm**: spaCy English language model for NLP (inherited from PRD 01)
- **LangChain**: AI workflow orchestration for transcript processing (v0.1.0+, inherited from PRD 01)

### Testing & Development (from testing-strategy.md)
- **pytest**: Testing framework for unit and integration tests (v7.4.0+, inherited from PRD 01)
- **pytest-asyncio**: Async testing support for transcription services (v0.21.0+, inherited from PRD 01)
- **pytest-cov**: Coverage reporting for pytest (v4.1.0+, inherited from PRD 01)
- **respx**: Mock HTTP responses for Assembly.ai API testing (v0.20.0+)
- **factory-boy**: Factory pattern for test data generation (v3.3.0+, inherited from PRD 01)

## System Requirements

### Development Environment
- Python 3.11+ with Assembly.ai SDK support (inherited from PRD 01)
- Assembly.ai API key with transcription permissions
- PostgreSQL with JSONB column for transcript storage (v15.0+, inherited from PRD 01)
- Redis for caching transcription results (v7.2+, inherited from PRD 01)

### Production Infrastructure
- Assembly.ai account with transcription quota
- PostgreSQL database optimized for JSONB queries
- Redis for caching transcription results
- Sufficient storage for transcript files and metadata

## Database Requirements
- PostgreSQL with JSONB column support for transcript storage (v15.0+, inherited from PRD 01)
- Database indexes on video_id, timestamps, and speaker labels
- Migration scripts for schema updates using Alembic
- Connection pooling for concurrent operations

## Audio Processing Requirements
- librosa for RMS energy analysis
- Audio smoothing algorithms for filler word removal
- Sample rate handling for various input formats
- Silence detection with configurable thresholds (>1.5s)

## Implementation Context

### Existing Code Integration
- **Assembly.ai Client**: [`src/api_clients/assemblyai_client.py`](src/api_clients/assemblyai_client.py:1) - Requires word-level timestamp enhancement
- **FastAPI Router Pattern**: [`src/api/app.py`](src/api/app.py:25-30) - Follow existing router inclusion pattern
- **Settings Management**: [`src/config/settings.py`](src/config/settings.py:1) - Add audio processing configuration

### New Implementation Requirements
- **Audio Services**: Create `src/services/audio_analysis.py`, `src/services/transcript_processor.py`
- **Database Models**: Create `src/models/transcript.py` with SQLAlchemy models
- **API Endpoints**: Create `src/api/v1/transcriptions.py`, `src/api/v1/audio.py`, `src/api/v1/videos.py`
- **Migrations**: Database migration scripts for transcript storage schema

## Transcription Requirements
- Word-level timestamp accuracy within ±50ms
- Speaker diarization accuracy >90% for clear audio
- Support for multiple speakers in single transcript
- Processing time <3 min for 30-min video
- Word Error Rate (WER) <8% for clear audio

## Integration Points

This PRD enables subsequent functionality:
- PRD 04: Audio-Based Highlight Detection (requires transcript and audio analysis)
- PRD 05: Assembly.ai Deep Analysis (requires transcription foundation)
- PRD 06: Transcript-Driven B-Roll Engine (requires text-to-video mapping)
- PRD 08: Auto Clipping Orchestration (requires transcript editing capabilities)

## Version Compatibility Matrix

| Component | Minimum Version | Recommended Version | Inherited From | Compatibility Notes |
|-----------|----------------|-------------------|----------------|-------------------|
| Python | 3.11.0 | 3.11.9 | PRD 01 | Required for async/await and modern syntax |
| Assembly.ai SDK | 0.20.0 | 0.21.0 | PRD 01 | Transcription service integration |
| librosa | 0.10.0 | 0.10.1 | PRD 01 | Audio analysis and processing |
| soundfile | 0.12.0 | 0.12.1 | New | Audio file I/O support |
| numpy | 1.24.0 | 1.25.0 | PRD 02 | Numerical computing for audio arrays |
| spaCy | 3.7.0 | 3.7.2 | PRD 01 | NLP processing for transcripts |
| LangChain | 0.1.0 | 0.1.5 | PRD 01 | AI workflow orchestration |
| PostgreSQL | 15.0 | 15.4 | PRD 01 | JSONB storage for transcripts |
| Redis | 7.2 | 7.2.3 | PRD 01 | Caching layer for results |
| pytest | 7.4.0 | 7.4.3 | PRD 01 | Testing framework |
| respx | 0.20.0 | 0.20.2 | New | Mock Assembly.ai API responses |
| SQLAlchemy | 2.0.0 | 2.0.23 | New | ORM for transcript database models |
| Alembic | 1.12.0 | 1.12.1 | New | Database migration management |
| asyncpg | 0.29.0 | 0.29.0 | PRD 01 | Async PostgreSQL driver |
| ffmpeg-python | 0.2.0 | 0.2.0 | New | Video processing and segment extraction |
| MoviePy | 1.0.3 | 1.0.3 | PRD 01 | Video editing and composition |

## Known Compatibility Issues

### Audio Processing Dependencies
- **librosa + soundfile**: Ensure compatible versions for audio format support
- **numpy version**: All audio processing packages must use compatible NumPy versions
- **Platform-specific**: Windows may need additional audio codec support

### Database & ORM Dependencies
- **SQLAlchemy 2.0+**: Requires async/await syntax patterns, ensure compatibility with FastAPI
- **Alembic + asyncpg**: Ensure proper async database connection configuration
- **PostgreSQL JSONB**: Requires PostgreSQL 15.0+ for optimal JSONB query performance

### Video Processing Dependencies
- **ffmpeg-python + MoviePy**: Ensure compatible FFmpeg system installation
- **Cross-platform**: FFmpeg path configuration varies by operating system
- **Memory usage**: Large video files may require memory optimization

### Assembly.ai Integration
- **Rate limits**: Implement proper rate limiting for production usage
- **Webhook handling**: Ensure async compatibility with FastAPI (from PRD 01)
- **Error handling**: Proper timeout and retry logic for network issues

## Performance Requirements

### Transcription Speed
- Process 30-min video in <3 min
- Handle concurrent transcription jobs without degradation
- Cache frequently requested transcriptions using Redis (from PRD 01)

### Storage Efficiency
- Compressed transcript storage <10MB for 30-min video
- JSONB query performance <100ms for transcript retrieval
- Efficient indexing for timestamp-based searches

## Security Requirements

### API Security
- Assembly.ai API key stored securely
- Rate limiting for transcription requests
- Input validation for audio files
- Audit logging for all transcription operations

### Data Privacy
- PII redaction options for sensitive information
- Secure storage of transcript data
- User consent management for transcription processing
- Compliance with data protection regulations