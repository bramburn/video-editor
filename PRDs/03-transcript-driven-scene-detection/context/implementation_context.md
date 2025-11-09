# Implementation Context: Transcript-Driven Scene Detection

## Existing Codebase Analysis

### Assembly.ai Integration Foundation
**Found Components:**
- **Client Wrapper**: [`src/api_clients/assemblyai_client.py`](src/api_clients/assemblyai_client.py:1) - Basic Assembly.ai SDK integration with API key management
- **Webhook Handler**: [`src/webhooks/assemblyai_webhook.py`](src/webhooks/assemblyai_webhook.py:1) - FastAPI router for transcription callbacks
- **Configuration**: [`src/config/settings.py`](src/config/settings.py:44-46) - Centralized settings with Assembly.ai API key support

**Enhancement Requirements:**
- Extend [`AssemblyAIClient.submit_transcription()`](src/api_clients/assemblyai_client.py:18) with word-level timestamp support
- Add speaker diarization configuration options
- Implement proper error handling and retry logic
- Enhance webhook payload processing with signature verification

### API Architecture Patterns
**Existing Patterns:**
- **Optional Import Pattern**: Graceful degradation when FastAPI/SDKs not installed
- **Router Pattern**: Modular FastAPI router inclusion in [`src/api/app.py`](src/api/app.py:25-30)
- **Settings Pattern**: Environment variable configuration with validation

**Implementation Strategy:**
- Follow existing router pattern for new API endpoints
- Maintain optional import pattern for new dependencies
- Use centralized settings management for audio processing configuration

## New Implementation Requirements

### Audio Processing Services (librosa Integration)
**Files to Create:**
- [`src/services/audio_analysis.py`](src/services/audio_analysis.py) - librosa-based silence detection and audio processing
- [`src/services/transcript_processor.py`](src/services/transcript_processor.py) - Filler word detection and removal
- [`src/services/video_processor.py`](src/services/video_processor.py) - Video segment extraction and processing

**Implementation Details:**
- Use librosa for RMS energy analysis (silence detection >1.5s)
- Implement audio smoothing algorithms for filler word removal
- Create configurable thresholds for silence detection
- Maintain audio quality >25dB SNR after processing

### Database Schema Design
**Files to Create:**
- [`src/models/transcript.py`](src/models/transcript.py) - SQLAlchemy models for transcript storage
- [`migrations/versions/001_create_transcripts.py`](migrations/versions/001_create_transcripts.py) - Database migration scripts

**Schema Requirements:**
- JSONB columns for word-level timestamps and metadata
- Speaker diarization data storage with confidence scores
- Indexes on video_id, timestamps, and speaker labels
- Support for transcript editing and versioning

### API Endpoints Development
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

## Architectural Patterns to Follow

### Service Layer Pattern
**Implementation:**
- Separate business logic from API controllers
- Create dedicated service classes for each domain (audio, transcript, video)
- Implement proper error handling and logging in service layer
- Use dependency injection for service management

### Repository Pattern
**Implementation:**
- Abstract database operations behind repository interfaces
- Create repository classes for transcript, speaker, and audio data
- Implement proper transaction management and connection handling
- Use SQLAlchemy ORM with proper session management

### Background Job Pattern
**Implementation:**
- Use background processing for long-running transcription jobs
- Implement job queuing with Redis (from PRD 01)
- Create job status tracking and progress monitoring
- Handle job failures and retry logic

### Error Handling Pattern
**Implementation:**
- Consistent error response format across all endpoints
- Proper HTTP status codes for different error types
- Detailed error logging with correlation IDs
- Graceful degradation for external service failures

## Integration Points

### Existing Code Enhancement
1. **Enhance Assembly.ai Client** ([`src/api_clients/assemblyai_client.py`](src/api_clients/assemblyai_client.py:1))
   - Add word-level timestamp configuration
   - Implement speaker diarization options
   - Add comprehensive error handling

2. **Extend Webhook Handler** ([`src/webhooks/assemblyai_webhook.py`](src/webhooks/assemblyai_webhook.py:1))
   - Add proper payload validation
   - Implement signature verification
   - Create status update processing

3. **Update Configuration** ([`src/config/settings.py`](src/config/settings.py:1))
   - Add audio processing settings
   - Configure librosa and FFmpeg parameters
   - Add performance tuning options

4. **Extend Main App** ([`src/api/app.py`](src/api/app.py:1))
   - Include new API routers
   - Add middleware for rate limiting
   - Implement proper error handling

### New Service Integration
1. **Audio Analysis Service**
   - librosa integration for silence detection
   - Audio quality validation and processing
   - Filler word detection and removal

2. **Transcript Processing Service**
   - Text-to-timestamp mapping algorithms
   - Speaker diarization data processing
   - Transcript editing and versioning

3. **Video Processing Service**
   - FFmpeg integration for video extraction
   - Segment extraction with quality preservation
   - Format conversion and optimization

## Performance Considerations

### Assembly.ai Integration
- Implement job queuing for rate limit management (60 req/min)
- Add caching for transcription results using Redis
- Use background processing for long audio files
- Implement proper timeout and retry logic

### Audio Processing
- Use streaming audio processing for large files
- Implement efficient silence detection algorithms
- Add memory management for audio buffers
- Create configurable processing thresholds

### Database Operations
- Optimize JSONB queries for transcript retrieval
- Implement proper indexing for timestamp-based searches
- Use connection pooling for concurrent operations
- Add database query optimization for large transcripts

## Security Considerations

### API Security
- Implement proper authentication for all endpoints
- Add input validation and sanitization
- Use rate limiting to prevent abuse
- Implement proper CORS configuration

### Data Privacy
- Secure storage of transcript data
- Implement PII redaction options
- Add user consent management
- Follow data protection regulations

## Testing Strategy

### Unit Testing
- Test all service layer components
- Mock external API dependencies
- Test database operations with test database
- Achieve >90% code coverage

### Integration Testing
- End-to-end workflow testing
- API endpoint integration tests
- Database migration testing
- External service integration testing

### Performance Testing
- Load testing for transcription endpoints
- Performance benchmarking for audio processing
- Database query performance testing
- Memory usage monitoring and optimization

## Deployment Considerations

### Environment Configuration
- Support for multiple deployment environments
- Environment-specific configuration management
- Proper secret management for API keys
- Container-friendly configuration approach

### Monitoring and Logging
- Implement comprehensive logging for all services
- Add metrics collection for performance monitoring
- Create health check endpoints for all services
- Implement proper error tracking and alerting

## Dependencies and Version Requirements

### Python Packages
- `assemblyai` (v0.20.0+) - Enhanced with word-level timestamps
- `librosa` (v0.10.0+) - Audio analysis and silence detection
- `soundfile` (v0.12.0+) - Audio file I/O support
- `sqlalchemy` (v2.0+) - Database ORM with JSONB support
- `alembic` (v1.12+) - Database migration management
- `ffmpeg-python` (v0.2.0+) - Video processing capabilities

### Infrastructure Requirements
- PostgreSQL with JSONB column support (v15.0+)
- Redis for caching and job queuing (v7.2+)
- FFmpeg for audio/video processing
- Sufficient storage for audio files and transcripts

### External Services
- Assembly.ai API with transcription quota
- Webhook endpoint for transcription callbacks
- Monitoring and logging services
- Backup and disaster recovery systems