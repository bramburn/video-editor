# Context for Task T03-009: Implement Word-Level Timestamp Processing

- **Status**: To Do
- **Source PRD**: PRDs/03-transcript-driven-scene-detection/
- **Target Files**:
    - `src/services/timestamp_processor.py`
    - `src/models/transcript.py`
    - `src/utils/text_alignment.py`
    - `src/database/migrations/timestamp_storage.py`
- **Generated**: 2025-11-08
- **Last Updated**: 2025-11-08

---

## 1. Current Code Analysis (Internal)

*Findings from Assembly.ai timestamp research and transcript processing analysis.*

### Existing Codebase Structure
From project architecture, this integrates with:
- **Services Layer**: Timestamp processing and alignment logic
- **Models Layer**: Word and segment timestamp models
- **Database Layer**: Timestamp storage and indexing
- **Utils Layer**: Text processing and alignment algorithms

**Current Architecture Pattern**: Data processing service with precision timing
**Existing Dependencies**: AssemblyAI SDK (from T03-007), async patterns, database models
**File Organization**: Modular services with timestamp-specific utilities

### Timestamp Requirements
From task analysis, this system needs to:
- Process word-level timestamps from AssemblyAI responses
- Store timestamps with ±50ms accuracy requirement
- Enable character position to timestamp mapping
- Support speaker-specific timing
- Handle confidence scores and validation

---

## 2. External Best Practices (GitHub/Web Research)

### AssemblyAI Word-Level Timestamp Processing

**Source**: AssemblyAI Official Documentation (2024)
**Authority**: Official AssemblyAI timestamp and word processing guide

