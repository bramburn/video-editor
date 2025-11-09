# Context for Task T03-025: Implement Character Position to Timestamp Mapping

- **Status**: To Do
- **Source PRD**: PRDs/03-transcript-driven-scene-detection/
- **Target Files**:
    - `src/services/text_video_mapper.py`
    - `src/utils/character_positioner.py`
    - `src/models/video_segment.py`
    - `src/api/v1/endpoints/video_editing.py`
- **Generated**: 2025-11-08
- **Last Updated**: 2025-11-08

---

## 1. Current Code Analysis (Internal)

*Findings from transcript editing research and video-text mapping analysis.*

### Existing Codebase Structure
From project architecture, this integrates with:
- **Services Layer**: Text-to-video mapping and segment extraction logic
- **Utils Layer**: Character positioning and alignment algorithms
- **Models Layer**: Video segment and mapping data models
- **API Layer**: Video editing endpoints with text-based operations

**Current Architecture Pattern**: Mapping service with precise timing calculations
**Existing Dependencies**: AssemblyAI word timestamps (T03-009), video processing (T03-006), FFmpeg
**File Organization**: Modular mapping utilities with video editing integration

### Text-Video Mapping Requirements
From task analysis, this system needs to:
- Map text character positions to video timestamps with ±50ms accuracy
- Enable video segment extraction based on text selection
- Support real-time text-to-video synchronization
- Handle speaker-specific text segments
- Provide smooth video segment transitions and concatenation

---

## 2. External Best Practices (GitHub/Web Research)

### Advanced Character Position Mapping

**Source**: "Using Time-Coded Transcripts to Transform Your Video Editing" (Way With Words, 2024)
**Authority**: Professional transcript-based video editing patterns

