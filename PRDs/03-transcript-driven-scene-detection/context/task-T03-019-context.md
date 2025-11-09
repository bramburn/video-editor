# Context for Task T03-019: Implement RMS Energy Analysis for Silence Detection

- **Status**: To Do
- **Source PRD**: PRDs/03-transcript-driven-scene-detection/
- **Target Files**:
    - `src/services/silence_detector.py`
    - `src/utils/audio_processor.py`
    - `src/models/silence_analysis.py`
    - `src/core/config.py`
- **Generated**: 2025-11-08
- **Last Updated**: 2025-11-08

---

## 1. Current Code Analysis (Internal)

*Findings from librosa research and audio analysis patterns.*

### Existing Codebase Structure
From project architecture, this integrates with:
- **Services Layer**: Audio analysis and silence detection logic
- **Utils Layer**: Audio processing utilities and librosa integration
- **Models Layer**: Silence detection results and audio segment models
- **Core Layer**: Audio processing configuration and parameters

**Current Architecture Pattern**: Signal processing service with audio analysis
**Existing Dependencies**: FFmpeg (from previous sprints), async patterns, video processing
**File Organization**: Modular audio analysis with signal processing utilities

### Silence Detection Requirements
From task analysis, this system needs to:
- Identify pauses >1.5 seconds with configurable thresholds
- Use RMS energy analysis for accurate silence detection
- Support natural pause detection (vs. unwanted silence)
- Achieve 5-10% length reduction through silence trimming
- Maintain audio quality after processing

---

## 2. External Best Practices (GitHub/Web Research)

### Librosa RMS Energy Silence Detection

**Source**: "Comparison of the RMS Energy and the Amplitude Envelope" (Analytics Vidhya, 2024)
**Authority**: Audio signal analysis tutorial with production examples