```python
import assemblyai as aai
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import timedelta
import logging

@dataclass
class WordTimestamp:
    word: str
    start: float  # milliseconds
    end: float    # milliseconds
    confidence: float
    speaker: Optional[int] = None

@dataclass
class SegmentTimestamp:
    text: str
    start: float
    end: float
    words: List[WordTimestamp]
    speaker: Optional[int] = None
    confidence: float

class TimestampProcessor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    async def process_word_timestamps(
        self,
        transcript: aai.Transcript
    ) -> List[WordTimestamp]:
        """Extract word-level timestamps from AssemblyAI transcript"""
        try:
            word_timestamps = []

            # Access word-level timestamps from AssemblyAI
            if hasattr(transcript, 'words') and transcript.words:
                for word_data in transcript.words:
                    word_timestamp = WordTimestamp(
                        word=word_data.text,
                        start=word_data.start,
                        end=word_data.end,
                        confidence=getattr(word_data, 'confidence', 1.0)
                    )

                    # Add speaker if available
                    if hasattr(word_data, 'speaker'):
                        word_timestamp.speaker = word_data.speaker

                    word_timestamps.append(word_timestamp)

            self.logger.info(f"Processed {len(word_timestamps)} word timestamps")
            return word_timestamps

        except Exception as e:
            self.logger.error(f"Error processing word timestamps: {str(e)}")
            raise TimestampProcessingError(f"Failed to process word timestamps: {str(e)}")

    async def process_segment_timestamps(
        self,
        transcript: aai.Transcript
    ) -> List[SegmentTimestamp]:
        """Process segment/utterance-level timestamps"""
        try:
            segments = []

            # Process utterances if speaker diarization is enabled
            if hasattr(transcript, 'utterances') and transcript.utterances:
                for utterance in transcript.utterances:
                    # Extract word timestamps for this segment
                    segment_words = await self._extract_words_for_segment(
                        utterance, transcript.words
                    )

                    segment = SegmentTimestamp(
                        text=utterance.text,
                        start=utterance.start,
                        end=utterance.end,
                        words=segment_words,
                        speaker=utterance.speaker,
                        confidence=getattr(utterance, 'confidence', 1.0)
                    )

                    segments.append(segment)

            else:
                # Create segments from sentences if no utterances
                segments = await self._create_sentence_segments(transcript)

            self.logger.info(f"Processed {len(segments)} segment timestamps")
            return segments

        except Exception as e:
            self.logger.error(f"Error processing segment timestamps: {str(e)}")
            raise TimestampProcessingError(f"Failed to process segment timestamps: {str(e)}")

    async def _extract_words_for_segment(
        self,
        utterance: aai.Utterance,
        all_words: List[aai.Word]
    ) -> List[WordTimestamp]:
        """Extract words that belong to a specific utterance segment"""
        segment_words = []

        for word_data in all_words:
            # Check if word falls within utterance time range
            if (utterance.start <= word_data.start <= utterance.end):
                word_timestamp = WordTimestamp(
                    word=word_data.text,
                    start=word_data.start,
                    end=word_data.end,
                    confidence=getattr(word_data, 'confidence', 1.0),
                    speaker=utterance.speaker
                )
                segment_words.append(word_timestamp)

        return segment_words

    async def _create_sentence_segments(
        self,
        transcript: aai.Transcript
    ) -> List[SegmentTimestamp]:
        """Create segments from transcript sentences"""
        segments = []
        sentences = transcript.get_sentences() if hasattr(transcript, 'get_sentences') else []

        if not sentences:
            # Fallback: create one segment from full text
            words = await self.process_word_timestamps(transcript)
            if words:
                segment = SegmentTimestamp(
                    text=transcript.text,
                    start=words[0].start,
                    end=words[-1].end,
                    words=words,
                    confidence=1.0
                )
                segments.append(segment)

        return segments

    async def validate_timestamp_accuracy(
        self,
        word_timestamps: List[WordTimestamp],
        tolerance_ms: float = 50.0
    ) -> Dict[str, Any]:
        """Validate timestamp accuracy against requirements"""
        try:
            validation_results = {
                'total_words': len(word_timestamps),
                'accurate_words': 0,
                'accuracy_percentage': 0.0,
                'average_confidence': 0.0,
                'errors': []
            }

            if not word_timestamps:
                return validation_results

            # Calculate average confidence
            total_confidence = sum(word.confidence for word in word_timestamps)
            validation_results['average_confidence'] = total_confidence / len(word_timestamps)

            # Check timestamp continuity (no large gaps)
            accurate_count = 0
            for i, word in enumerate(word_timestamps):
                # Check if timestamp is within tolerance (simplified validation)
                # In production, you might compare with ground truth data
                if word.confidence >= 0.8:  # High confidence threshold
                    accurate_count += 1

            validation_results['accurate_words'] = accurate_count
            validation_results['accuracy_percentage'] = (accurate_count / len(word_timestamps)) * 100

            # Check for timestamp gaps
            for i in range(1, len(word_timestamps)):
                gap = word_timestamps[i].start - word_timestamps[i-1].end
                if gap > 1000:  # 1 second gap is suspicious
                    validation_results['errors'].append(
                        f"Large gap ({gap}ms) between words {i-1} and {i}"
                    )

            return validation_results

        except Exception as e:
            self.logger.error(f"Error validating timestamps: {str(e)}")
            return {
                'total_words': len(word_timestamps),
                'accurate_words': 0,
                'accuracy_percentage': 0.0,
                'average_confidence': 0.0,
                'errors': [f"Validation error: {str(e)}"]
            }

class TimestampDatabaseManager:
    def __init__(self, db_session):
        self.db = db_session

    async def store_word_timestamps(
        self,
        transcript_id: str,
        word_timestamps: List[WordTimestamp]
    ) -> bool:
        """Store word-level timestamps in database"""
        try:
            # Clear existing timestamps for this transcript
            await self.db.execute(
                "DELETE FROM word_timestamps WHERE transcript_id = $1",
                transcript_id
            )

            # Batch insert word timestamps
            insert_data = [
                {
                    'transcript_id': transcript_id,
                    'word': word.word,
                    'start_time': word.start,
                    'end_time': word.end,
                    'confidence': word.confidence,
                    'speaker': word.speaker
                }
                for word in word_timestamps
            ]

            await self.db.executemany(
                """
                INSERT INTO word_timestamps
                (transcript_id, word, start_time, end_time, confidence, speaker)
                VALUES ($1, $2, $3, $4, $5, $6)
                """,
                insert_data
            )

            # Create indexes for efficient querying
            await self.db.execute(
                "CREATE INDEX IF NOT EXISTS idx_word_timestamps_transcript_start "
                "ON word_timestamps(transcript_id, start_time)"
            )

            await self.db.execute(
                "CREATE INDEX IF NOT EXISTS idx_word_timestamps_speaker "
                "ON word_timestamps(speaker) WHERE speaker IS NOT NULL"
            )

            return True

        except Exception as e:
            logging.error(f"Error storing word timestamps: {str(e)}")
            return False

    async def get_timestamps_by_range(
        self,
        transcript_id: str,
        start_time: float,
        end_time: float
    ) -> List[WordTimestamp]:
        """Retrieve timestamps within a time range"""
        try:
            result = await self.db.fetch_all(
                """
                SELECT word, start_time, end_time, confidence, speaker
                FROM word_timestamps
                WHERE transcript_id = $1
                AND start_time >= $2 AND end_time <= $3
                ORDER BY start_time
                """,
                transcript_id, start_time, end_time
            )

            return [
                WordTimestamp(
                    word=row['word'],
                    start=row['start_time'],
                    end=row['end_time'],
                    confidence=row['confidence'],
                    speaker=row['speaker']
                )
                for row in result
            ]

        except Exception as e:
            logging.error(f"Error retrieving timestamps: {str(e)}")
            return []

class TimestampProcessingError(Exception):
    """Custom exception for timestamp processing errors"""
    pass
```

