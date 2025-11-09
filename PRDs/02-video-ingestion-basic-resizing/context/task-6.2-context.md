# Context for Task 6.2: Implement Video Resizing Core

- **Status**: To Do
- **Source PRD**: PRDs/02-video-ingestion-basic-resizing/
- **Target Files**:
    - `src/services/video_resizing.py`
    - `src/models/platform_specs.py`
    - `src/utils/video_processor.py`
    - `src/core/config.py`
- **Generated**: 2025-11-08
- **Last Updated**: 2025-11-08

---

## 1. Current Code Analysis (Internal)

*Findings from video processing research and platform specifications analysis.*

### Existing Codebase Structure
From project architecture, this integrates with:
- **Services Layer**: Video processing business logic
- **Models Layer**: Platform specifications and video processing models
- **Utils Layer**: Video processing utilities
- **Configuration**: Platform-specific settings

**Current Architecture Pattern**: Service-based architecture with platform-specific processing
**Existing Dependencies**: MoviePy, FFmpeg (from Task 4.1), Async patterns
**File Organization**: Modular services with platform configuration

### Platform Requirements Analysis
From research findings, the target platforms have specific requirements:

**TikTok**:
- Dimensions: 1080x1920 pixels (9:16 aspect ratio)
- Minimum: 720x1280 pixels
- Duration: Up to 60 seconds
- Format: MP4 preferred

**Instagram Reels**:
- Dimensions: 1080x1920 pixels (9:16 aspect ratio)
- Duration: Up to 90 seconds
- Format: MP4 preferred

**YouTube Shorts**:
- Dimensions: 1080x1920 pixels (9:16 aspect ratio)
- Multiple resolutions supported (480p to 2160p)
- Duration: Maximum 60 seconds
- Format: MP4 preferred

---

## 2. External Best Practices (GitHub/Web Research)

### MoviePy Video Resizing Patterns

**Source**: "MoviePy Python Library" (ModuleDebug, 2025)
**Authority**: Technical documentation with production considerations

```python
import moviepy.editor as mp
from typing import Tuple, Optional
import logging

class VideoResizer:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # Target dimensions for vertical platforms
        self.target_dimensions = {
            'tiktok': (1080, 1920),
            'instagram': (1080, 1920),
            'youtube_shorts': (1080, 1920)
        }

    def resize_video(self, input_path: str, output_path: str,
                    target_size: Tuple[int, int],
                    platform: str) -> bool:
        """
        Resize video to target dimensions while maintaining aspect ratio

        Args:
            input_path: Path to input video
            output_path: Path for output video
            target_size: (width, height) target dimensions
            platform: Target platform for optimization

        Returns:
            bool: Success status
        """
        try:
            # Load video clip
            clip = mp.VideoFileClip(input_path)

            # Calculate aspect ratio preservation
            original_width, original_height = clip.size
            target_width, target_height = target_size

            # Calculate scaling to fit target dimensions
            scale_width = target_width / original_width
            scale_height = target_height / original_height
            scale = max(scale_width, scale_height)  # Use larger scale to fill

            # Resize video
            resized_clip = clip.resize(scale)

            # Crop to exact dimensions (centered)
            resized_clip = resized_clip.crop(
                width=target_width,
                height=target_height,
                x_center=resized_clip.w/2,
                y_center=resized_clip.h/2
            )

            # Apply platform-specific optimizations
            if platform in self.target_dimensions:
                resized_clip = self._apply_platform_optimizations(resized_clip, platform)

            # Write output with optimal settings
            resized_clip.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                fps=self._get_optimal_fps(clip.fps, platform),
                bitrate=self._get_optimal_bitrate(platform),
                preset='medium',  # Balance between speed and quality
                threads=4  # Use multiple threads for faster processing
            )

            # Clean up
            clip.close()
            resized_clip.close()

            self.logger.info(f"Successfully resized video for {platform}: {output_path}")
            return True

        except Exception as e:
            self.logger.error(f"Error resizing video: {str(e)}")
            if 'clip' in locals():
                clip.close()
            if 'resized_clip' in locals():
                resized_clip.close()
            return False

    def _apply_platform_optimizations(self, clip: mp.VideoClip, platform: str) -> mp.VideoClip:
        """Apply platform-specific optimizations"""
        if platform == 'tiktok':
            # TikTok prefers higher frame rates
            if clip.fps < 30:
                clip = clip.set_fps(30)
        elif platform == 'instagram':
            # Instagram has specific bitrate requirements
            pass  # Handled in write_videofile
        elif platform == 'youtube_shorts':
            # YouTube supports various qualities
            pass

        return clip

    def _get_optimal_fps(self, original_fps: float, platform: str) -> int:
        """Get optimal FPS for platform"""
        platform_fps_requirements = {
            'tiktok': max(30, int(original_fps)),
            'instagram': max(24, int(original_fps)),
            'youtube_shorts': max(24, int(original_fps))
        }
        return platform_fps_requirements.get(platform, 30)

    def _get_optimal_bitrate(self, platform: str) -> str:
        """Get optimal bitrate for platform"""
        bitrates = {
            'tiktok': '4000k',      # Higher quality for TikTok
            'instagram': '3500k',   # Standard for Instagram
            'youtube_shorts': '3000k'  # Balanced for YouTube
        }
        return bitrates.get(platform, '3000k')
```

