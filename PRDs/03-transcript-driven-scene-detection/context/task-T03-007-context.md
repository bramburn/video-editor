# Context for Task T03-007: Implement Transcription Job Submission Endpoint

- **Status**: To Do
- **Source PRD**: PRDs/03-transcript-driven-scene-detection/
- **Target Files**:
    - `src/api/v1/endpoints/transcriptions.py`
    - `src/services/transcription_service.py`
    - `src/models/transcription.py`
    - `src/core/config.py`
- **Generated**: 2025-11-08
- **Last Updated**: 2025-11-08

---

## 1. Current Code Analysis (Internal)

*Findings from Assembly.ai research and API integration patterns.*

### Existing Codebase Structure
From project architecture, this integrates with:
- **API Layer**: FastAPI endpoints for transcription operations
- **Services Layer**: Business logic for Assembly.ai integration
- **Models Layer**: Data models for transcription jobs and results
- **Core Layer**: Configuration and API management

**Current Architecture Pattern**: Service-based architecture with external API integration
**Existing Dependencies**: FastAPI, async patterns, database models from previous sprints
**File Organization**: Modular endpoints with service layer separation

### Integration Requirements
From task analysis, this endpoint needs to:
- Accept video URLs or file uploads for transcription
- Submit jobs to Assembly.ai with appropriate configuration
- Return job IDs for status tracking
- Handle rate limiting and authentication
- Support various transcription features (speaker diarization, sentiment analysis, etc.)

---

## 2. External Best Practices (GitHub/Web Research)

### Assembly.ai Python SDK Integration

**Source**: AssemblyAI Official Python SDK (GitHub, 2024)
**Authority**: Official AssemblyAI SDK documentation

```python
import assemblyai as aai
import asyncio
from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, HttpUrl
import uuid

# Set up AssemblyAI
aai.settings.api_key = "YOUR_ASSEMBLYAI_API_KEY"

class TranscriptionRequest(BaseModel):
    audio_url: Optional[HttpUrl] = None
    language: Optional[str] = None
    speaker_labels: bool = False
    sentiment_analysis: bool = False
    auto_chapters: bool = False
    entity_detection: bool = False
    content_safety: bool = False
    summarization: bool = False
    custom_spelling: Optional[Dict[str, list]] = None

class TranscriptionResponse(BaseModel):
    job_id: str
    status: str
    message: str
    estimated_duration: Optional[int] = None

class TranscriptionService:
    def __init__(self):
        self.transcriber = aai.Transcriber()
        self.active_jobs = {}

    async def submit_transcription_job(
        self,
        audio_url: str,
        config: aai.TranscriptionConfig
    ) -> Dict[str, Any]:
        """Submit transcription job to AssemblyAI"""
        try:
            # Submit the job
            transcript = self.transcriber.transcribe(audio_url, config=config)

            job_data = {
                'job_id': transcript.id,
                'status': transcript.status.value,
                'created_at': transcript.created,
                'config': config
            }

            # Store job info for tracking
            self.active_jobs[transcript.id] = job_data

            return job_data

        except aai.AssemblyAIError as e:
            raise TranscriptionError(f"AssemblyAI API error: {str(e)}")
        except Exception as e:
            raise TranscriptionError(f"Unexpected error: {str(e)}")

    async def submit_file_transcription(
        self,
        file_data: bytes,
        filename: str,
        config: aai.TranscriptionConfig
    ) -> Dict[str, Any]:
        """Submit file for transcription"""
        try:
            # Upload file to AssemblyAI
            upload_url = self.transcriber.upload_file(file_data, filename=filename)

            # Submit transcription job
            return await self.submit_transcription_job(upload_url, config)

        except Exception as e:
            raise TranscriptionError(f"File upload failed: {str(e)}")

# FastAPI endpoint implementation
@app.post("/api/v1/transcriptions", response_model=TranscriptionResponse)
async def submit_transcription(
    request: TranscriptionRequest
):
    """Submit transcription job with audio URL"""
    try:
        # Create transcription config
        config = aai.TranscriptionConfig()

        if request.language:
            config.language_code = request.language

        if request.speaker_labels:
            config.speaker_labels = True

        if request.sentiment_analysis:
            config.sentiment_analysis = True

        if request.auto_chapters:
            config.auto_chapters = True

        if request.entity_detection:
            config.entity_detection = True

        if request.content_safety:
            config.content_safety = True

        if request.summarization:
            config.summarization = True
            config.summary_model = aai.SummarizationModel.informative
            config.summary_type = aai.SummarizationType.bullets

        if request.custom_spelling:
            config.set_custom_spelling(request.custom_spelling)

        # Validate audio URL
        if not request.audio_url:
            raise HTTPException(status_code=400, detail="Audio URL is required")

        # Submit job
        service = TranscriptionService()
        result = await service.submit_transcription_job(
            str(request.audio_url),
            config
        )

        return TranscriptionResponse(
            job_id=result['job_id'],
            status=result['status'],
            message="Transcription job submitted successfully",
            estimated_duration=_estimate_duration(str(request.audio_url))
        )

    except TranscriptionError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/api/v1/transcriptions/upload", response_model=TranscriptionResponse)
async def upload_and_transcribe(
    file: UploadFile = File(...),
    speaker_labels: bool = Form(False),
    sentiment_analysis: bool = Form(False),
    auto_chapters: bool = Form(False),
    language: Optional[str] = Form(None)
):
    """Upload audio file and submit for transcription"""
    try:
        # Validate file
        if not file.content_type or not file.content_type.startswith('audio/'):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only audio files are supported."
            )

        # Read file content
        file_content = await file.read()

        # Create transcription config
        config = aai.TranscriptionConfig()

        if language:
            config.language_code = language
        if speaker_labels:
            config.speaker_labels = True
        if sentiment_analysis:
            config.sentiment_analysis = True
        if auto_chapters:
            config.auto_chapters = True

        # Submit job
        service = TranscriptionService()
        result = await service.submit_file_transcription(
            file_content,
            file.filename,
            config
        )

        return TranscriptionResponse(
            job_id=result['job_id'],
            status=result['status'],
            message="File uploaded and transcription job submitted successfully",
            estimated_duration=_estimate_duration_from_size(len(file_content))
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

def _estimate_duration(audio_url: str) -> int:
    """Estimate transcription duration based on URL (placeholder)"""
    # In production, you might analyze the audio file first
    return 120  # Default 2 minutes

def _estimate_duration_from_size(file_size: int) -> int:
    """Estimate transcription duration based on file size"""
    # Rough estimate: 1MB ≈ 1 minute of audio
    return max(60, file_size // (1024 * 1024))

class TranscriptionError(Exception):
    """Custom exception for transcription errors"""
    pass
```