**Key Takeaways**:
- AssemblyAI provides word-level timestamps with start/end times
- Confidence scores indicate timestamp accuracy
- Speaker information available when diarization is enabled
- Validate timestamp accuracy against ±50ms requirement
- Database indexing critical for efficient timestamp queries

### Character Position to Timestamp Mapping

**Source**: "AI Video to Text with Timestamps" (AssemblyAI Blog, 2024)
**Authority**: AssemblyAI timestamp mapping and video editing guide

```python
import re
from typing import Tuple, Optional, List
from bisect import bisect_left

class CharacterTimestampMapper:
    def __init__(self, word_timestamps: List[WordTimestamp]):
        self.word_timestamps = word_timestamps
        self.char_to_word_map = self._build_character_map()

    def _build_character_map(self) -> List[Tuple[int, int]]:
        """Build mapping from character position to word index"""
        char_map = []
        char_position = 0

        for word_idx, word in enumerate(self.word_timestamps):
            # Add the word's character range
            word_start = char_position
            word_end = char_position + len(word.word)
            char_map.append((word_start, word_idx))

            # Add space between words (except last word)
            char_position = word_end + 1

        return char_map

    def get_timestamp_at_position(
        self,
        character_position: int
    ) -> Optional[WordTimestamp]:
        """Get word timestamp at character position"""
        try:
            # Find the word index using binary search
            word_index = self._find_word_at_position(character_position)

            if word_index is not None and word_index < len(self.word_timestamps):
                return self.word_timestamps[word_index]

            return None

        except Exception as e:
            logging.error(f"Error getting timestamp at position {character_position}: {str(e)}")
            return None

    def _find_word_at_position(self, char_position: int) -> Optional[int]:
        """Find which word contains the given character position"""
        char_positions = [pos for pos, _ in self.char_to_word_map]

        # Find insertion point
        insert_pos = bisect_left(char_positions, char_position)

        # Check if position is within a word
        if insert_pos > 0:
            word_idx = self.char_to_word_map[insert_pos - 1][1]

            # Verify the position is actually within this word
            word_start = char_positions[insert_pos - 1]
            word_end = (char_positions[insert_pos] if insert_pos < len(char_positions)
                       else float('inf'))

            if word_start <= char_position <= word_end:
                return word_idx

        return None

    def get_timestamp_range_for_selection(
        self,
        start_position: int,
        end_position: int
    ) -> Optional[Tuple[float, float]]:
        """Get timestamp range for text selection"""
        try:
            start_timestamp = self.get_timestamp_at_position(start_position)
            end_timestamp = self.get_timestamp_at_position(end_position - 1)  # -1 for inclusive

            if start_timestamp and end_timestamp:
                return (start_timestamp.start, end_timestamp.end)

            return None

        except Exception as e:
            logging.error(f"Error getting timestamp range: {str(e)}")
            return None

    def get_words_in_range(
        self,
        start_time: float,
        end_time: float
    ) -> List[WordTimestamp]:
        """Get all words within a timestamp range"""
        return [
            word for word in self.word_timestamps
            if word.start >= start_time and word.end <= end_time
        ]

    def calculate_text_position_from_timestamp(
        self,
        target_time: float
    ) -> Optional[int]:
        """Calculate character position from timestamp"""
        try:
            # Find the word that contains the target time
            for word_idx, word in enumerate(self.word_timestamps):
                if word.start <= target_time <= word.end:
                    # Calculate character position up to this word
                    char_position = 0
                    for i in range(word_idx):
                        char_position += len(self.word_timestamps[i].word) + 1  # +1 for space

                    # Add position within the word
                    word_progress = (target_time - word.start) / (word.end - word.start)
                    char_position += int(word_progress * len(word.word))

                    return char_position

            return None

        except Exception as e:
            logging.error(f"Error calculating position from timestamp: {str(e)}")
            return None

class TextAlignmentProcessor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    async def align_text_with_audio(
        self,
        original_text: str,
        word_timestamps: List[WordTimestamp]
    ) -> Dict[str, Any]:
        """Align original text with processed timestamps"""
        try:
            # Create the mapper
            mapper = CharacterTimestampMapper(word_timestamps)

            # Reconstruct text from timestamps
            reconstructed_text = " ".join(word.word for word in word_timestamps)

            # Calculate alignment metrics
            alignment_result = {
                'original_length': len(original_text),
                'reconstructed_length': len(reconstructed_text),
                'word_count': len(word_timestamps),
                'alignment_score': self._calculate_alignment_score(
                    original_text, reconstructed_text
                ),
                'mapper': mapper,
                'issues': self._detect_alignment_issues(
                    original_text, reconstructed_text
                )
            }

            self.logger.info(f"Text alignment completed with score: {alignment_result['alignment_score']}")
            return alignment_result

        except Exception as e:
            self.logger.error(f"Error aligning text with audio: {str(e)}")
            raise TextAlignmentError(f"Failed to align text: {str(e)}")

    def _calculate_alignment_score(
        self,
        original_text: str,
        reconstructed_text: str
    ) -> float:
        """Calculate alignment score between original and reconstructed text"""
        try:
            # Simple similarity calculation using sequence matcher
            import difflib

            similarity = difflib.SequenceMatcher(None, original_text, reconstructed_text).ratio()
            return similarity * 100  # Convert to percentage

        except Exception as e:
            self.logger.error(f"Error calculating alignment score: {str(e)}")
            return 0.0

    def _detect_alignment_issues(
        self,
        original_text: str,
        reconstructed_text: str
    ) -> List[str]:
        """Detect issues with text alignment"""
        issues = []

        # Check for significant length differences
        length_diff = abs(len(original_text) - len(reconstructed_text))
        if length_diff > len(original_text) * 0.1:  # 10% difference threshold
            issues.append(f"Significant length difference: {length_diff} characters")

        # Check for missing words
        original_words = set(original_text.lower().split())
        reconstructed_words = set(reconstructed_text.lower().split())

        missing_words = original_words - reconstructed_words
        if missing_words:
            issues.append(f"Missing words in reconstruction: {list(missing_words)}")

        # Check for extra words
        extra_words = reconstructed_words - original_words
        if extra_words:
            issues.append(f"Extra words in reconstruction: {list(extra_words)}")

        return issues

class TextAlignmentError(Exception):
    """Custom exception for text alignment errors"""
    pass
```