```python
import librosa
import librosa.display
import numpy as np
import matplotlib.pyplot as plt
from typing import List, Tuple, Dict, Any, Optional
from dataclasses import dataclass
import logging
from pathlib import Path

@dataclass
class SilenceSegment:
    start_time: float  # seconds
    end_time: float    # seconds
    duration: float   # seconds
    rms_energy: float # RMS value
    confidence: float # Confidence that this is silence

@dataclass
class AudioAnalysisResult:
    sample_rate: int
    duration: float
    rms_energy: np.ndarray
    time_frames: np.ndarray
    silence_segments: List[SilenceSegment]
    silence_ratio: float
    avg_rms_energy: float

class RMSSilenceDetector:
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.logger = logging.getLogger(__name__)

        # Default configuration
        self.config = {
            'frame_length': 1024,      # Frame size for RMS calculation
            'hop_length': 512,         # Hop size between frames
            'silence_threshold_db': -40,  # dB threshold for silence
            'min_silence_duration': 1.5, # Minimum silence duration in seconds
            'max_silence_duration': 10.0, # Maximum silence to consider
            'padding': 0.1,            # Padding around silence segments (seconds)
            'merge_gap': 0.5,          # Merge silence segments closer than this
            'smooth_window': 3         # Window size for smoothing RMS
        }

        if config:
            self.config.update(config)

    async def analyze_audio_for_silence(
        self,
        audio_path: str
    ) -> AudioAnalysisResult:
        """Analyze audio file for silence detection"""
        try:
            # Load audio file
            y, sr = librosa.load(audio_path, sr=None)

            self.logger.info(f"Loaded audio: {audio_path}, Sample rate: {sr}, Duration: {len(y)/sr:.2f}s")

            # Calculate RMS energy
            rms_energy = librosa.feature.rms(
                y=y,
                frame_length=self.config['frame_length'],
                hop_length=self.config['hop_length']
            )[0]  # Take first channel for mono

            # Smooth RMS energy
            rms_energy = self._smooth_rms_energy(rms_energy)

            # Convert to dB
            rms_db = librosa.amplitude_to_db(rms_energy, ref=np.max)

            # Create time array
            time_frames = librosa.frames_to_time(
                range(len(rms_db)),
                sr=sr,
                hop_length=self.config['hop_length']
            )

            # Detect silence segments
            silence_segments = await self._detect_silence_segments(
                rms_db, time_frames, sr
            )

            # Calculate statistics
            silence_ratio = sum(seg.duration for seg in silence_segments) / (len(y) / sr)
            avg_rms_energy = np.mean(rms_energy)

            result = AudioAnalysisResult(
                sample_rate=sr,
                duration=len(y) / sr,
                rms_energy=rms_energy,
                time_frames=time_frames,
                silence_segments=silence_segments,
                silence_ratio=silence_ratio,
                avg_rms_energy=avg_rms_energy
            )

            self.logger.info(f"Analysis complete: {len(silence_segments)} silence segments, {silence_ratio:.2%} silence")
            return result

        except Exception as e:
            self.logger.error(f"Error analyzing audio {audio_path}: {str(e)}")
            raise AudioProcessingError(f"Failed to analyze audio: {str(e)}")

    def _smooth_rms_energy(self, rms_energy: np.ndarray) -> np.ndarray:
        """Apply moving average smoothing to RMS energy"""
        window_size = self.config['smooth_window']

        # Pad the array to handle edges
        padded = np.pad(rms_energy, (window_size//2, window_size//2), mode='edge')

        # Apply moving average
        smoothed = np.convolve(padded, np.ones(window_size)/window_size, mode='valid')

        return smoothed

    async def _detect_silence_segments(
        self,
        rms_db: np.ndarray,
        time_frames: np.ndarray,
        sample_rate: int
    ) -> List[SilenceSegment]:
        """Detect silence segments from RMS energy"""
        try:
            threshold_db = self.config['silence_threshold_db']
            min_duration = self.config['min_silence_duration']

            # Find frames below threshold
            silence_mask = rms_db < threshold_db

            # Convert boolean mask to segment indices
            silence_segments = []
            in_silence = False
            start_idx = 0

            for i, is_silent in enumerate(silence_mask):
                if is_silent and not in_silence:
                    # Start of silence segment
                    start_idx = i
                    in_silence = True
                elif not is_silent and in_silence:
                    # End of silence segment
                    end_idx = i
                    duration = time_frames[end_idx] - time_frames[start_idx]

                    if duration >= min_duration:
                        segment = SilenceSegment(
                            start_time=time_frames[start_idx],
                            end_time=time_frames[end_idx],
                            duration=duration,
                            rms_energy=np.mean(rms_db[start_idx:end_idx]),
                            confidence=self._calculate_silence_confidence(
                                rms_db[start_idx:end_idx]
                            )
                        )
                        silence_segments.append(segment)

                    in_silence = False

            # Handle case where audio ends with silence
            if in_silence:
                end_idx = len(rms_db) - 1
                duration = time_frames[end_idx] - time_frames[start_idx]

                if duration >= min_duration:
                    segment = SilenceSegment(
                        start_time=time_frames[start_idx],
                        end_time=time_frames[end_idx],
                        duration=duration,
                        rms_energy=np.mean(rms_db[start_idx:end_idx]),
                        confidence=self._calculate_silence_confidence(
                            rms_db[start_idx:end_idx]
                        )
                    )
                    silence_segments.append(segment)

            # Apply post-processing
            silence_segments = self._merge_nearby_segments(silence_segments)
            silence_segments = self._apply_padding(silence_segments)

            return silence_segments

        except Exception as e:
            self.logger.error(f"Error detecting silence segments: {str(e)}")
            return []

    def _calculate_silence_confidence(
        self,
        rms_segment: np.ndarray
    ) -> float:
        """Calculate confidence score for silence detection"""
        try:
            # Average RMS in dB below threshold
            avg_rms = np.mean(rms_segment)
            threshold = self.config['silence_threshold_db']

            # Higher confidence for deeper silence
            confidence = max(0.0, min(1.0, (threshold - avg_rms) / 20))

            return confidence

        except Exception as e:
            self.logger.error(f"Error calculating silence confidence: {str(e)}")
            return 0.5  # Default confidence

    def _merge_nearby_segments(
        self,
        segments: List[SilenceSegment]
    ) -> List[SilenceSegment]:
        """Merge silence segments that are close together"""
        if not segments:
            return segments

        merged = [segments[0]]
        merge_gap = self.config['merge_gap']

        for current in segments[1:]:
            last = merged[-1]

            # Check if segments are close enough to merge
            if current.start_time - last.end_time <= merge_gap:
                # Merge segments
                merged_segment = SilenceSegment(
                    start_time=last.start_time,
                    end_time=current.end_time,
                    duration=current.end_time - last.start_time,
                    rms_energy=(last.rms_energy + current.rms_energy) / 2,
                    confidence=(last.confidence + current.confidence) / 2
                )
                merged[-1] = merged_segment
            else:
                merged.append(current)

        return merged

    def _apply_padding(
        self,
        segments: List[SilenceSegment]
    ) -> List[SilenceSegment]:
        """Apply padding to silence segments"""
        padding = self.config['padding']

        padded_segments = []
        for segment in segments:
            padded = SilenceSegment(
                start_time=max(0, segment.start_time - padding),
                end_time=segment.end_time + padding,
                duration=segment.duration + (2 * padding),
                rms_energy=segment.rms_energy,
                confidence=segment.confidence
            )
            padded_segments.append(padded)

        return padded_segments

    async def create_silence_trim_plan(
        self,
        analysis_result: AudioAnalysisResult,
        preserve_natural_pauses: bool = True
    ) -> Dict[str, Any]:
        """Create a plan for trimming silence while preserving natural pauses"""
        try:
            trim_segments = []
            preserve_threshold = 0.3  # Preserve pauses with higher confidence

            for segment in analysis_result.silence_segments:
                should_trim = True

                if preserve_natural_pauses:
                    # Don't trim pauses that might be natural (higher confidence)
                    if segment.confidence > preserve_threshold:
                        should_trim = False
                        self.logger.info(f"Preserving natural pause at {segment.start_time:.2f}s")

                if should_trim:
                    trim_segments.append({
                        'start_time': segment.start_time,
                        'end_time': segment.end_time,
                        'duration': segment.duration,
                        'confidence': segment.confidence
                    })

            # Calculate potential reduction
            total_trim_time = sum(seg['duration'] for seg in trim_segments)
            reduction_percentage = (total_trim_time / analysis_result.duration) * 100

            trim_plan = {
                'original_duration': analysis_result.duration,
                'total_silence_time': sum(seg.duration for seg in analysis_result.silence_segments),
                'trim_time': total_trim_time,
                'remaining_duration': analysis_result.duration - total_trim_time,
                'reduction_percentage': reduction_percentage,
                'trim_segments': trim_segments,
                'preserve_natural_pauses': preserve_natural_pauses
            }

            self.logger.info(f"Trim plan: {reduction_percentage:.1f}% reduction ({total_trim_time:.2f}s)")
            return trim_plan

        except Exception as e:
            self.logger.error(f"Error creating trim plan: {str(e)}")
            return {
                'original_duration': analysis_result.duration,
                'total_silence_time': 0,
                'trim_time': 0,
                'remaining_duration': analysis_result.duration,
                'reduction_percentage': 0,
                'trim_segments': [],
                'error': str(e)
            }

class AudioProcessor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    async def trim_audio_segments(
        self,
        input_path: str,
        output_path: str,
        trim_segments: List[Dict[str, float]]
    ) -> bool:
        """Trim silence segments from audio using FFmpeg"""
        try:
            if not trim_segments:
                # No segments to trim, just copy the file
                import shutil
                shutil.copy2(input_path, output_path)
                return True

            # Create FFmpeg filter complex for trimming
            filter_complex = self._build_trim_filter(trim_segments)

            # Build FFmpeg command
            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-filter_complex', filter_complex,
                '-c:a', 'copy',  # Copy audio codec to preserve quality
                '-y',  # Overwrite output file
                output_path
            ]

            # Execute FFmpeg command
            import subprocess
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )

            if result.returncode != 0:
                self.logger.error(f"FFmpeg error: {result.stderr}")
                return False

            self.logger.info(f"Successfully trimmed audio: {output_path}")
            return True

        except subprocess.TimeoutExpired:
            self.logger.error("FFmpeg operation timed out")
            return False
        except Exception as e:
            self.logger.error(f"Error trimming audio: {str(e)}")
            return False

    def _build_trim_filter(self, trim_segments: List[Dict[str, float]]) -> str:
        """Build FFmpeg filter complex for trimming multiple segments"""
        if not trim_segments:
            return ""

        # Sort segments by start time
        trim_segments.sort(key=lambda x: x['start_time'])

        # Build filter graph
        filters = []

        # Create trim filters for each segment to keep
        for i, segment in enumerate(trim_segments):
            start_time = segment['start_time']
            end_time = segment['end_time']
            duration = end_time - start_time

            # Trim segment
            filters.append(f"[0:a]atrim={start_time}:{duration},asetpts=PTS-STARTPTS[a{i}]")

        # Concatenate all kept segments
        if len(trim_segments) > 1:
            inputs = ''.join(f"[a{i}]" for i in range(len(trim_segments)))
            filters.append(f"{inputs}concat=n={len(trim_segments)}:v=0:a=1[out]")
        else:
            filters.append("[a0]copy[out]")

        return ';'.join(filters)

class AudioProcessingError(Exception):
    """Custom exception for audio processing errors"""
    pass
```