**Key Takeaways**:
- Use official AssemblyAI Python SDK for easier integration
- Support both URL-based and file-based transcription
- Configure all transcription features through TranscriptionConfig
- Handle errors gracefully with custom exceptions
- Return job IDs for async status tracking
- Validate input files and URLs

### Production-Ready Integration Patterns

**Source**: "Build AI Medical Transcription with Python" (AssemblyAI Blog, 2024)
**Authority**: Production-focused AssemblyAI integration guide

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional
import logging

class ProductionTranscriptionService:
    def __init__(self, max_concurrent_jobs: int = 5):
        self.transcriber = aai.Transcriber()
        self.executor = ThreadPoolExecutor(max_workers=max_concurrent_jobs)
        self.active_jobs = {}
        self.logger = logging.getLogger(__name__)

        # Rate limiting configuration
        self.rate_limiter = RateLimiter(requests_per_minute=60)

    async def submit_batch_transcription(
        self,
        audio_urls: List[str],
        config: aai.TranscriptionConfig,
        priority: str = "normal"  # "high", "normal", "low"
    ) -> List[Dict[str, Any]]:
        """Submit multiple transcription jobs with rate limiting"""

        results = []

        for i, url in enumerate(audio_urls):
            try:
                # Apply rate limiting
                await self.rate_limiter.acquire()

                # Submit job in thread pool to avoid blocking
                future = await asyncio.get_event_loop().run_in_executor(
                    self.executor,
                    self._submit_single_job,
                    url,
                    config,
                    priority
                )

                results.append(future)

            except Exception as e:
                self.logger.error(f"Failed to submit job for {url}: {str(e)}")
                results.append({
                    'url': url,
                    'error': str(e),
                    'status': 'failed'
                })

        return results

    def _submit_single_job(
        self,
        audio_url: str,
        config: aai.TranscriptionConfig,
        priority: str
    ) -> Dict[str, Any]:
        """Submit single transcription job"""
        try:
            # Set speech model based on priority
            if priority == "high":
                config.speech_model = aai.SpeechModel.best
            elif priority == "low":
                config.speech_model = aai.SpeechModel.nano
            else:
                config.speech_model = aai.SpeechModel.base

            # Submit job
            transcript = self.transcriber.transcribe(audio_url, config=config)

            job_data = {
                'job_id': transcript.id,
                'status': transcript.status.value,
                'url': audio_url,
                'priority': priority,
                'submitted_at': asyncio.get_event_loop().time()
            }

            self.active_jobs[transcript.id] = job_data

            return job_data

        except aai.AssemblyAIError as e:
            return {
                'url': audio_url,
                'error': f"AssemblyAI error: {str(e)}",
                'status': 'failed'
            }
        except Exception as e:
            return {
                'url': audio_url,
                'error': f"Unexpected error: {str(e)}",
                'status': 'failed'
            }