**Key Takeaways**:
- Always preserve aspect ratio to avoid distortion
- Use center cropping for consistent framing
- Apply platform-specific optimizations (FPS, bitrate)
- Clean up video clips to prevent memory leaks
- Use multi-threading for faster processing

### Advanced Video Processing with FFmpeg

**Source**: "FFmpeg Python Example: A Guide to Using FFmpeg with Python" (Medium, 2024)
**Authority**: Production-focused FFmpeg integration guide

```python
import ffmpeg
from typing import Tuple, Dict, Any
import subprocess

class FFmpegVideoResizer:
    def __init__(self):
        self.platform_configs = {
            'tiktok': {
                'width': 1080,
                'height': 1920,
                'max_bitrate': '4000k',
                'min_bitrate': '2000k',
                'maxrate': '4200k',
                'bufsize': '6000k'
            },
            'instagram': {
                'width': 1080,
                'height': 1920,
                'max_bitrate': '3500k',
                'min_bitrate': '1500k',
                'maxrate': '3780k',
                'bufsize': '5400k'
            },
            'youtube_shorts': {
                'width': 1080,
                'height': 1920,
                'max_bitrate': '3000k',
                'min_bitrate': '1000k',
                'maxrate': '3300k',
                'bufsize': '4500k'
            }
        }

    async def resize_video_with_ffmpeg(self, input_path: str, output_path: str,
                                     platform: str) -> Dict[str, Any]:
        """
        Resize video using FFmpeg with platform-specific optimizations

        Returns processing statistics
        """
        config = self.platform_configs[platform]

        try:
            # Build FFmpeg command
            input_stream = ffmpeg.input(input_path)

            # Video processing pipeline
            processed = (
                input_stream
                .video
                .filter('scale',
                       w=config['width'],
                       h=config['height'],
                       force_original_aspect_ratio='decrease',
                       flags='lanczos')  # High-quality scaling
                .filter('pad',
                       w=config['width'],
                       h=config['height'],
                       x='(ow-iw)/2',
                       y='(oh-ih)/2',
                       color='black')  # Black bars for aspect ratio
                .filter('fps', fps=30)  # Standardize to 30 FPS
            )

            # Audio processing (preserve original audio)
            audio = input_stream.audio.filter('aformat', sample_rates=44100)

            # Output configuration
            output = ffmpeg.output(
                processed,
                audio,
                output_path,
                vcodec='libx264',
                acodec='aac',
                preset='medium',
                crf=23,  # Quality factor (lower = better quality)
                maxrate=config['maxrate'],
                minrate=config['min_bitrate'],
                bufsize=config['bufsize'],
                movflags='faststart',  # Optimize for streaming
                pix_fmt='yuv420p',  # Ensure compatibility
                threads=4
            )

            # Run command
            cmd = ffmpeg.compile(output)
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            if process.returncode != 0:
                raise VideoProcessingError(f"FFmpeg failed: {stderr.decode()}")

            # Get file size for statistics
            file_size = os.path.getsize(output_path)

            return {
                'success': True,
                'output_size': file_size,
                'platform': platform,
                'resolution': f"{config['width']}x{config['height']}"
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'platform': platform
            }

    def get_video_info_for_resizing(self, input_path: str) -> Dict[str, Any]:
        """Get video information needed for resizing decisions"""
        probe = ffmpeg.probe(input_path)

        video_stream = next(
            (stream for stream in probe['streams'] if stream['codec_type'] == 'video'),
            None
        )

        if not video_stream:
            raise ValueError("No video stream found")

        return {
            'width': int(video_stream.get('width', 0)),
            'height': int(video_stream.get('height', 0)),
            'duration': float(probe['format'].get('duration', 0)),
            'fps': self._parse_fps(video_stream.get('r_frame_rate', '0/1')),
            'aspect_ratio': self._calculate_aspect_ratio(
                int(video_stream.get('width', 0)),
                int(video_stream.get('height', 0))
            )
        }
```

