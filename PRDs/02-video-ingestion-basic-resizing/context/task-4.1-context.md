# Context for Task 4.1: FFmpeg Integration for Metadata

- **Status**: To Do
- **Source PRD**: PRDs/02-video-ingestion-basic-resizing/
- **Target Files**:
    - `src/services/video_metadata.py`
    - `src/models/video.py`
    - `src/core/exceptions.py`
    - `src/utils/ffmpeg_wrapper.py`
- **Generated**: 2025-11-08
- **Last Updated**: 2025-11-08

---

## 1. Current Code Analysis (Internal)

*Findings from codebase exploration and video processing research.*

### Existing Codebase Structure
Based on project architecture, this follows Clean Architecture with:
- **Services Layer**: Business logic and external service integrations
- **Models Layer**: Data models and database schemas
- **Utils Layer**: Utility functions and wrappers
- **Core Layer**: Configuration and exceptions

**Current Architecture Pattern**: Clean Architecture with service layer for external integrations
**Existing Dependencies**: Python 3.8+, FastAPI, Async patterns
**File Organization**: Separated concerns with service classes

### Related Internal Patterns
No existing video processing implementation found. The project is in early development phase.

**Pattern Analysis**:
- Service layer pattern for business logic
- Async/await throughout the application
- Pydantic models for data validation
- Proper error handling with custom exceptions

---

## 2. External Best Practices (GitHub/Web Research)

### MoviePy Integration Patterns

**Source**: "Introduction to MoviePy" (GeeksforGeeks, 2024)
**Authority**: Well-established programming tutorial site

```python
import moviepy.editor as mp
from typing import Dict, Any, Optional
import logging

class VideoMetadataExtractor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    async def extract_metadata(self, video_path: str) -> Dict[str, Any]:
        try:
            # Load video clip
            clip = mp.VideoFileClip(video_path)

            metadata = {
                'duration': clip.duration,
                'fps': clip.fps,
                'size': clip.size,  # (width, height)
                'aspect_ratio': clip.size[0] / clip.size[1],
                'rotation': getattr(clip, 'rotation', 0),
                'has_audio': clip.audio is not None if hasattr(clip, 'audio') else False
            }

            # Add audio metadata if available
            if metadata['has_audio']:
                audio_metadata = {
                    'audio_fps': clip.audio.fps if hasattr(clip.audio, 'fps') else None,
                    'audio_duration': clip.audio.duration if hasattr(clip.audio, 'duration') else None
                }
                metadata.update(audio_metadata)

            # Close clip to free resources
            clip.close()

            return metadata

        except Exception as e:
            self.logger.error(f"Error extracting metadata from {video_path}: {str(e)}")
            raise VideoProcessingError(f"Failed to extract metadata: {str(e)}")
```

**Key Takeaways**:
- Always close clips to free memory resources
- Handle audio metadata separately
- Include comprehensive error handling
- Use async methods for I/O operations
- Log processing errors for debugging

### FFmpeg-Python Wrapper Patterns

**Source**: "How to Use FFmpeg with Python in 2025?" (Gumlet)
**Authority**: Video processing industry resource

