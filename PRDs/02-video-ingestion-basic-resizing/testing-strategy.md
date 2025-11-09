# Testing Strategy: Video Ingestion & Basic Resizing

## Test Coverage Areas

### Unit Tests
- **Video Upload Logic**: Test file validation, size limits, and format support
- **Metadata Extraction**: Validate FFmpeg integration and metadata parsing
- **Resizing Algorithms**: Test aspect ratio calculations and format conversions
- **Face Detection**: Test OpenCV Haar cascade accuracy and performance
- **Job Queue**: Test Celery task creation and Redis storage

### Integration Tests
- **End-to-End Upload**: Test complete video upload workflow from client to storage
- **Async Processing**: Verify job queue processes videos correctly
- **Multi-Platform Output**: Test TikTok, Reels, Shorts format generation
- **Preview Generation**: Test watermark application and 720p output

### Performance Tests
- **Large File Processing**: Test upload and processing of 2GB video files
- **Concurrent Jobs**: Test queue performance with 100+ simultaneous jobs
- **Processing Speed**: Measure time to resize 1080p video to all 3 formats
- **Memory Usage**: Monitor memory consumption during video processing
- **Storage I/O**: Test disk performance during video encoding

### Security Tests
- **File Upload Security**: Test malware scanning and validation
- **Format Validation**: Test malicious file detection and prevention
- **Size Limit Enforcement**: Test upload size restrictions and error handling
- **Access Control**: Test user authentication and authorization

## Test Environment Setup

### Mock Services
- **FFmpeg Mock**: Simulate video processing and metadata extraction
- **OpenCV Mock**: Test face detection with sample video frames
- **Celery Mock**: Simulate job queue behavior and worker scaling
- **Redis Mock**: Test job storage and retrieval

### Test Data
- **Valid Video Files**: MP4, MOV, AVI files under 2GB
- **Invalid Formats**: Test rejection of unsupported file types
- **Oversized Files**: Test handling of files >2GB
- **Corrupted Files**: Test error handling for damaged video files

## Automated Testing Pipeline

### Continuous Integration
- **Upload Service Tests**: Automated test of video upload endpoint
- **Processing Queue Tests**: Validate Celery worker functionality
- **Format Conversion Tests**: Test all output format generation
- **Metadata Validation**: Ensure extracted metadata accuracy

### Test Execution Commands
```bash
# Run unit tests
pytest tests/unit/test_video_processing.py

# Run integration tests
pytest tests/integration/test_upload_workflow.py

# Run performance tests
pytest tests/performance/test_resizing_speed.py

# Run security tests
pytest tests/security/test_file_validation.py

# Run full test suite
pytest tests/ --cov=src --cov-report=html
```

## Manual Testing Checklist

### Upload Functionality Validation
- [ ] MP4 files upload successfully and process correctly
- [ ] MOV files are accepted and converted to MP4
- [ ] AVI files are handled with deprecation warning
- [ ] Files >2GB are rejected with clear error message
- [ ] Upload progress is displayed accurately

### Resizing Quality Validation
- [ ] TikTok output: 1080x1920, H.264, 6Mbps
- [ ] Reels output: 1080x1920, H.264, 5Mbps, max 90s
- [ ] Shorts output: 1080x1920, H.264, 4Mbps, max 60s
- [ ] Face detection works for 80% of talking-head videos
- [ ] PSNR >35dB compared to manual FFmpeg operations

### Processing Performance Validation
- [ ] 1080p video resized to 3 formats in <90s total
- [ ] Job queue processes 100+ concurrent jobs
- [ ] Preview generation completes in <30s
- [ ] Memory usage stays within acceptable limits
- [ ] Storage I/O doesn't bottleneck processing

### Error Handling Validation
- [ ] Invalid file formats return appropriate errors
- [ ] Oversized files are rejected gracefully
- [ ] Network failures trigger retry logic
- [ ] Processing errors are logged and reported
- [ ] Queue failures don't crash workers

## Success Criteria

- All unit tests pass with >90% code coverage
- Integration tests validate end-to-end upload and processing workflow
- Performance tests meet processing time requirements
- Security tests confirm no vulnerabilities in file handling
- Manual testing validates all platform-specific output formats
- Face detection accuracy >80% for test video samples
- Job queue handles 100+ concurrent jobs without performance degradation