**Key Takeaways**:
- Use FFmpeg for better performance and quality control
- Apply platform-specific bitrate optimization
- Use high-quality scaling algorithms (lanczos)
- Handle aspect ratio preservation with padding
- Optimize for streaming with `faststart` flag
- Use CRF (Constant Rate Factor) for quality control

### Production Video Processing Patterns

**Source**: "Automatic Video Editing using Python" (Towards Data Science, 2024)
**Authority**: Data science publication with practical implementations

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

class ProductionVideoProcessor:
    def __init__(self, max_concurrent_jobs: int = 2):
        self.executor = ThreadPoolExecutor(max_workers=max_concurrent_jobs)
        self.processing_queue = asyncio.Queue()
        self.active_jobs = {}

    async def process_multiple_platforms(self, input_path: str,
                                        output_dir: str,
                                        platforms: list) -> Dict[str, Any]:
        """
        Process video for multiple platforms concurrently

        Returns processing results for all platforms
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Create tasks for each platform
        tasks = []
        for platform in platforms:
            output_path = output_dir / f"{platform}_{Path(input_path).stem}.mp4"
            task = self._process_single_platform(input_path, str(output_path), platform)
            tasks.append(task)

        # Run all platform processing concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Compile results
        processed_results = {}
        for i, platform in enumerate(platforms):
            if isinstance(results[i], Exception):
                processed_results[platform] = {
                    'success': False,
                    'error': str(results[i])
                }
            else:
                processed_results[platform] = results[i]

        return processed_results

    async def _process_single_platform(self, input_path: str,
                                     output_path: str,
                                     platform: str) -> Dict[str, Any]:
        """Process video for a single platform"""
        loop = asyncio.get_event_loop()

        try:
            # Run CPU-intensive FFmpeg operations in thread pool
            result = await loop.run_in_executor(
                self.executor,
                self._sync_resize_video,
                input_path,
                output_path,
                platform
            )
            return result

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'platform': platform
            }

    def _sync_resize_video(self, input_path: str, output_path: str,
                         platform: str) -> Dict[str, Any]:
        """Synchronous video processing for thread pool execution"""
        # Implementation using MoviePy or FFmpeg
        # Similar to previous examples but synchronous
        pass

    async def get_processing_estimate(self, input_path: str) -> Dict[str, Any]:
        """Get processing time estimate based on video properties"""
        video_info = await self._get_video_info(input_path)

        # Rough estimates (will vary based on hardware)
        processing_factor = 0.1  # 10% of video duration
        estimated_time = video_info['duration'] * processing_factor

        return {
            'video_duration': video_info['duration'],
            'estimated_processing_time': estimated_time,
            'resolution': f"{video_info['width']}x{video_info['height']}",
            'fps': video_info['fps']
        }
```

**Key Takeaways**:
- Process multiple platforms concurrently for efficiency
- Use thread pools for CPU-intensive operations
- Provide processing time estimates for user feedback
- Handle errors gracefully without failing entire batch
- Monitor resource usage to prevent system overload

---

## 3. Internal Knowledge Base (Memory)

### Cached Knowledge
No existing video resizing knowledge found in the project memory.

### Related Memories
- Project uses CPU-only processing architecture
- Multi-platform support is a key requirement
- Async/await patterns required throughout
- Quality optimization is critical for user satisfaction

---

## 4. Suggested Implementation Plan

### Prerequisites

1. [ ] Verify FFmpeg and MoviePy are available (from Task 4.1)
2. [ ] Create platform specification models
3. [ ] Set up video processing workspace with sufficient storage
4. [ ] Configure logging for processing operations

### Implementation Steps

1. [ ] **Create Platform Specifications**
   - File: `backend/models/platform_specs.py`
   - Define TikTok, Instagram, YouTube Shorts specifications
   - Include dimensions, bitrates, format requirements

2. [ ] **Create Video Resizing Service**
   - File: `backend/services/video_resizing.py`
   - Implement both MoviePy and FFmpeg approaches
   - Include platform-specific optimizations

3. [ ] **Create Video Processor Utility**
   - File: `backend/utils/video_processor.py`
   - Implement core resizing algorithms
   - Include aspect ratio preservation logic

4. [ ] **Add Concurrent Processing**
   - Implement multi-platform concurrent processing
   - Use thread pools for CPU operations
   - Add progress tracking

5. [ ] **Quality Optimization**
   - Implement quality metrics calculation
   - Add platform-specific quality settings
   - Include bitrate optimization

6. [ **Add Error Handling and Validation**
   - Handle corrupted input files
   - Validate output quality
   - Implement retry logic for failed processing

### Validation Steps

1. [ ] Test with various input resolutions and aspect ratios
2. [ ] Validate output dimensions match platform requirements
3. [ ] Test concurrent processing of multiple platforms
4. [ ] Verify video quality meets platform standards
5. [ ] Test with different video formats and codecs

---

## 5. Dependencies

### Task Dependencies
- [ ] **Task 4.1**: FFmpeg Integration (provides video processing foundation)
- [ ] **Task 6.1**: Research Platform Specifications (provides detailed requirements)

### File Dependencies
- [ ] **Models** `backend/models/platform_specs.py`: Platform specification definitions
- [ ] **Config** `backend/core/config.py`: Processing settings and paths
- [ ] **Services** `backend/services/video_metadata.py`: Video information extraction

### External Dependencies
- [ ] **FFmpeg**: Required for high-quality video processing
- [ ] **Package** `moviepy`: For Python video processing interface
- [ ] **Hardware**: Sufficient CPU power for real-time processing

---

## 6. Notes and Warnings

### Important Considerations
- Video resizing is CPU-intensive; plan processing queues for production
- Different platforms have different quality requirements and limitations
- Always preserve aspect ratio to avoid video distortion
- Monitor system resources during processing to prevent overload
- Implement progress reporting for user feedback

### Potential Issues
- **Issue**: Processing time too long for user expectations
  - **Mitigation**: Use optimized FFmpeg settings, implement progress feedback
- **Issue**: Output quality doesn't meet platform standards
  - **Mitigation**: Implement quality validation, platform-specific optimization
- **Issue**: Memory usage with large video files
  - **Mitigation**: Use streaming processing, implement resource limits
- **Issue**: Concurrent processing resource exhaustion
  - **Mitigation**: Limit concurrent jobs, monitor system resources

### Performance Considerations
- FFmpeg generally provides better performance than MoviePy
- Use multi-threading when available (FFmpeg threads parameter)
- Consider hardware acceleration if available (GPU processing)
- Implement caching for repeated processing of same files
- Monitor and optimize processing bottlenecks

### Platform-Specific Considerations
- **TikTok**: Prioritizes high frame rates and quality
- **Instagram**: Has strict file size and bitrate limitations
- **YouTube Shorts**: More flexible but requires streaming optimization
- All platforms prefer MP4 format with H.264 video codec

---

**Context Generated By**: Manual research using web sources
**Research Sources**: ModuleDebug, Medium articles, Towards Data Science
**Review Status**: Pending Review
**Reviewer**: Development Team