**Key Takeaways**:
- RMS energy analysis provides reliable silence detection
- Configurable thresholds for different audio types
- Natural pause preservation improves user experience
- FFmpeg integration for actual audio trimming operations
- Post-processing (merging, padding) improves detection quality

### Production-Ready Silence Detection

**Source**: "Audio Silence Detector and Remover" (GitHub, 2024)
**Authority**: Production audio processing tools and utilities

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any, Optional
import numpy as np
import soundfile as sf
import os

class ProductionSilenceDetector:
    def __init__(self, max_workers: int = 4):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.logger = logging.getLogger(__name__)

    async def process_multiple_files(
        self,
        audio_files: List[str],
        output_dir: str,
        config: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Process multiple audio files concurrently"""
        try:
            # Create output directory
            os.makedirs(output_dir, exist_ok=True)

            # Process files concurrently
            tasks = []
            for audio_file in audio_files:
                output_file = os.path.join(
                    output_dir,
                    f"trimmed_{os.path.basename(audio_file)}"
                )

                task = self._process_single_file(audio_file, output_file, config)
                tasks.append(task)

            # Wait for all tasks to complete
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Process results
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    processed_results.append({
                        'input_file': audio_files[i],
                        'success': False,
                        'error': str(result)
                    })
                else:
                    processed_results.append({
                        'input_file': audio_files[i],
                        'success': True,
                        'output_file': result['output_file'],
                        'original_duration': result['original_duration'],
                        'trimmed_duration': result['trimmed_duration'],
                        'reduction_percentage': result['reduction_percentage'],
                        'silence_segments_found': result['silence_segments_found']
                    })

            return processed_results

        except Exception as e:
            self.logger.error(f"Error processing multiple files: {str(e)}")
            return []

    async def _process_single_file(
        self,
        input_path: str,
        output_path: str,
        config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Process single audio file"""
        loop = asyncio.get_event_loop()

        try:
            # Run CPU-intensive operations in thread pool
            result = await loop.run_in_executor(
                self.executor,
                self._sync_process_file,
                input_path,
                output_path,
                config
            )

            return result

        except Exception as e:
            self.logger.error(f"Error processing {input_path}: {str(e)}")
            raise

    def _sync_process_file(
        self,
        input_path: str,
        output_path: str,
        config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Synchronous file processing for thread pool execution"""
        try:
            # Initialize silence detector
            detector = RMSSilenceDetector(config)

            # Analyze audio for silence
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            analysis_result = loop.run_until_complete(
                detector.analyze_audio_for_silence(input_path)
            )

            # Create trim plan
            trim_plan = loop.run_until_complete(
                detector.create_silence_trim_plan(analysis_result)
            )

            # Apply trimming if there are segments to trim
            if trim_plan['trim_segments']:
                processor = AudioProcessor()
                success = loop.run_until_complete(
                    processor.trim_audio_segments(
                        input_path,
                        output_path,
                        trim_plan['trim_segments']
                    )
                )

                if not success:
                    raise AudioProcessingError("Failed to trim audio file")
            else:
                # No trimming needed, copy original file
                import shutil
                shutil.copy2(input_path, output_path)

            loop.close()

            return {
                'output_file': output_path,
                'original_duration': analysis_result.duration,
                'trimmed_duration': trim_plan['remaining_duration'],
                'reduction_percentage': trim_plan['reduction_percentage'],
                'silence_segments_found': len(analysis_result.silence_segments),
                'trim_segments_applied': len(trim_plan['trim_segments'])
            }

        except Exception as e:
            raise AudioProcessingError(f"File processing failed: {str(e)}")

    async def generate_silence_analysis_report(
        self,
        analysis_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate comprehensive analysis report"""
        try:
            if not analysis_results:
                return {
                    'total_files': 0,
                    'total_original_duration': 0,
                    'total_trimmed_duration': 0,
                    'average_reduction': 0,
                    'files_processed': 0
                }

            total_original = sum(r.get('original_duration', 0) for r in analysis_results)
            total_trimmed = sum(r.get('trimmed_duration', 0) for r in analysis_results)
            successful_files = sum(1 for r in analysis_results if r.get('success', False))

            avg_reduction = 0
            if successful_files > 0:
                reductions = [r.get('reduction_percentage', 0) for r in analysis_results if r.get('success', False)]
                avg_reduction = sum(reductions) / len(reductions)

            report = {
                'total_files': len(analysis_results),
                'files_processed': successful_files,
                'total_original_duration': total_original,
                'total_trimmed_duration': total_trimmed,
                'total_time_saved': total_original - total_trimmed,
                'average_reduction_percentage': avg_reduction,
                'total_silence_segments': sum(r.get('silence_segments_found', 0) for r in analysis_results)
            }

            return report

        except Exception as e:
            self.logger.error(f"Error generating analysis report: {str(e)}")
            return {
                'error': str(e),
                'total_files': len(analysis_results)
            }

# Usage example and API integration
@app.post("/api/v1/audio/analyze-silence")
async def analyze_silence_endpoint(
    audio_file: UploadFile = File(...),
    silence_threshold_db: int = -40,
    min_silence_duration: float = 1.5,
    preserve_natural_pauses: bool = True
):
    """API endpoint for silence analysis"""
    try:
        # Save uploaded file temporarily
        temp_path = f"temp_{audio_file.filename}"
        with open(temp_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)

        # Configure silence detector
        config = {
            'silence_threshold_db': silence_threshold_db,
            'min_silence_duration': min_silence_duration
        }

        # Analyze audio
        detector = RMSSilenceDetector(config)
        analysis_result = await detector.analyze_audio_for_silence(temp_path)

        # Create trim plan
        trim_plan = await detector.create_silence_trim_plan(
            analysis_result,
            preserve_natural_pauses
        )

        # Clean up temporary file
        os.remove(temp_path)

        return {
            'success': True,
            'analysis': {
                'duration': analysis_result.duration,
                'silence_segments_found': len(analysis_result.silence_segments),
                'silence_ratio': analysis_result.silence_ratio,
                'average_rms_energy': analysis_result.avg_rms_energy
            },
            'trim_plan': trim_plan
        }

    except Exception as e:
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.remove(temp_path)

        raise HTTPException(status_code=500, detail=f"Silence analysis failed: {str(e)}")
```

**Key Takeaways**:
- Concurrent processing for batch operations
- Thread pool execution for CPU-intensive audio operations
- Comprehensive reporting and statistics
- Robust error handling and cleanup
- API integration with configurable parameters

---

## 3. Internal Knowledge Base (Memory)

### Cached Knowledge
No existing audio processing knowledge found in the project memory.

### Related Memories
- Project uses CPU-only processing architecture
- FFmpeg integration already established from previous sprints
- Async patterns required throughout the application
- Quality validation is important for user satisfaction

---

## 4. Suggested Implementation Plan

### Prerequisites

1. [ ] Install librosa (`pip install librosa`)
2. [ ] Verify FFmpeg installation and accessibility
3. [ ] Set up audio file processing workspace
4. [ ] Configure logging for audio processing operations

### Implementation Steps

1. [ ] **Create Audio Analysis Models**
   - File: `backend/models/silence_analysis.py`
   - Define SilenceSegment, AudioAnalysisResult models
   - Include validation schemas

2. [ ] **Implement RMS Silence Detector**
   - File: `backend/services/silence_detector.py`
   - Implement librosa-based RMS energy analysis
   - Include configurable thresholds and parameters

3. [ ] **Create Audio Processing Utility**
   - File: `backend/utils/audio_processor.py`
   - Implement FFmpeg-based audio trimming
   - Include batch processing capabilities

4. [ ] **Add Natural Pause Preservation**
   - Implement confidence-based silence filtering
   - Add configurable preservation logic
   - Include user customization options

5. [ ] **Create API Endpoints**
   - POST /api/v1/audio/analyze-silence
   - POST /api/v1/audio/trim-silence
   - Include progress tracking and status reporting

6. [ ] **Add Validation and Quality Assurance**
   - Validate audio file formats and quality
   - Include SNR threshold checking (>25dB requirement)
   - Add processing time optimization

### Validation Steps

1. [ ] Test with various audio formats (MP3, WAV, M4A)
2. [ ] Validate silence detection accuracy with test files
3. [ ] Test natural pause preservation
4. [ ] Verify 5-10% length reduction targets
5. [ ] Test concurrent processing performance

---

## 5. Dependencies

### Task Dependencies
- [ ] **T03-016**: librosa installation and configuration
- [ ] **T03-017**: FFmpeg setup and configuration
- [ ] **T03-018**: Audio quality validation implementation

### File Dependencies
- [ ] **Models** `backend/models/silence_analysis.py`: Data models for silence detection
- [ **Config** `backend/core/config.py`: Audio processing configuration
- [ **Utils** `backend/utils/video_processor.py`: Existing video processing utilities

### External Dependencies
- [ ] **Package** `librosa`: Audio analysis and RMS energy calculation
- [ ] **Package** `numpy`: Numerical operations (already installed)
- [ ] **Package** `soundfile**: Audio file I/O operations
- [ **Software** FFmpeg: Audio processing and trimming operations

---

## 6. Notes and Warnings

### Important Considerations
- RMS energy threshold needs tuning for different audio types and recording conditions
- Natural pause preservation requires careful confidence threshold calibration
- Audio quality must be preserved (>25dB SNR requirement)
- Processing time should be optimized for user experience
- FFmpeg integration requires proper error handling and timeout management

### Potential Issues
- **Issue**: False silence detection in quiet speech
  - **Mitigation**: Adjustable thresholds, confidence scoring, natural pause preservation
- **Issue**: Audio artifacts after trimming
  - **Mitigation**: Proper padding, smooth transitions, quality validation
- **Issue**: Performance issues with large audio files
  - **Mitigation**: Chunked processing, efficient algorithms, concurrent operations
- **Issue**: Incompatible audio formats
  - **Mitigation**: Format validation, FFmpeg preprocessing, supported format documentation

### Performance Considerations
- RMS energy calculation is CPU-intensive; optimize frame sizes
- Batch processing can significantly improve throughput
- Consider caching analysis results for repeated operations
- Monitor memory usage with large audio files
- FFmpeg operations should be properly managed to prevent resource leaks

### Audio Quality Considerations
- Validate audio SNR before and after processing
- Preserve original audio codec when possible
- Use appropriate frame sizes for different sample rates
- Consider audio normalization for consistent levels
- Test with various recording qualities and conditions

### Configuration Recommendations
- Default silence threshold of -40dB works for most speech content
- 1.5 second minimum duration prevents false positives
- 0.5 second merge gap combines related silence segments
- 0.1 second padding ensures smooth transitions
- Preserve natural pauses above 0.3 confidence to maintain speech flow

---

**Context Generated By**: Manual research using librosa documentation and web sources
**Research Sources**: Analytics Vidhya, GitHub audio processing tools, librosa documentation
**Review Status**: Pending Review
**Reviewer**: Development Team