```python
import re
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass
from bisect import bisect_left, bisect_right
import logging
from pathlib import Path

@dataclass
class CharacterPosition:
    char_index: int
    word_index: int
    char_in_word: int
    absolute_position: int

@dataclass
class TextSegment:
    start_char: int
    end_char: int
    text: str
    start_time: float
    end_time: float
    confidence: float
    speaker: Optional[int] = None

@dataclass
class VideoSegment:
    start_time: float
    end_time: float
    duration: float
    text_content: str
    source_file: str
    quality_preserved: bool

class CharacterTimestampMapper:
    def __init__(self, word_timestamps: List[WordTimestamp]):
        self.word_timestamps = word_timestamps
        self.char_positions = self._build_character_index()
        self.text_segments = self._build_text_segments()
        self.logger = logging.getLogger(__name__)

    def _build_character_index(self) -> List[CharacterPosition]:
        """Build comprehensive character position index"""
        char_positions = []
        absolute_char_pos = 0

        for word_idx, word in enumerate(self.word_timestamps):
            # Map each character in the word
            for char_idx, char in enumerate(word.word):
                char_pos = CharacterPosition(
                    char_index=char_idx,
                    word_index=word_idx,
                    char_in_word=char_idx,
                    absolute_position=absolute_char_pos + char_idx
                )
                char_positions.append(char_pos)

            # Add space character between words
            if word_idx < len(self.word_timestamps) - 1:
                space_pos = CharacterPosition(
                    char_index=len(word.word),  # Position of space
                    word_index=word_idx,
                    char_in_word=len(word.word),
                    absolute_position=absolute_char_pos + len(word.word)
                )
                char_positions.append(space_pos)

            absolute_char_pos += len(word.word) + 1  # +1 for space

        return char_positions

    def _build_text_segments(self) -> List[TextSegment]:
        """Build text segments for efficient lookup"""
        segments = []
        current_start = 0
        current_speaker = None

        for i, word in enumerate(self.word_timestamps):
            # Check for speaker change
            if current_speaker is None:
                current_speaker = word.speaker
            elif word.speaker != current_speaker:
                # Create segment for current speaker
                segment_end = char_positions[current_end_idx].absolute_position if i > 0 else 0

                segment = TextSegment(
                    start_char=current_start,
                    end_char=segment_end,
                    text=self._get_text_for_range(current_start, segment_end),
                    start_time=self.word_timestamps[current_word_idx].start,
                    end_time=word.start,
                    confidence=self._calculate_segment_confidence(current_word_idx, i),
                    speaker=current_speaker
                )
                segments.append(segment)

                current_start = segment_end + 1
                current_speaker = word.speaker

            current_word_idx = i

        # Add final segment
        if char_positions:
            final_segment = TextSegment(
                start_char=current_start,
                end_char=char_positions[-1].absolute_position,
                text=self._get_text_for_range(current_start, char_positions[-1].absolute_position),
                start_time=self.word_timestamps[current_word_idx].start,
                end_time=self.word_timestamps[-1].end,
                confidence=self._calculate_segment_confidence(current_word_idx, len(self.word_timestamps) - 1),
                speaker=current_speaker
            )
            segments.append(final_segment)

        return segments

    def get_timestamp_at_position(self, char_position: int) -> Optional[Tuple[float, float]]:
        """Get timestamp range for specific character position"""
        try:
            if not self.char_positions or char_position < 0:
                return None

            # Find the character position using binary search
            abs_positions = [pos.absolute_position for pos in self.char_positions]
            idx = bisect_left(abs_positions, char_position)

            if idx >= len(self.char_positions):
                # Position is beyond all characters
                last_word = self.word_timestamps[-1]
                return (last_word.end, last_word.end)

            char_info = self.char_positions[idx]
            word = self.word_timestamps[char_info.word_index]

            # Calculate precise timing within the word
            word_duration = word.end - word.start
            char_progress = char_info.char_index / len(word.word) if len(word.word) > 0 else 0

            precise_time = word.start + (char_progress * word_duration)

            return (precise_time, precise_time)

        except Exception as e:
            self.logger.error(f"Error getting timestamp at position {char_position}: {str(e)}")
            return None

    def get_timestamp_range_for_selection(
        self,
        start_pos: int,
        end_pos: int
    ) -> Optional[Tuple[float, float]]:
        """Get timestamp range for text selection"""
        try:
            start_timestamp = self.get_timestamp_at_position(start_pos)
            end_timestamp = self.get_timestamp_at_position(end_pos - 1)  # -1 for inclusive

            if start_timestamp and end_timestamp:
                return (start_timestamp[0], end_timestamp[1])

            return None

        except Exception as e:
            self.logger.error(f"Error getting timestamp range: {str(e)}")
            return None

    def find_text_position_for_timestamp(
        self,
        target_time: float
    ) -> Optional[int]:
        """Find character position for specific timestamp"""
        try:
            # Find the word containing the target time
            for word_idx, word in enumerate(self.word_timestamps):
                if word.start <= target_time <= word.end:
                    # Calculate position within the word
                    word_progress = (target_time - word.start) / (word.end - word.start)
                    char_in_word = int(word_progress * len(word.word))

                    # Calculate absolute position
                    absolute_pos = 0
                    for i in range(word_idx):
                        absolute_pos += len(self.word_timestamps[i].word) + 1  # +1 for space

                    absolute_pos += char_in_word
                    return absolute_pos

            # Target time is beyond all words
            if self.char_positions:
                return self.char_positions[-1].absolute_position + 1

            return 0

        except Exception as e:
            self.logger.error(f"Error finding position for timestamp {target_time}: {str(e)}")
            return None

    def _get_text_for_range(self, start_pos: int, end_pos: int) -> str:
        """Extract text for character range"""
        try:
            text_parts = []
            current_pos = 0

            for word in self.word_timestamps:
                word_start = current_pos
                word_end = current_pos + len(word.word)

                # Check if word overlaps with range
                if word_end > start_pos and word_start < end_pos:
                    # Calculate overlap
                    overlap_start = max(word_start, start_pos)
                    overlap_end = min(word_end, end_pos)

                    if overlap_start <= overlap_end:
                        # Extract relevant part of word
                        start_in_word = overlap_start - word_start
                        end_in_word = overlap_end - word_start
                        text_part = word.word[start_in_word:end_in_word]
                        text_parts.append(text_part)

                current_pos = word_end + 1  # +1 for space

                # Stop if we've reached the end position
                if current_pos > end_pos:
                    break

            return ' '.join(text_parts)

        except Exception as e:
            self.logger.error(f"Error extracting text for range {start_pos}-{end_pos}: {str(e)}")
            return ""

    def _calculate_segment_confidence(self, start_word_idx: int, end_word_idx: int) -> float:
        """Calculate confidence score for text segment"""
        try:
            if start_word_idx > end_word_idx:
                return 0.0

            confidences = [
                self.word_timestamps[i].confidence
                for i in range(start_word_idx, end_word_idx + 1)
            ]

            return sum(confidences) / len(confidences) if confidences else 0.0

        except Exception as e:
            self.logger.error(f"Error calculating segment confidence: {str(e)}")
            return 0.0

class VideoSegmentExtractor:
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.logger = logging.getLogger(__name__)

        # Default configuration
        self.config = {
            'fade_duration': 0.2,       # Crossfade duration in seconds
            'buffer_time': 0.1,         # Buffer around segments
            'output_format': 'mp4',      # Output video format
            'video_codec': 'libx264',   # Video codec
            'audio_codec': 'aac',       # Audio codec
            'quality': 'high',          # Quality preset
            'preserve_metadata': True   # Preserve original metadata
        }

        if config:
            self.config.update(config)

    async def extract_video_segments(
        self,
        input_video_path: str,
        segments: List[Tuple[float, float]],
        output_path: str
    ) -> bool:
        """Extract and concatenate video segments"""
        try:
            if not segments:
                # No segments to extract, copy original
                import shutil
                shutil.copy2(input_video_path, output_path)
                return True

            # Create temporary files for individual segments
            temp_files = []
            output_dir = Path(output_path).parent

            for i, (start_time, end_time) in enumerate(segments):
                temp_file = output_dir / f"segment_{i}_{int(time.time())}.mp4"

                success = await self._extract_single_segment(
                    input_video_path,
                    start_time,
                    end_time,
                    str(temp_file)
                )

                if success:
                    temp_files.append(str(temp_file))
                else:
                    # Clean up any extracted segments
                    for temp_file in temp_files:
                        if Path(temp_file).exists():
                            Path(temp_file).unlink()
                    return False

            # Concatenate all segments
            success = await self._concatenate_segments(temp_files, output_path)

            # Clean up temporary files
            for temp_file in temp_files:
                if Path(temp_file).exists():
                    Path(temp_file).unlink()

            return success

        except Exception as e:
            self.logger.error(f"Error extracting video segments: {str(e)}")
            return False

    async def _extract_single_segment(
        self,
        input_path: str,
        start_time: float,
        end_time: float,
        output_path: str
    ) -> bool:
        """Extract single video segment using FFmpeg"""
        try:
            # Apply buffer time
            buffered_start = max(0, start_time - self.config['buffer_time'])
            buffered_end = end_time + self.config['buffer_time']

            duration = buffered_end - buffered_start

            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-ss', str(buffered_start),
                '-t', str(duration),
                '-c:v', self.config['video_codec'],
                '-c:a', self.config['audio_codec'],
                '-preset', self._get_preset(),
                '-avoid_negative_ts', '1',
                '-y',  # Overwrite output file
                output_path
            ]

            # Execute FFmpeg command
            import subprocess
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120  # 2 minute timeout
            )

            if result.returncode != 0:
                self.logger.error(f"FFmpeg error extracting segment: {result.stderr}")
                return False

            return True

        except subprocess.TimeoutExpired:
            self.logger.error("FFmpeg segment extraction timed out")
            return False
        except Exception as e:
            self.logger.error(f"Error extracting segment {start_time}-{end_time}: {str(e)}")
            return False

    async def _concatenate_segments(
        self,
        segment_files: List[str],
        output_path: str
    ) -> bool:
        """Concatenate video segments with transitions"""
        try:
            if len(segment_files) == 1:
                # Single segment, just copy
                import shutil
                shutil.copy2(segment_files[0], output_path)
                return True

            # Create concat list file
            concat_file = Path(output_path).parent / "concat_list.txt"
            with open(concat_file, 'w') as f:
                for segment_file in segment_files:
                    f.write(f"file '{segment_file}'\n")

            # Build FFmpeg command with crossfades
            if self.config['fade_duration'] > 0 and len(segment_files) > 1:
                # Use concat demuxer with crossfade filter
                filter_complex = self._build_crossfade_filter(len(segment_files))

                cmd = [
                    'ffmpeg',
                    '-f', 'concat',
                    '-safe', '0',
                    '-i', str(concat_file),
                    '-filter_complex', filter_complex,
                    '-c:v', self.config['video_codec'],
                    '-c:a', self.config['audio_codec'],
                    '-preset', self._get_preset(),
                    '-y',
                    output_path
                ]
            else:
                # Simple concatenation
                cmd = [
                    'ffmpeg',
                    '-f', 'concat',
                    '-safe', '0',
                    '-i', str(concat_file),
                    '-c', 'copy',  # Copy streams to preserve quality
                    '-y',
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

            # Clean up concat file
            if concat_file.exists():
                concat_file.unlink()

            if result.returncode != 0:
                self.logger.error(f"FFmpeg concatenation error: {result.stderr}")
                return False

            return True

        except subprocess.TimeoutExpired:
            self.logger.error("FFmpeg concatenation timed out")
            return False
        except Exception as e:
            self.logger.error(f"Error concatenating segments: {str(e)}")
            return False

    def _build_crossfade_filter(self, num_segments: int) -> str:
        """Build FFmpeg filter complex for crossfades between segments"""
        filters = []
        fade_duration = self.config['fade_duration']

        # Build crossfade filters
        for i in range(num_segments - 1):
            # Crossfade between segment i and i+1
            filters.append(
                f"[{i}:v][{i+1}:v]xfade=transition=fade:duration={fade_duration}:offset={i+1}[v{i+1}]"
            )
            filters.append(
                f"[{i}:a][{i+1}:a]acrossfade=d={fade_duration}[a{i+1}]"
            )

        # Final mapping
        video_inputs = ''.join(f"[v{i}]" for i in range(num_segments))
        audio_inputs = ''.join(f"[a{i}]" for i in range(num_segments))

        filters.append(f"{video_inputs}concat=n={num_segments}:v=1:a=0[outv]")
        filters.append(f"{audio_inputs}concat=n={num_segments}:v=0:a=1[outa]")

        return ';'.join(filters)

    def _get_preset(self) -> str:
        """Get FFmpeg preset based on quality setting"""
        quality_map = {
            'low': 'ultrafast',
            'medium': 'medium',
            'high': 'slow',
            'ultra': 'veryslow'
        }
        return quality_map.get(self.config['quality'], 'medium')

class TextVideoEditor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.segment_extractor = VideoSegmentExtractor()

    async def edit_video_by_text_selection(
        self,
        input_video_path: str,
        transcript_mapper: CharacterTimestampMapper,
        selection_start: int,
        selection_end: int,
        output_path: str
    ) -> Dict[str, Any]:
        """Edit video based on text selection"""
        try:
            # Get timestamp range for selection
            timestamp_range = transcript_mapper.get_timestamp_range_for_selection(
                selection_start, selection_end
            )

            if not timestamp_range:
                raise TextEditingError("Could not determine timestamps for text selection")

            start_time, end_time = timestamp_range

            # Extract video segment
            success = await self.segment_extractor.extract_video_segments(
                input_video_path,
                [(start_time, end_time)],
                output_path
            )

            if not success:
                raise TextEditingError("Failed to extract video segment")

            # Get selected text for reference
            selected_text = transcript_mapper.get_text_for_range(selection_start, selection_end)

            return {
                'success': True,
                'output_path': output_path,
                'selected_text': selected_text,
                'start_time': start_time,
                'end_time': end_time,
                'duration': end_time - start_time
            }

        except Exception as e:
            self.logger.error(f"Error editing video by text selection: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    async def create_compilation_from_text_selections(
        self,
        input_video_path: str,
        transcript_mapper: CharacterTimestampMapper,
        selections: List[Tuple[int, int]],  # List of (start, end) character positions
        output_path: str
    ) -> Dict[str, Any]:
        """Create video compilation from multiple text selections"""
        try:
            # Convert text selections to timestamp ranges
            segments = []
            selected_texts = []

            for start_pos, end_pos in selections:
                timestamp_range = transcript_mapper.get_timestamp_range_for_selection(
                    start_pos, end_pos
                )

                if timestamp_range:
                    segments.append(timestamp_range)
                    selected_text = transcript_mapper.get_text_for_range(start_pos, end_pos)
                    selected_texts.append(selected_text)
                else:
                    self.logger.warning(f"Could not determine timestamps for selection {start_pos}-{end_pos}")

            if not segments:
                raise TextEditingError("No valid segments found for text selections")

            # Extract and concatenate segments
            success = await self.segment_extractor.extract_video_segments(
                input_video_path,
                segments,
                output_path
            )

            if not success:
                raise TextEditingError("Failed to create video compilation")

            return {
                'success': True,
                'output_path': output_path,
                'segments_extracted': len(segments),
                'selected_texts': selected_texts,
                'total_duration': sum(end - start for start, end in segments)
            }

        except Exception as e:
            self.logger.error(f"Error creating compilation from text selections: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

class TextEditingError(Exception):
    """Custom exception for text-based video editing errors"""
    pass

# API Integration Example
@app.post("/api/v1/videos/extract/text")
async def extract_video_by_text_selection(
    video_file: str = Form(...),
    transcript_id: str = Form(...),
    selection_start: int = Form(...),
    selection_end: int = Form(...),
    output_filename: Optional[str] = Form(None)
):
    """Extract video segment based on text selection"""
    try:
        # Get transcript and word timestamps
        transcript = await get_transcript_by_id(transcript_id)
        word_timestamps = await get_word_timestamps(transcript_id)

        if not word_timestamps:
            raise HTTPException(status_code=404, detail="Word timestamps not found")

        # Create mapper
        mapper = CharacterTimestampMapper(word_timestamps)

        # Generate output path
        if not output_filename:
            output_filename = f"extracted_{int(time.time())}.mp4"

        output_path = f"outputs/{output_filename}"

        # Extract video segment
        editor = TextVideoEditor()
        result = await editor.edit_video_by_text_selection(
            video_file,
            mapper,
            selection_start,
            selection_end,
            output_path
        )

        if result['success']:
            return {
                "success": True,
                "output_path": output_path,
                "selected_text": result['selected_text'],
                "duration": result['duration'],
                "download_url": f"/downloads/{output_filename}"
            }
        else:
            raise HTTPException(status_code=500, detail=result['error'])

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Text-based extraction failed: {str(e)}")
```

