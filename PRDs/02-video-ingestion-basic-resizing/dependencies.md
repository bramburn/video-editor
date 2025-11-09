# Dependencies: Video Ingestion & Basic Resizing

## Previous PRDs
- PRD 01: Environment & API Setup (required for all API integrations and infrastructure)

## Python Libraries

### Core Video Processing
- **MoviePy**: Video editing, composition, and effects (inherited from PRD 01)
- **FFmpeg-Python**: Video encoding, format conversion, and metadata extraction (inherited from PRD 01)
- **OpenCV**: Face detection, image processing, and computer vision
- **opencv-contrib-python**: Extended OpenCV modules for advanced computer vision
- **imageio**: Image and video I/O with format support
- **imageio-ffmpeg**: FFmpeg plugin for imageio
- **numpy**: Numerical computing for video processing arrays

### Job Queue & Processing
- **Celery**: Distributed task queue for async video processing
- **Redis**: Message broker and result caching for Celery workers (inherited from PRD 01)
- **aioredis**: Async Redis client for real-time progress tracking

### File Handling & Upload
- **Pillow**: Image processing for thumbnails and previews
- **python-multipart**: Handling large file uploads efficiently
- **python-magic**: File type detection using magic bytes
- **aiofiles**: Async file operations for large uploads

### Real-time Communication
- **websockets**: WebSocket support for real-time upload progress
- **fastapi**: Web framework for API endpoints (inherited from PRD 01)

### Quality Validation & Metrics
- **scikit-image**: Image quality metrics (SSIM, PSNR calculations)
- **scipy**: Scientific computing for quality validation

### Database & Storage
- **asyncpg**: Async PostgreSQL driver (inherited from PRD 01)
- **psycopg2-binary**: PostgreSQL adapter (inherited from PRD 01)
- **boto3**: AWS SDK for S3 storage integration
- **botocore**: Low-level AWS interface

### Monitoring & Logging
- **prometheus-client**: Metrics collection (inherited from PRD 01)
- **structlog**: Structured logging (inherited from PRD 01)
- **pydantic-settings**: Enhanced settings management (inherited from PRD 01)

## System Requirements

### Development Environment
- Python 3.11+ with MoviePy and OpenCV support
- FFmpeg compiled with required codecs (H.264, AAC)
- Redis server for job queue management
- Sufficient storage for video files and processing cache

### Production Infrastructure
- **Video Storage**: S3 or equivalent object storage
- **Processing Queue**: Redis cluster for high-throughput job processing
- **CDN**: Content delivery network for processed videos and previews
- **Load Balancer**: Distribute processing across multiple workers

## Video Processing Requirements

### Input Formats
- MP4 (H.264/AAC)
- MOV (QuickTime)
- AVI (legacy support)
- Maximum file size: 2GB

### Output Formats
- TikTok: 1080x1920 (9:16), H.264, 6Mbps, AAC 128kbps
- Reels: 1080x1920 (9:16), H.264, 5Mbps, AAC 128kbps, max 90s
- Shorts: 1080x1920 (9:16), H.264, 4Mbps, AAC 128kbps, max 60s

### Processing Features
- Smart center-crop with face detection priority
- Aspect ratio preservation
- Quality optimization (PSNR >35dB)
- Batch processing capabilities
- Progress tracking and resumable uploads

## Integration Points

This PRD enables subsequent functionality:
- PRD 03: Transcript-Driven Scene Detection (requires video metadata and processing)
- PRD 04: Audio-Based Highlight Detection (requires processed video)
- PRD 09: Animated Caption System (requires resized video base)
- PRD 10: B-Roll Compositing (requires base video processing)

## Performance Requirements

### Processing Speed
- Resize 1080p video to 3 formats in <90s total
- Face detection processing <10s for 5-min video
- Preview generation <30s for 720p output
- Job queue processing 100+ concurrent jobs

### Storage Efficiency
- Compressed output <50MB for 60s 1080p clip
- Cache hit rate >80% for repeated processing
- Temporary storage cleanup within 24 hours

## Version Compatibility Matrix

| Component | Minimum Version | Recommended Version | Compatibility Notes |
|-----------|----------------|-------------------|-------------------|
| Python | 3.11.0 | 3.11.9 | Required for async/await and modern syntax (inherited from PRD 01) |
| FastAPI | 0.104.0 | 0.110.0 | Web framework for APIs (inherited from PRD 01) |
| MoviePy | 1.0.3 | 1.0.3 | Video processing (inherited from PRD 01) |
| FFmpeg | 4.4.0 | 6.1.0 | System dependency for video encoding (inherited from PRD 01) |
| PostgreSQL | 13.0 | 15.0 | Database for metadata storage (inherited from PRD 01) |
| Redis | 6.0 | 7.2 | Caching layer (inherited from PRD 01) |
| OpenCV | 4.5.0 | 4.8.0 | Face detection and image processing |
| Celery | 5.2.0 | 5.3.0 | Async job queue processing |
| NumPy | 1.21.0 | 1.24.0 | Numerical computing for video arrays |
| Pillow | 9.0.0 | 10.0.0 | Image processing for thumbnails |
| Scikit-image | 0.19.0 | 0.21.0 | Quality metrics calculations |

## Dependency Conflicts & Resolution

### Known Compatibility Issues
- **OpenCV + MoviePy**: Ensure compatible FFmpeg versions
- **NumPy versions**: All packages must use compatible NumPy versions
- **Async libraries**: All async components must be compatible with Python 3.11+

### Resolution Strategies
1. **Pinned versions**: Use Poetry to pin compatible versions
2. **Virtual environment**: Isolate dependencies from system Python
3. **Testing matrix**: Validate all combinations in CI/CD pipeline

## Security Requirements

### File Validation
- Malware scanning for uploaded videos
- File format verification
- Size limit enforcement
- Metadata sanitization

### Access Control
- User authentication for uploads
- Rate limiting per user
- Audit logging for all operations