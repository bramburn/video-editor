# Codebase Analysis: Transcript-Driven Scene Detection

## Existing Assembly.ai Integration

### Found Components
1. **AssemblyAI Client** (`src/api_clients/assemblyai_client.py`)
   - Basic client wrapper with API key management
   - `submit_transcription()` method for job submission
   - Dynamic SDK import with error handling
   - Settings integration via `src/config/settings.py`

2. **AssemblyAI Webhook** (`src/webhooks/assemblyai_webhook.py`)
   - FastAPI router for webhook endpoints
   - POST `/webhooks/assemblyai` endpoint
   - Optional FastAPI import pattern for graceful degradation
   - Basic payload reception (TODO: signature verification)

3. **Configuration Management** (`src/config/settings.py`)
   - Assembly.ai API key configuration
   - Environment variable loading with .env support
   - Settings validation and missing key detection

### Architectural Patterns Identified
- **Optional Import Pattern**: Graceful handling when FastAPI/SDKs not installed
- **Settings Pattern**: Centralized configuration with environment variable support
- **Client Wrapper Pattern**: Clean API abstraction with error handling
- **Router Pattern**: Modular FastAPI router inclusion in main app

## Missing Components (New Implementation Required)

### Audio Processing (librosa)
- No existing librosa integration found
- Need to create audio analysis services
- Silence detection and filler word removal to be implemented

### Database Models
- No transcript storage models found in `src/models/` (directory empty)
- Need to create transcript schema with JSONB support
- Speaker diarization and word-level timestamp storage required

### API Endpoints
- Basic webhook structure exists but no transcription API endpoints
- Need to implement transcript editing endpoints
- Audio analysis endpoints to be created

### Video Processing
- No existing video segment extraction found
- Need FFmpeg integration for video processing
- Text-to-video mapping functionality required

## Implementation Strategy

### Phase 1: Extend Existing Assembly.ai Integration
- Enhance `src/api_clients/assemblyai_client.py` with word-level timestamps
- Add speaker diarization configuration options
- Implement proper error handling and retry logic

### Phase 2: Database Schema Implementation
- Create transcript models in `src/models/transcript.py`
- Design JSONB schema for word-level data
- Implement database migrations

### Phase 3: Audio Processing Services
- Create `src/services/audio_analysis.py` for librosa integration
- Implement silence detection algorithms
- Create filler word removal with audio smoothing

### Phase 4: API Development
- Extend FastAPI app with transcription endpoints
- Implement transcript editing APIs
- Create video segment extraction endpoints

## File Structure for Implementation

```
src/
├── api_clients/
│   └── assemblyai_client.py (enhance existing)
├── models/
│   └── transcript.py (new)
├── services/
│   ├── audio_analysis.py (new)
│   ├── transcript_parser.py (new)
│   └── video_extractor.py (new)
├── api/
│   └── v1/
│       ├── transcriptions.py (new)
│       ├── audio.py (new)
│       └── videos.py (new)
└── webhooks/
    └── assemblyai_webhook.py (enhance existing)
```

## Dependencies to Add

### Python Packages
- `librosa` (v0.10.0+) for audio analysis
- `soundfile` (v0.12.0+) for audio I/O
- `sqlalchemy` (v2.0+) for database models
- `alembic` (v1.12+) for database migrations
- `ffmpeg-python` (v0.2.0+) for video processing

### Database Requirements
- PostgreSQL with JSONB column support
- Indexes on video_id, timestamps, speaker labels
- Migration scripts for schema updates

## Integration Points

### Existing Code to Extend
1. `src/api_clients/assemblyai_client.py` - Add word-level timestamp support
2. `src/webhooks/assemblyai_webhook.py` - Add proper payload processing
3. `src/config/settings.py` - Add audio processing configuration
4. `src/api/app.py` - Include new API routers

### New Code to Create
1. Audio analysis services with librosa integration
2. Transcript database models and migrations
3. API endpoints for transcript editing
4. Video segment extraction functionality

## Performance Considerations

### Assembly.ai Integration
- Implement job queuing for rate limit management
- Add caching for transcription results
- Background processing for long audio files

### Audio Processing
- Streaming audio processing for large files
- Efficient silence detection algorithms
- Memory management for audio buffers

### Database Operations
- Optimized JSONB queries for transcript retrieval
- Proper indexing for timestamp-based searches
- Connection pooling for concurrent operations