**Key Takeaways**:
- Binary search enables efficient character position to timestamp mapping
- Precise timing calculation within words using progress ratios
- FFmpeg integration for actual video segment extraction
- Support for multiple selections and compilation
- Crossfade transitions for smooth video concatenation

---

## 3. Internal Knowledge Base (Memory)

### Cached Knowledge
No existing text-video mapping knowledge found in the project memory.

### Related Memories
- Project focuses on transcript-driven video editing capabilities
- Word-level timestamps available from AssemblyAI integration (T03-009)
- FFmpeg integration established from previous video processing work
- Precision timing critical for user experience

---

## 4. Suggested Implementation Plan

### Prerequisites

1. [ ] Word-level timestamp processing completed (T03-009)
2. [ ] FFmpeg integration available from previous sprints
3. [ ] Understanding of video processing and codec requirements
4. [ ] File storage system for extracted segments

### Implementation Steps

1. [ ] **Create Character Positioning Models**
   - File: `backend/models/video_segment.py`
   - Define CharacterPosition, TextSegment, VideoSegment models
   - Include mapping validation schemas

2. [ ] **Implement Character Position Mapper**
   - File: `backend/utils/character_positioner.py`
   - Build character-to-timestamp mapping with binary search
   - Include bidirectional mapping functionality