```python
import ffmpeg
import subprocess
from typing import Dict, Any
import json

class FFmpegMetadataExtractor:
    def __init__(self):
        self.ffprobe_path = 'ffprobe'  # Assumes ffprobe is in PATH

    async def get_video_info(self, video_path: str) -> Dict[str, Any]:
        try:
            # Use ffprobe to get comprehensive metadata
            probe = ffmpeg.probe(video_path)

            # Extract video stream information
            video_stream = next((stream for stream in probe['streams']
                                if stream['codec_type'] == 'video'), None)

            if not video_stream:
                raise ValueError("No video stream found")

            metadata = {
                'duration': float(probe['format'].get('duration', 0)),
                'size': int(probe['format'].get('size', 0)),
                'bit_rate': int(probe['format'].get('bit_rate', 0)),
                'format_name': probe['format'].get('format_name', ''),

                # Video-specific metadata
                'width': int(video_stream.get('width', 0)),
                'height': int(video_stream.get('height', 0)),
                'fps': self._parse_fps(video_stream.get('r_frame_rate', '0/1')),
                'codec_name': video_stream.get('codec_name', ''),
                'pixel_format': video_stream.get('pix_fmt', ''),
                'aspect_ratio': video_stream.get('display_aspect_ratio', ''),

                # Calculate aspect ratio if not provided
                'calculated_aspect_ratio': self._calculate_aspect_ratio(
                    int(video_stream.get('width', 0)),
                    int(video_stream.get('height', 0))
                )
            }

            # Extract audio metadata if present
            audio_stream = next((stream for stream in probe['streams']
                                if stream['codec_type'] == 'audio'), None)

            if audio_stream:
                metadata.update({
                    'has_audio': True,
                    'audio_codec': audio_stream.get('codec_name', ''),
                    'audio_sample_rate': int(audio_stream.get('sample_rate', 0)),
                    'audio_channels': int(audio_stream.get('channels', 0)),
                    'audio_bit_rate': int(audio_stream.get('bit_rate', 0))
                })
            else:
                metadata['has_audio'] = False

            return metadata

        except ffmpeg.Error as e:
            raise VideoProcessingError(f"FFmpeg error: {e.stderr.decode()}")
        except Exception as e:
            raise VideoProcessingError(f"Metadata extraction failed: {str(e)}")

    def _parse_fps(self, fps_string: str) -> float:
        """Parse FPS from string like '30/1' or '29.97'"""
        if '/' in fps_string:
            num, den = fps_string.split('/')
            return float(num) / float(den) if float(den) != 0 else 0.0
        return float(fps_string)

    def _calculate_aspect_ratio(self, width: int, height: int) -> float:
        """Calculate aspect ratio from width and height"""
        if height == 0:
            return 0.0
        return width / height
```

**Key Takeaways**:
- Use `ffprobe` for comprehensive metadata extraction (more reliable than MoviePy)
- Handle different FPS formats ('30/1' vs '29.97')
- Separate video and audio stream processing
- Include proper error handling for FFmpeg errors
- Calculate derived values like aspect ratio

### Production Best Practices

**Source**: "Multimedia processing with FFMpeg and Python" (EuroPython 2024)
**Authority**: Python conference presentation

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import Optional