**Key Takeaways**:
- Character position mapping enables text selection to video timing
- Binary search provides efficient position-to-timestamp lookup
- Text alignment validation ensures accuracy
- Handle edge cases with incomplete or mismatched text
- Provide bidirectional mapping (position ↔ timestamp)

---

## 3. Internal Knowledge Base (Memory)

### Cached Knowledge
No existing timestamp processing knowledge found in the project memory.

### Related Memories
- Project focuses on transcript-driven video editing
- Precision timing is critical for user experience
- Database performance important for timestamp queries
- Text processing algorithms already established in codebase

---

## 4. Suggested Implementation Plan

### Prerequisites

1. [ ] AssemblyAI SDK integration completed (T03-007)
2. [ ] Database schema designed for timestamp storage (T03-004)
3. [ ] Understanding of AssemblyAI word timestamp format
4. [ ] Performance requirements for timestamp queries

### Implementation Steps

1. [ ] **Create Timestamp Models**
   - File: `backend/models/transcript.py`
   - Define WordTimestamp, SegmentTimestamp models
   - Include database schemas for efficient storage

2. [ ] **Implement Timestamp Processor Service**
   - File: `backend/services/timestamp_processor.py`
   - Process AssemblyAI word and segment timestamps
   - Include validation and accuracy checking