3. [ ] **Create Text-Video Mapping Service**
   - File: `backend/services/text_video_mapper.py`
   - Implement precise timing calculations
   - Include confidence-based mapping validation

4. [ ] **Implement Video Segment Extractor**
   - File: `backend/services/text_video_mapper.py` (continued)
   - FFmpeg-based segment extraction and concatenation
   - Include crossfade transitions and quality preservation

5. [ ] **Create Text Video Editor**
   - File: `backend/services/text_video_mapper.py` (continued)
   - High-level editing operations and compilation
   - Include batch processing capabilities

6. [ ] **Create API Endpoints**
   - File: `backend/api/v1/endpoints/video_editing.py`
   - POST /api/v1/videos/extract/text endpoint
   - Include progress tracking and status reporting

### Validation Steps

1. [ ] Test character position to timestamp mapping accuracy (±50ms)
2. [ ] Validate video segment extraction quality
3. [ ] Test multiple selections compilation
4. [ ] Verify smooth transitions between segments
5. [ ] Test with various video formats and codecs

---

## 5. Dependencies

### Task Dependencies
- [ ] **T03-009**: Word-level timestamp processing (provides timestamp data)
- [ ] **T03-012**: Transcript retrieval endpoints (provides transcript data)
- [ ] **T03-026**: Video segment extraction (complementary functionality)

