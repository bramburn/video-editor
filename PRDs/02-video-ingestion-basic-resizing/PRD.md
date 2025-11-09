# PRD 02: Video Ingestion & Basic Resizing

## 1. Title & Overview

**Project:** AI Video Repurposing Platform - Video Ingestion & Basic Resizing
**Summary:** This sprint implements the core video processing pipeline, including video upload service, async job queue management, metadata extraction, and multi-platform resizing engine with smart center-crop functionality.
**Dependencies:** PRD 01: Environment & API Setup must be completed.

## 2. Goals & Success Metrics

**Business Objectives:**
- Enable users to upload long-form videos (up to 2GB) in multiple formats
- Provide platform-optimized resizing for TikTok, Reels, and Shorts
- Establish efficient async processing pipeline for handling multiple concurrent jobs
- Implement intelligent cropping with face detection for optimal framing

**Developer & System Success Metrics:**
- Video upload success rate >95% for files under 2GB
- Resize processing time <90s total for all 3 platform formats
- Face detection success rate >80% for talking-head content
- Preview generation time <30s for watermarked 720p output
- Job queue processes 100+ concurrent jobs without performance degradation

## 3. User Personas

**David (Backend Developer):** Responsible for implementing video processing pipeline and ensuring efficient handling of large video files.

**Maria (Video Producer):** Creates long-form content and needs reliable upload process with clear feedback on processing status.

**Alex (Content Creator):** Wants to quickly convert existing videos to platform-specific formats without manual editing.

## 4. Requirements Breakdown

| Phase | Sprint | User Story | Acceptance Criteria | Duration |
|---------|---------|-------------|-------------------|----------|
| **Phase 1: Foundation** | **Sprint 2: Video Upload Service** | As Maria, I want to upload videos up to 2GB in MP4/MOV/AVI formats so that I can process my long-form content. | 1. File upload endpoint accepts multipart/form-data<br>2. File validation checks size, format, and integrity<br>3. Progress tracking shows upload percentage<br>4. Error handling provides clear feedback for failed uploads<br>5. Storage system organizes files by user and date | **2 Weeks** |
| | | As David, I want to implement async job queue (Celery + Redis) so that video processing doesn't block user experience. | 1. Celery workers process jobs in background<br>2. Redis stores job queue and status updates<br>3. Job status can be queried via API endpoint<br>4. Failed jobs are retried with exponential backoff<br>5. Worker scaling handles 100+ concurrent jobs | |
| | | As David, I want to extract video metadata (duration, resolution, FPS) so that I can display accurate information to users. | 1. FFmpeg or MoviePy extracts technical metadata<br>2. Database stores metadata with video file reference<br>3. API returns metadata in standardized format<br>4. Processing time <5s for 30-min video<br>5. All metadata fields are validated before storage | |
| | | As Alex, I want multi-platform resizing engine so that I can create content for TikTok, Reels, and Shorts. | 1. TikTok: 1080x1920 (9:16) output<br>2. Reels: 1080x1920 (9:16, max 90s)<br>3. Shorts: 1080x1920 (9:16, max 60s)<br>4. Batch processing resizes all formats in single job<br>5. Output maintains original quality settings | |
| | | As Maria, I want smart center-crop with face detection so that my talking-head videos are properly framed. | 1. OpenCV Haar cascade detects faces in video frames<br>2. Center-crop algorithm prioritizes face positioning<br>3. Fallback to standard center-crop when no faces detected<br>4. Processing time <10s for 5-min video<br>5. 80% success rate for talking-head content | |
| | | As Alex, I want preview generation with watermarks so that I can review content before final processing. | 1. 720p preview maintains aspect ratio<br>2. Subtle watermark doesn't obscure important content<br>3. Preview generation time <30s<br>4. Multiple preview options (start/mid/end points)<br>5. Preview can be downloaded or shared | |

## 5. Timeline & Sprints