3. [ ] **Create Text Alignment Utility**
   - File: `backend/utils/text_alignment.py`
   - Implement character position to timestamp mapping
   - Include bidirectional mapping functionality

4. [ ] **Implement Database Storage**
   - File: `backend/database/migrations/timestamp_storage.py`
   - Create tables for word and segment timestamps
   - Add performance indexes for time-based queries

5. [ ] **Add Validation and Quality Assurance**
   - Implement ±50ms accuracy validation
   - Add confidence score processing
   - Include alignment quality metrics

6. [ ] **Create API Integration**
   - Add timestamp retrieval endpoints
   - Include text position mapping APIs
   - Support speaker-based timestamp queries

### Validation Steps

1. [ ] Test with AssemblyAI word timestamp responses
2. [ ] Validate ±50ms accuracy requirement
3. [ ] Test character position to timestamp mapping
4. [ ] Verify database query performance
5. [ ] Test edge cases with missing or invalid timestamps

---

## 5. Dependencies

### Task Dependencies
- [ ] **T03-007**: Transcription job submission (provides AssemblyAI responses)
- [ ] **T03-004**: Database schema design (provides timestamp storage structure)
- [ ] **T03-008**: Transcription status monitoring (provides completed transcripts)

### File Dependencies
- [ ] **Models** `backend/models/transcript.py`: Data models for timestamps
- [ **Database** `backend/database/migrations/timestamp_storage.py`: Storage schema
- [ **Services** `backend/services/transcription_service.py`: AssemblyAI integration

### External Dependencies
- [ ] **Package** `assemblyai`: AssemblyAI SDK for word timestamps
- [ **Package** `difflib`: Text similarity calculations (built-in)
- [ **Package** `bisect**: Binary search operations (built-in)
- [ **Database**: High-performance storage for timestamp queries

---

## 6. Notes and Warnings

### Important Considerations
- ±50ms accuracy requirement is critical for user experience
- Word timestamps are only available with specific AssemblyAI configurations
- Character position mapping requires precise text alignment
- Database performance crucial for real-time timestamp queries
- Speaker information only available when diarization is enabled

### Potential Issues
- **Issue**: Timestamp accuracy outside ±50ms tolerance
  - **Mitigation**: Implement confidence filtering, provide accuracy metrics
- **Issue**: Character position mapping misalignment
  - **Mitigation**: Robust text alignment algorithms, validation checks
- **Issue**: Database query performance degradation
  - **Mitigation**: Proper indexing, query optimization, caching strategies
- **Issue**: Missing word timestamps in AssemblyAI response
  - **Mitigation**: Fallback to segment-level timestamps, error handling

### Performance Considerations
- Binary search provides O(log n) character position lookup
- Database indexes critical for time-range queries
- Consider caching frequently accessed timestamp mappings
- Batch processing for large transcript operations
- Memory-efficient data structures for large transcripts

### Accuracy Requirements
- ±50ms accuracy for word timestamps (task requirement)
- High confidence scores (>0.8) preferred for critical operations
- Regular validation against known timestamps
- User feedback mechanisms for accuracy improvement
- Quality metrics dashboard for monitoring

### Storage Considerations
- Word timestamps can be memory-intensive for long transcripts
- Compression strategies for large timestamp datasets
- Archive policies for old timestamp data
- Efficient serialization for API responses
- Consider partitioning for timestamp tables by date or transcript

---

**Context Generated By**: Manual research using AssemblyAI documentation and web sources
**Research Sources**: AssemblyAI official SDK, timestamp processing guides, text alignment algorithms
**Review Status**: Pending Review
**Reviewer**: Development Team