### File Dependencies
- [ ] **Models** `backend/models/video_segment.py`: Video segment data models
- [ ] **Utils** `backend/utils/character_positioner.py`: Position mapping utilities
- [ ] **Config** `backend/core/config.py`: Video processing configuration

### External Dependencies
- [ ] **Package** `bisect**: Binary search operations (built-in)
- [ **Software** FFmpeg: Video segment extraction and processing
- [ **Storage**: File system for temporary and output video files
- [ **Database**: Transcript and timestamp storage

---

## 6. Notes and Warnings

### Important Considerations
- ±50ms accuracy requirement is critical for user experience
- Character position mapping depends on accurate word timestamps
- Video quality preservation important during extraction and concatenation
- Temporary file management necessary for segment processing
- Memory efficiency important for large video files

### Potential Issues
- **Issue**: Timestamp mapping errors causing incorrect video segments
  - **Mitigation**: Confidence validation, edge case handling, user feedback mechanisms
- **Issue**: Video quality degradation during segment extraction
  - **Mitigation**: Preserve original codecs, quality settings, minimal re-encoding
- **Issue**: Performance issues with large video files
  - **Mitigation**: Streaming processing, efficient algorithms, progress reporting
- **Issue**: Synchronization issues between audio and video in segments
  - **Mitigation**: Careful FFmpeg parameter tuning, validation testing

### Performance Considerations
- Binary search provides O(log n) character position lookup
- Segment concatenation can be memory-intensive for long videos
- Consider streaming processing for large file operations
- Cache frequently accessed timestamp mappings
- Optimize FFmpeg operations with appropriate codecs and settings

### Accuracy Requirements
- ±50ms character position to timestamp mapping accuracy
- Preserve frame-perfect video quality during extraction
- Maintain audio-video synchronization
- Validate timing accuracy with test cases
- Provide user feedback mechanisms for accuracy improvements

### User Experience Considerations
- Real-time text selection highlighting in video interface
- Smooth video playback during text-based navigation
- Progress indicators for processing operations
- Error handling with user-friendly messages
- Support for undo/redo operations in text editing

### File Management
- Temporary files should be cleaned up after processing
- Output file naming conventions for organization
- Storage space management for large video operations
- Backup strategies for important video content
- Access control for video file operations

---

**Context Generated By**: Manual research using transcript editing documentation and video processing guides
**Research Sources**: Way With Words, AssemblyAI timestamp guides, FFmpeg documentation
**Review Status**: Pending Review
**Reviewer**: Development Team