**Total Estimated Time:** 2 Weeks
**Sprint 2:** Video Ingestion & Basic Resizing (2 Weeks)

## 6. Risks & Assumptions

**Assumptions:**
- Users have reliable internet connection for uploading large video files
- FFmpeg is properly installed and configured on all processing servers
- OpenCV Haar cascade models are sufficient for face detection
- Storage system can handle expected volume of video uploads

**Risks:**
- Large video uploads may timeout or fail due to network issues
  - **Mitigation:** Implement resumable uploads and progress tracking
- Face detection may not work well for all video types (lighting, angles)
  - **Mitigation:** Provide fallback to standard center-crop and manual override options
- Processing queue may become overwhelmed with high concurrent load
  - **Mitigation:** Implement worker auto-scaling and job prioritization
- Storage costs may increase significantly with large video files
  - **Mitigation:** Implement file cleanup policies and compression options

## 7. Success Metrics

- Video upload success rate >95% for files under 2GB
- Resize processing time <90s total for all 3 platform formats
- Face detection success rate >80% for talking-head content
- Preview generation time <30s for watermarked 720p output
- Job queue processes 100+ concurrent jobs without performance degradation
- PSNR >35dB compared to manual FFmpeg resize operations
- Storage efficiency: <10% overhead over original file sizes

## 8. Dependencies & Technical Requirements

**Previous PRDs:**
- PRD 01: Environment & API Setup (required for all API integrations)

**Python Libraries:**

***Core Video Processing***
- **MoviePy**: Video editing, composition, and effects (inherited from PRD 01)
- **FFmpeg-Python**: Video encoding, format conversion, and metadata extraction (inherited from PRD 01)
- **OpenCV**: Face detection, image processing, and computer vision
- **opencv-contrib-python**: Extended OpenCV modules for advanced computer vision
- **imageio**: Image and video I/O with format support
- **imageio-ffmpeg**: FFmpeg plugin for imageio
- **numpy**: Numerical computing for video processing arrays

***Job Queue & Processing***
- **Celery**: Distributed task queue for async video processing
- **Redis**: Message broker and result caching for Celery workers (inherited from PRD 01)
- **aioredis**: Async Redis client for real-time progress tracking

***File Handling & Upload***
- **Pillow**: Image processing for thumbnails and previews
- **python-multipart**: Handling large file uploads efficiently
- **python-magic**: File type detection using magic bytes
- **aiofiles**: Async file operations for large uploads

***Real-time Communication***
- **websockets**: WebSocket support for real-time upload progress
- **fastapi**: Web framework for API endpoints (inherited from PRD 01)

***Quality Validation & Metrics***
- **scikit-image**: Image quality metrics (SSIM, PSNR calculations)
- **scipy**: Scientific computing for quality validation

***Database & Storage***
- **asyncpg**: Async PostgreSQL driver (inherited from PRD 01)
- **psycopg2-binary**: PostgreSQL adapter (inherited from PRD 01)
- **boto3**: AWS SDK for S3 storage integration
- **botocore**: Low-level AWS interface

***Monitoring & Logging***
- **prometheus-client**: Metrics collection (inherited from PRD 01)
- **structlog**: Structured logging (inherited from PRD 01)
- **pydantic-settings**: Enhanced settings management (inherited from PRD 01)

**Storage & Infrastructure:**
- File storage system (S3 or local filesystem)
- PostgreSQL for metadata and job tracking
- Redis for job queue management
- CDN for preview and final video delivery

**Video Processing:**
- Support for MP4, MOV, AVI input formats
- Output formats: H.264, AAC audio
- Resolution handling up to 4K input
- Aspect ratio preservation and intelligent cropping

## Integration Points

This PRD enables subsequent functionality:
- PRD 03: Transcript-Driven Scene Detection (requires video metadata)
- PRD 04: Audio-Based Highlight Detection (requires processed video)
- PRD 09: Animated Caption System (requires resized video)
- PRD 10: B-Roll Compositing (requires base video processing)