class RateLimiter:
    def __init__(self, requests_per_minute: int):
        self.requests_per_minute = requests_per_minute
        self.requests = []

    async def acquire(self):
        """Acquire rate limit slot"""
        now = asyncio.get_event_loop().time()

        # Remove old requests (older than 1 minute)
        self.requests = [req_time for req_time in self.requests
                        if now - req_time < 60]

        # Check if we can make a request
        if len(self.requests) >= self.requests_per_minute:
            # Wait until we can make a request
            sleep_time = 60 - (now - self.requests[0])
            await asyncio.sleep(sleep_time)
            return await self.acquire()

        # Add current request
        self.requests.append(now)

# Enhanced endpoint with validation and error handling
@app.post("/api/v1/transcriptions/advanced")
async def submit_advanced_transcription(
    audio_url: str = Form(...),
    language_code: Optional[str] = Form(None),
    speaker_labels: bool = Form(False),
    sentiment_analysis: bool = Form(False),
    auto_chapters: bool = Form(False),
    entity_detection: bool = Form(False),
    content_safety: bool = Form(False),
    summarization: bool = Form(False),
    priority: str = Form("normal"),
    custom_vocabulary: Optional[str] = Form(None),
    webhook_url: Optional[str] = Form(None)
):
    """Advanced transcription endpoint with all features"""
    try:
        # Validate inputs
        if not audio_url:
            raise HTTPException(status_code=400, detail="Audio URL is required")

        if priority not in ["high", "normal", "low"]:
            raise HTTPException(
                status_code=400,
                detail="Priority must be 'high', 'normal', or 'low'"
            )

        # Create comprehensive config
        config = aai.TranscriptionConfig()

        if language_code:
            config.language_code = language_code

        config.speaker_labels = speaker_labels
        config.sentiment_analysis = sentiment_analysis
        config.auto_chapters = auto_chapters
        config.entity_detection = entity_detection
        config.content_safety = content_safety

        if summarization:
            config.summarization = True
            config.summary_model = aai.SummarizationModel.informative
            config.summary_type = aai.SummarizationType.bullets

        if custom_vocabulary:
            # Parse custom vocabulary (format: "word1:pronunciation1,word2:pronunciation2")
            vocabulary = {}
            for item in custom_vocabulary.split(','):
                if ':' in item:
                    word, pronunciation = item.split(':', 1)
                    vocabulary[word.strip()] = [pronunciation.strip()]

            if vocabulary:
                config.set_custom_spelling(vocabulary)

        # Submit job
        service = ProductionTranscriptionService()
        result = await service.submit_batch_transcription([audio_url], config, priority)

        if result and 'job_id' in result[0]:
            return {
                "job_id": result[0]['job_id'],
                "status": result[0]['status'],
                "priority": priority,
                "message": "Advanced transcription job submitted successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to submit transcription job")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Submission failed: {str(e)}")