class ProductionVideoMetadataExtractor:
    def __init__(self, max_workers: int = 4):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)

    async def extract_metadata_async(self, video_path: str) -> Dict[str, Any]:
        """Run FFmpeg in thread pool to avoid blocking event loop"""
        loop = asyncio.get_event_loop()

        try:
            # Run FFmpeg command in separate thread
            metadata = await loop.run_in_executor(
                self.executor,
                self._extract_metadata_sync,
                video_path
            )
            return metadata
        except Exception as e:
            raise VideoProcessingError(f"Async metadata extraction failed: {str(e)}")

    def _extract_metadata_sync(self, video_path: str) -> Dict[str, Any]:
        """Synchronous FFmpeg execution for thread pool"""
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            video_path
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30  # 30 second timeout
            )

            if result.returncode != 0:
                raise VideoProcessingError(f"FFprobe failed: {result.stderr}")

            probe_data = json.loads(result.stdout)
            return self._parse_probe_data(probe_data)

        except subprocess.TimeoutExpired:
            raise VideoProcessingError("Metadata extraction timed out")
        except json.JSONDecodeError as e:
            raise VideoProcessingError(f"Failed to parse FFprobe output: {str(e)}")

    def _parse_probe_data(self, probe_data: Dict) -> Dict[str, Any]:
        """Parse raw FFprobe data into clean metadata"""
        # Implementation similar to previous example
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self.executor.shutdown(wait=True)
```

**Key Takeaways**:
- Use thread pool executor for CPU-bound FFmpeg operations
- Implement timeouts to prevent hanging
- Handle subprocess errors gracefully
- Use context managers for resource cleanup
- Parse JSON output from FFprobe for structured data

---

## 3. Internal Knowledge Base (Memory)

### Cached Knowledge
No existing FFmpeg integration knowledge found in the project memory.

### Related Memories
- Project uses CPU-only processing architecture
- Async/await patterns required throughout
- Proper error handling with custom exceptions
- Clean Architecture principles must be followed

---

## 4. Suggested Implementation Plan

### Prerequisites

1. [ ] Verify FFmpeg and FFprobe are installed and accessible in PATH
2. [ ] Install required Python packages: `moviepy`, `ffmpeg-python`
3. [ ] Create custom exception classes in `backend/core/exceptions.py`
4. [ ] Set up logging configuration for video processing

### Implementation Steps

1. [ ] **Add Required Dependencies**
   - Add `moviepy` to requirements.txt
   - Add `ffmpeg-python` to requirements.txt
   - Ensure FFmpeg is installed on the system

2. [ ] **Create Video Models**
   - File: `backend/models/video.py`
   - Create Pydantic models for video metadata
   - Include database schema definitions

3. [ ] **Create FFmpeg Wrapper Utility**
   - File: `backend/utils/ffmpeg_wrapper.py`
   - Implement FFmpeg operations with proper error handling
   - Use async patterns with thread pool execution

4. [ ] **Create Metadata Service**
   - File: `backend/services/video_metadata.py`
   - Implement main metadata extraction logic
   - Include both MoviePy and FFmpeg approaches

5. [ ] **Add Custom Exceptions**
   - File: `backend/core/exceptions.py`
   - Create `VideoProcessingError` and related exceptions
   - Include proper error codes and messages

6. [ ] **Add Logging and Monitoring**
   - Log processing times and success rates
   - Add metrics for metadata extraction performance
   - Implement error tracking

### Validation Steps

1. [ ] Test with various video formats (MP4, MOV, AVI)
2. [ ] Test with corrupted files to ensure proper error handling
3. [ ] Verify metadata accuracy against known video files
4. [ ] Test performance with large video files
5. [ ] Ensure async operations don't block the event loop

---

## 5. Dependencies

### Task Dependencies
- [ ] **Task 1.1**: Upload API Endpoint (provides video files to process)
- [ ] **Task 1.3**: Cloud Storage Integration (videos stored in accessible location)

### File Dependencies
- [ ] **Models** `backend/models/video.py`: Must exist for metadata storage
- [ ] **Exceptions** `backend/core/exceptions.py`: Needed for error handling
- [ ] **Configuration** `backend/core/config.py`: May need FFmpeg path settings

### External Dependencies
- [ ] **FFmpeg**: Must be installed on the system (version 4.0+ recommended)
- [ ] **Package** `moviepy`: For Python video processing interface
- [ ] **Package** `ffmpeg-python`: For direct FFmpeg command execution

---

## 6. Notes and Warnings

### Important Considerations
- FFmpeg installation is required and must be accessible in PATH
- Video processing is CPU-intensive; consider processing queues for production
- Always close video clips to prevent memory leaks
- Use timeouts for FFmpeg operations to prevent hanging
- Log processing times for performance monitoring

### Potential Issues
- **Issue**: FFmpeg not installed or not in PATH
  - **Mitigation**: Check for FFmpeg availability during startup, provide clear error messages
- **Issue**: Memory leaks from unclosed video clips
  - **Mitigation**: Use context managers, always close clips in finally blocks
- **Issue**: Corrupted video files causing crashes
  - **Mitigation**: Comprehensive error handling, validation before processing
- **Issue**: Performance bottlenecks with large files
  - **Mitigation**: Use async operations, consider job queues for heavy processing

### Breaking Changes
- Ensure FFmpeg version compatibility across different environments
- Test with various video codecs and container formats
- Consider backwards compatibility for metadata format changes

### Performance Considerations
- MoviePy loads entire video into memory for some operations
- FFmpeg probe operations are generally fast and memory-efficient
- Consider using FFmpeg directly for better performance in production
- Implement caching for frequently accessed metadata

---

**Context Generated By**: Manual research using web sources
**Research Sources**: GeeksforGeeks, Gumlet, EuroPython conference
**Review Status**: Pending Review
**Reviewer**: Development Team