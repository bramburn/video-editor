# Video Ingestion & Basic Resizing

## Quick API Links

### Backend API Endpoints
- **Video Upload**: `src/video_upload.py` - Handles multipart file uploads up to 2GB
- **Job Queue**: `src/job_manager.py` - Celery-based async processing
- **Metadata Extractor**: `src/metadata_extractor.py` - FFmpeg-based video analysis
- **Resizing Engine**: `src/video_resizer.py` - Multi-platform format conversion
- **Face Detection**: `src/face_detector.py` - OpenCV Haar cascade processing
- **Preview Generator**: `src/preview_generator.py` - 720p watermarked output

### Configuration Files
- **FFmpeg Configuration**: `ffmpeg_config.json` - Encoding and format settings
- **Queue Configuration**: `celery_config.py` - Worker and Redis settings
- **Storage Settings**: `storage_config.py` - File system and CDN settings

## Status
Draft - Pending Validation

## Overview
This sprint implements the core video processing pipeline, enabling users to upload long-form videos and automatically resize them for TikTok, Reels, and Shorts platforms with intelligent face detection for optimal framing.

## Key Deliverables
- ✅ Video upload service supporting MP4/MOV/AVI up to 2GB
- ✅ Async job queue with Celery + Redis for background processing
- ✅ Video metadata extraction (duration, resolution, FPS)
- ✅ Multi-platform resizing (TikTok: 1080x1920, Reels: 1080x1920, Shorts: 1080x1920)
- ✅ Smart center-crop with OpenCV face detection
- ✅ 720p preview generation with watermarks

## Dependencies
- PRD 01: Environment & API Setup (required for all infrastructure)
- **Video Processing**: FFmpeg, MoviePy, OpenCV, NumPy
- **Job Queue**: Celery, Redis, Aioredis
- **File Handling**: Pillow, python-magic, aiofiles
- **Storage**: Boto3 for AWS S3
- **Quality Validation**: Scikit-image, SciPy

## Next Steps
1. Complete video processing pipeline testing
2. Implement transcription services (PRD 03)
3. Add audio-based highlight detection (PRD 04)