```

**Key Takeaways**:
- Implement rate limiting to respect AssemblyAI limits (60 req/min for free accounts)
- Use thread pools for concurrent job submissions
- Support priority-based transcription (different speech models)
- Include comprehensive error handling and validation
- Support advanced features like custom vocabulary and webhooks
- Log all operations for monitoring and debugging

---

## 3. Internal Knowledge Base (Memory)

### Cached Knowledge
No existing AssemblyAI integration knowledge found in the project memory.

### Related Memories
- Project uses FastAPI for API endpoints
- Async/await patterns required throughout
- Database models exist from previous sprints
- Rate limiting is important for external API integrations
- Error handling and validation patterns are established

---

## 4. Suggested Implementation Plan

### Prerequisites

1. [ ] Install AssemblyAI SDK (`pip install assemblyai`)
2. [ ] Set up AssemblyAI API key in environment variables
3. [ ] Create transcription database models
4. [ ] Set up rate limiting infrastructure

### Implementation Steps

1. [ ] **Create Transcription Models**
   - File: `backend/models/transcription.py`
   - Define TranscriptionJob model with status tracking
   - Include configuration and result models

2. [ ] **Create Transcription Service**
   - File: `backend/services/transcription_service.py`
   - Implement AssemblyAI SDK integration
   - Include rate limiting and error handling

3. [ ] **Create API Endpoints**
   - File: `backend/api/v1/endpoints/transcriptions.py`
   - Implement POST /api/v1/transcriptions
   - Include file upload and URL-based options

4. [ ] **Add Rate Limiting**
   - Implement per-user rate limiting
   - Include queue management for high volume
   - Add monitoring for rate limit breaches

5. [ ] **Add Validation and Error Handling**
   - Validate audio URLs and file formats
   - Handle AssemblyAI API errors gracefully
   - Implement retry logic for transient failures

6. [ ] **Add Configuration Management**
   - File: `backend/core/config.py`
   - Include AssemblyAI configuration settings
   - Support multiple model tiers and features

### Validation Steps

1. [ ] Test with valid audio URLs
2. [ ] Test file upload functionality
3. [ ] Validate rate limiting behavior
4. [ ] Test error handling for invalid inputs
5. [ ] Verify job submission and tracking

---

## 5. Dependencies

### Task Dependencies
- [ ] **T03-002**: Assembly.ai SDK installed
- [ ] **T03-003**: API authentication and rate limiting implemented
- [ ] **T03-004**: Database schema designed for transcription storage

### File Dependencies
- [ ] **Models** `backend/models/transcription.py`: Data models for jobs and results
- [ **Config** `backend/core/config.py`: AssemblyAI configuration
- [ **Authentication** `backend/api/deps.py`: User authentication dependencies

### External Dependencies
- [ ] **Package** `assemblyai`: Official AssemblyAI Python SDK
- [ **Package** `fastapi`: Web framework (already installed)
- [ **Package** `pydantic**: Data validation (already installed)
- [ **Service** AssemblyAI API: External transcription service

---

## 6. Notes and Warnings

### Important Considerations
- AssemblyAI API has rate limits (60 requests/minute for free accounts)
- Transcription processing time varies based on audio length and model tier
- Webhook support requires public endpoint for receiving status updates
- File uploads have size limitations and supported formats
- API key must be kept secure and not exposed in client-side code

### Potential Issues
- **Issue**: Rate limit exceeded
  - **Mitigation**: Implement proper rate limiting, queue jobs, use higher tier plans
- **Issue**: Large file upload timeouts
  - **Mitigation**: Implement chunked uploads, increase timeout settings
- **Issue**: Invalid audio formats
  - **Mitigation**: Validate file types, provide format conversion
- **Issue**: AssemblyAI service downtime
  - **Mitigation**: Implement retry logic, status monitoring, fallback options

### Performance Considerations
- Async operations are essential for non-blocking API responses
- Thread pools can improve concurrent job submission performance
- Database indexing critical for job status queries
- Monitor job queue length and processing times
- Consider caching frequently requested transcript data

### Cost Optimization
- Use appropriate speech model tiers (nano/base/best) based on accuracy needs
- Implement job prioritization for efficient resource usage
- Monitor API usage to optimize costs
- Consider batching operations for efficiency
- Implement cleanup policies for old job data

### Security Considerations
- Secure API key storage in environment variables
- Validate user authentication for transcription access
- Implement data retention policies for transcribed content
- Consider encryption for sensitive audio data
- Audit logging for all transcription operations

---

**Context Generated By**: Manual research using AssemblyAI documentation and web sources
**Research Sources**: AssemblyAI official SDK, GitHub documentation, production integration guides
**Review Status**: Pending Review
**Reviewer**: Development Team