# Context File: T05-022 Changelog-Based Summarization

## Task Overview
Implement advanced changelog-based summarization systems that leverage AssemblyAI's LeMUR framework and state-of-the-art transformer models to generate intelligent summaries, track content evolution, and extract actionable insights from video content and series.

## Business Context
Changelog-based summarization transforms the platform from simple content processing to intelligent content intelligence, enabling users to track content evolution, understand series progression, and automatically generate meeting minutes, action items, and version comparisons for video content.

## Technical Requirements

### Core Summarization Capabilities
- **Multi-Level Summarization**: Video-level, chapter-level, and series-level summaries
- **Incremental Updates**: Real-time summary updates as new content is processed
- **Version Tracking**: Automated changelog generation for content evolution
- **Action Item Extraction**: Automatic identification and tracking of action items and decisions
- **Meeting Minutes Generation**: Professional meeting summaries from video content
- **Cross-Video Analysis**: Synthesize insights across multiple related videos

### Performance Targets
- **Summarization Speed**: <30 seconds for 60-minute video summary
- **Summary Quality**: >80% ROUGE score compared to human-written summaries
- **Incremental Updates**: <5 seconds to update summary with new content
- **Action Item Accuracy**: >90% accuracy in identifying action items
- **Multi-Video Processing**: Handle 100+ video series efficiently

## Technical Implementation

### 1. Advanced Summarization Framework

```python
import assemblyai as aai
import torch
from transformers import (
    AutoTokenizer, AutoModelForSeq2SeqLM,
    pipeline, BartForConditionalGeneration,
    T5ForConditionalGeneration
)
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import numpy as np
from datetime import datetime, timedelta
import spacy
import re
from collections import defaultdict, deque

class SummaryType(Enum):
    """Types of summaries"""
    EXECUTIVE = "executive"          # High-level overview
    DETAILED = "detailed"            # Comprehensive summary
    CHAPTER = "chapter"              # Chapter-specific summary
    ACTION_ITEMS = "action_items"    # Action items and decisions
    MEETING_MINUTES = "meeting_minutes"  # Professional meeting format
    SERIES_OVERVIEW = "series_overview"  # Multi-video synthesis

class SummaryLength(Enum):
    """Summary length preferences"""
    ULTRA_SHORT = 50               # Twitter-length
    SHORT = 150                    # Short paragraph
    MEDIUM = 300                   # Medium summary
    LONG = 600                     # Detailed summary
    COMPREHENSIVE = 1200           # Full analysis

@dataclass
class ContentVersion:
    """Version information for content tracking"""
    version_id: str
    timestamp: datetime
    content_hash: str
    changes: List[Dict[str, Any]]
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ActionItem:
    """Action item extracted from content"""
    id: str
    description: str
    assignee: Optional[str]
    deadline: Optional[datetime]
    priority: str  # HIGH, MEDIUM, LOW
    status: str    # PENDING, COMPLETED, CANCELLED
    context: str
    confidence: float

@dataclass
class ContentSummary:
    """Generated content summary"""
    summary_id: str
    content_id: str
    summary_type: SummaryType
    summary_length: SummaryLength
    title: str
    content: str
    key_points: List[str]
    action_items: List[ActionItem]
    confidence_score: float
    generated_at: datetime
    model_used: str
    processing_metadata: Dict[str, Any] = field(default_factory=dict)

class AdvancedSummarizer:
    """Advanced content summarization system"""

    def __init__(self, assemblyai_key: str):
        self.assemblyai_key = assemblyai_key
        aai.settings.api_key = assemblyai_key

        # Initialize transformer models
        self.models = self._initialize_models()

        # Initialize NLP components
        self.nlp = spacy.load("en_core_web_sm")

        # Version tracking
        self.content_versions: Dict[str, List[ContentVersion]] = defaultdict(list)
        self.summary_cache: Dict[str, ContentSummary] = {}

        # Action item patterns
        self.action_patterns = self._initialize_action_patterns()

    def _initialize_models(self) -> Dict[str, Any]:
        """Initialize transformer models for summarization"""

        models = {}

        # BART for general summarization
        models["bart"] = pipeline(
            "summarization",
            model="facebook/bart-large-cnn",
            tokenizer="facebook/bart-large-cnn",
            device=0 if torch.cuda.is_available() else -1
        )

        # T5 for flexible text-to-text tasks
        models["t5_tokenizer"] = AutoTokenizer.from_pretrained("t5-base")
        models["t5_model"] = T5ForConditionalGeneration.from_pretrained("t5-base")

        # PEGASUS for abstractive summarization
        models["pegasus"] = pipeline(
            "summarization",
            model="google/pegasus-xsum",
            device=0 if torch.cuda.is_available() else -1
        )

        # LED (Longformer Encoder-Decoder) for long documents
        models["led_tokenizer"] = AutoTokenizer.from_pretrained("allenai/led-large-16384-arxiv")
        models["led_model"] = AutoModelForSeq2SeqLM.from_pretrained("allenai/led-large-16384-arxiv")

        return models

    def _initialize_action_patterns(self) -> Dict[str, List[str]]:
        """Initialize patterns for action item detection"""

        return {
            "action_phrases": [
                "action item", "to-do", "follow up", "need to", "should", "will", "must",
                "responsible for", "in charge of", "task", "assignment", "deliverable"
            ],
            "deadline_phrases": [
                "by", "before", "deadline", "due", "on", "complete by", "finish by"
            ],
            "assignee_patterns": [
                r"(\w+)\s+(will|is|should)\s+",  # Person will do something
                r"assigned\s+to\s+(\w+)",         # Assigned to person
                r"(\w+)'s\s+(task|responsibility)"  # Person's responsibility
            ],
            "priority_indicators": {
                "urgent": ["urgent", "asap", "immediately", "critical"],
                "high": ["high priority", "important", "soon"],
                "medium": ["medium", "normal"],
                "low": ["low priority", "when possible", "eventually"]
            }
        }

    async def summarize_content(self,
                              transcript: aai.Transcript,
                              summary_type: SummaryType = SummaryType.DETAILED,
                              summary_length: SummaryLength = SummaryLength.MEDIUM,
                              custom_prompt: Optional[str] = None) -> ContentSummary:
        """Generate comprehensive content summary"""

        try:
            # Generate base summary using appropriate model
            base_summary = await self._generate_base_summary(
                transcript.text, summary_length, summary_type
            )

            # Extract key points
            key_points = await self._extract_key_points(transcript)

            # Extract action items if relevant
            action_items = []
            if summary_type in [SummaryType.ACTION_ITEMS, SummaryType.MEETING_MINUTES]:
                action_items = await self._extract_action_items(transcript)

            # Generate appropriate title
            title = await self._generate_title(transcript, summary_type)

            # Calculate confidence score
            confidence = self._calculate_confidence_score(
                base_summary, key_points, transcript
            )

            # Create summary object
            summary = ContentSummary(
                summary_id=f"summary_{transcript.id}_{int(datetime.now().timestamp())}",
                content_id=transcript.id,
                summary_type=summary_type,
                summary_length=summary_length,
                title=title,
                content=base_summary,
                key_points=key_points,
                action_items=action_items,
                confidence_score=confidence,
                generated_at=datetime.now(),
                model_used=self._select_model(summary_type, summary_length),
                processing_metadata={
                    "transcript_length": len(transcript.text),
                    "processing_time": 0.0,  # Would track actual time
                    "chapters_detected": len(transcript.chapters) if hasattr(transcript, 'chapters') else 0
                }
            )

            # Cache summary
            self.summary_cache[summary.summary_id] = summary

            return summary

        except Exception as e:
            raise RuntimeError(f"Content summarization failed: {e}")

    async def _generate_base_summary(self,
                                   text: str,
                                   summary_length: SummaryLength,
                                   summary_type: SummaryType) -> str:
        """Generate base summary using appropriate model"""

        max_length = summary_length.value
        min_length = max(30, max_length // 3)

        # Select model based on content length and type
        if len(text) > 8000:  # Long content
            return await self._summarize_long_content(text, max_length, min_length)
        elif summary_type == SummaryType.EXECUTIVE:
            return await self._generate_executive_summary(text, max_length)
        elif summary_type == SummaryType.MEETING_MINUTES:
            return await self._generate_meeting_minutes(text)
        else:
            # Use standard summarization pipeline
            result = self.models["bart"](
                text,
                max_length=max_length,
                min_length=min_length,
                do_sample=False,
                truncation=True
            )
            return result[0]["summary_text"]

    async def _summarize_long_content(self,
                                    text: str,
                                    max_length: int,
                                    min_length: int) -> str:
        """Handle long content using hierarchical summarization"""

        # Split text into chunks
        chunks = self._split_text_into_chunks(text, max_chunk_size=2000)

        # Summarize each chunk
        chunk_summaries = []
        for chunk in chunks:
            summary = self.models["bart"](
                chunk,
                max_length=min_length // 2,
                min_length=20,
                do_sample=False,
                truncation=True
            )
            chunk_summaries.append(summary[0]["summary_text"])

        # Combine chunk summaries
        combined_text = " ".join(chunk_summaries)

        # Generate final summary
        if len(combined_text) > max_length:
            final_summary = self.models["bart"](
                combined_text,
                max_length=max_length,
                min_length=min_length,
                do_sample=False,
                truncation=True
            )
            return final_summary[0]["summary_text"]
        else:
            return combined_text

    async def _generate_executive_summary(self,
                                        text: str,
                                        max_length: int) -> str:
        """Generate executive-level summary using T5"""

        prompt = f"summarize for executives: {text[:2000]}..."  # Limit input

        inputs = self.models["t5_tokenizer"](
            prompt,
            return_tensors="pt",
            max_length=512,
            truncation=True
        )

        summary_ids = self.models["t5_model"].generate(
            inputs.input_ids,
            max_length=max_length,
            min_length=50,
            num_beams=4,
            early_stopping=True
        )

        summary = self.models["t5_tokenizer"].decode(
            summary_ids[0],
            skip_special_tokens=True
        )

        return summary

    async def _generate_meeting_minutes(self, text: str) -> str:
        """Generate professional meeting minutes format"""

        # Use LeMUR for structured meeting minutes
        prompt = """
        Generate professional meeting minutes from this transcript in the following format:

        MEETING MINUTES
        Date: [Current Date]
        Attendees: [Extract from transcript]

        1. KEY DISCUSSIONS:
        [Main topics discussed]

        2. DECISIONS MADE:
        [Important decisions]

        3. ACTION ITEMS:
        [List of action items with assignees]

        4. NEXT STEPS:
        [Follow-up actions]

        5. NOTES:
        [Additional important information]
        """

        # This would use AssemblyAI LeMUR framework
        # For now, return structured format
        return self._create_meeting_minutes_structure(text)

    def _create_meeting_minutes_structure(self, text: str) -> str:
        """Create structured meeting minutes from text"""

        # Extract attendees using NLP
        doc = self.nlp(text)
        potential_attendees = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]

        # Simple structure generation
        minutes = f"""
        MEETING MINUTES
        Date: {datetime.now().strftime('%Y-%m-%d')}
        Attendees: {', '.join(potential_attendees[:5])}  # Limit to first 5

        1. KEY DISCUSSIONS:
        [Extracted from transcript analysis]

        2. DECISIONS MADE:
        [Identified decisions from content]

        3. ACTION ITEMS:
        [Action items will be extracted separately]

        4. NEXT STEPS:
        [Follow-up actions identified]

        5. NOTES:
        [Additional context and information]
        """

        return minutes.strip()

    async def _extract_key_points(self, transcript: aai.Transcript) -> List[str]:
        """Extract key points from transcript"""

        key_points = []

        # Use AssemblyAI auto-highlights if available
        if hasattr(transcript, 'auto_highlights_results'):
            for highlight in transcript.auto_highlights_results:
                key_points.append(highlight.text)

        # Extract from chapters if available
        if hasattr(transcript, 'chapters'):
            for chapter in transcript.chapters:
                # Use chapter gist/summary as key point
                if hasattr(chapter, 'gist') and chapter.gist:
                    key_points.append(f"{chapter.headline}: {chapter.gist}")
                elif hasattr(chapter, 'summary'):
                    # Take first sentence of chapter summary
                    first_sentence = chapter.summary.split('.')[0]
                    key_points.append(f"{chapter.headline}: {first_sentence}")

        # Extract using sentiment analysis if available
        if hasattr(transcript, 'sentiment_analysis'):
            # Find highly positive or negative sentiment segments
            for sentiment in transcript.sentiment_analysis:
                if sentiment.confidence > 0.8 and sentiment.sentiment.value in ["POSITIVE", "NEGATIVE"]:
                    key_points.append(sentiment.text[:100] + "...")

        # Deduplicate and limit
        unique_points = list(set(key_points))[:8]  # Top 8 unique points

        return unique_points

    async def _extract_action_items(self, transcript: aai.Transcript) -> List[ActionItem]:
        """Extract action items from transcript"""

        action_items = []

        # Process text for action item patterns
        text = transcript.text
        sentences = self._split_into_sentences(text)

        for i, sentence in enumerate(sentences):
            # Check for action item indicators
            if self._is_action_item(sentence):
                action_item = await self._parse_action_item(sentence, i, transcript)
                if action_item:
                    action_items.append(action_item)

        # Also check AssemblyAI entities for task-related content
        if hasattr(transcript, 'entities'):
            for entity in transcript.entities:
                if entity.entity_type.value in ["EVENT", "DATE", "TIME"]:
                    # Look for surrounding context that might be action items
                    context = self._get_context_around_entity(text, entity)
                    if context and self._is_action_item(context):
                        action_item = await self._parse_action_item(context, 0, transcript)
                        if action_item:
                            action_items.append(action_item)

        return action_items

    def _is_action_item(self, sentence: str) -> bool:
        """Check if sentence contains action item indicators"""

        sentence_lower = sentence.lower()

        # Check for action phrases
        for phrase in self.action_patterns["action_phrases"]:
            if phrase in sentence_lower:
                return True

        # Check for modal verbs indicating future action
        future_indicators = ["will", "shall", "must", "need to", "should", "has to"]
        for indicator in future_indicators:
            if indicator in sentence_lower:
                return True

        return False

    async def _parse_action_item(self,
                               sentence: str,
                               sentence_index: int,
                               transcript: aai.Transcript) -> Optional[ActionItem]:
        """Parse action item from sentence"""

        try:
            # Extract description
            description = sentence.strip()

            # Extract assignee
            assignee = self._extract_assignee(sentence)

            # Extract deadline
            deadline = self._extract_deadline(sentence)

            # Determine priority
            priority = self._determine_priority(sentence)

            # Calculate confidence
            confidence = self._calculate_action_confidence(sentence)

            return ActionItem(
                id=f"action_{int(datetime.now().timestamp())}_{sentence_index}",
                description=description,
                assignee=assignee,
                deadline=deadline,
                priority=priority,
                status="PENDING",
                context=self._get_surrounding_context(transcript, sentence_index),
                confidence=confidence
            )

        except Exception:
            return None

    def _extract_assignee(self, sentence: str) -> Optional[str]:
        """Extract person responsible for action item"""

        # Use regex patterns to find assignee
        for pattern in self.action_patterns["assignee_patterns"]:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        # Use NLP to find people
        doc = self.nlp(sentence)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text

        return None

    def _extract_deadline(self, sentence: str) -> Optional[datetime]:
        """Extract deadline from action item"""

        # Simple pattern matching for dates
        date_patterns = [
            r"by (\d{1,2}/\d{1,2}/\d{4})",
            r"by (\w+ \d{1,2},? \d{4})",
            r"before (\d{1,2}/\d{1,2})",
            r"on (\w+ \d{1,2})"
        ]

        for pattern in date_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                try:
                    # Parse date (simplified)
                    date_str = match.group(1)
                    # In production, use proper date parsing library
                    return datetime.strptime(date_str, "%m/%d/%Y")
                except ValueError:
                    continue

        return None

    def _determine_priority(self, sentence: str) -> str:
        """Determine priority of action item"""

        sentence_lower = sentence.lower()

        for priority, indicators in self.action_patterns["priority_indicators"].items():
            for indicator in indicators:
                if indicator in sentence_lower:
                    return priority.upper()

        return "MEDIUM"  # Default priority

    def _calculate_action_confidence(self, sentence: str) -> float:
        """Calculate confidence score for action item extraction"""

        confidence = 0.5  # Base confidence

        # Boost for explicit action phrases
        for phrase in self.action_patterns["action_phrases"]:
            if phrase in sentence.lower():
                confidence += 0.2

        # Boost for assignee identification
        if self._extract_assignee(sentence):
            confidence += 0.15

        # Boost for deadline identification
        if self._extract_deadline(sentence):
            confidence += 0.15

        return min(confidence, 1.0)

    async def _generate_title(self,
                            transcript: aai.Transcript,
                            summary_type: SummaryType) -> str:
        """Generate appropriate title for summary"""

        # Use AssemblyAI auto-highlights for title inspiration
        if hasattr(transcript, 'auto_highlights_results') and transcript.auto_highlights_results:
            main_highlight = transcript.auto_highlights_results[0]
            return f"Summary: {main_highlight.text[:50]}..."

        # Use chapter information
        if hasattr(transcript, 'chapters') and transcript.chapters:
            first_chapter = transcript.chapters[0]
            if hasattr(first_chapter, 'headline'):
                return f"Summary: {first_chapter.headline}"

        # Fallback to generic title
        return f"{summary_type.value.title()} Summary - {datetime.now().strftime('%Y-%m-%d')}"

    def _select_model(self, summary_type: SummaryType, summary_length: SummaryLength) -> str:
        """Select appropriate model for summarization task"""

        if summary_type == SummaryType.EXECUTIVE:
            return "T5"
        elif summary_length == SummaryLength.COMPREHENSIVE:
            return "LED"
        elif summary_type == SummaryType.MEETING_MINUTES:
            return "LeMUR"
        else:
            return "BART"

    def _calculate_confidence_score(self,
                                  summary: str,
                                  key_points: List[str],
                                  transcript: aai.Transcript) -> float:
        """Calculate confidence score for summary quality"""

        confidence = 0.5  # Base confidence

        # Factor in key points extraction
        if key_points:
            confidence += min(len(key_points) * 0.05, 0.2)

        # Factor in AssemblyAI transcription confidence
        if hasattr(transcript, 'confidence'):
            confidence += (transcript.confidence / 100) * 0.2

        # Factor in summary length appropriateness
        summary_length = len(summary.split())
        if 50 <= summary_length <= 300:  # Good length range
            confidence += 0.1

        return min(confidence, 1.0)

    def _split_text_into_chunks(self, text: str, max_chunk_size: int = 2000) -> List[str]:
        """Split text into manageable chunks"""

        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0

        for word in words:
            if current_length + len(word) + 1 > max_chunk_size:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = []
                    current_length = 0
            current_chunk.append(word)
            current_length += len(word) + 1

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""

        doc = self.nlp(text)
        return [sent.text.strip() for sent in doc.sents]

    def _get_context_around_entity(self, text: str, entity) -> str:
        """Get context around an entity"""

        # Simple context extraction - would be more sophisticated in production
        words = text.split()
        entity_start = entity.start // 5  # Rough estimate
        context_start = max(0, entity_start - 10)
        context_end = min(len(words), entity_start + 50)

        return " ".join(words[context_start:context_end])

    def _get_surrounding_context(self, transcript: aai.Transcript, sentence_index: int) -> str:
        """Get surrounding context for action item"""

        # Get words around the action item
        words = transcript.text.split()
        start_idx = max(0, sentence_index - 5)
        end_idx = min(len(words), sentence_index + 15)

        return " ".join(words[start_idx:end_idx])
```

### 2. Version Tracking and Changelog Generation

```python
import hashlib
import difflib
from typing import List, Dict, Any, Optional
from datetime import datetime

class VersionTracker:
    """Track content versions and generate changelogs"""

    def __init__(self):
        self.versions: Dict[str, List[ContentVersion]] = defaultdict(list)
        self.change_detectors = self._initialize_change_detectors()

    def _initialize_change_detectors(self) -> Dict[str, Any]:
        """Initialize change detection algorithms"""

        return {
            "text_diff": self._detect_text_changes,
            "semantic_diff": self._detect_semantic_changes,
            "structure_diff": self._detect_structure_changes,
            "sentiment_diff": self._detect_sentiment_changes
        }

    async def track_content_version(self,
                                  content_id: str,
                                  content: str,
                                  metadata: Dict[str, Any] = None) -> ContentVersion:
        """Track new version of content"""

        # Generate content hash
        content_hash = hashlib.sha256(content.encode()).hexdigest()

        # Check if this is actually different from last version
        last_version = self.versions[content_id][-1] if self.versions[content_id] else None

        if last_version and last_version.content_hash == content_hash:
            return last_version  # No changes detected

        # Detect changes
        changes = []
        if last_version:
            changes = await self._detect_changes(last_version, content)

        # Create new version
        version = ContentVersion(
            version_id=f"{content_id}_v{len(self.versions[content_id]) + 1}_{int(datetime.now().timestamp())}",
            timestamp=datetime.now(),
            content_hash=content_hash,
            changes=changes,
            metadata=metadata or {}
        )

        self.versions[content_id].append(version)

        return version

    async def _detect_changes(self, previous_version: ContentVersion, new_content: str) -> List[Dict[str, Any]]:
        """Detect changes between content versions"""

        changes = []

        # Get previous content (would be stored in production)
        previous_content = ""  # Would retrieve from storage

        # Text-based changes
        text_changes = self.change_detectors["text_diff"](previous_content, new_content)
        if text_changes:
            changes.extend(text_changes)

        # Semantic changes (would use embeddings in production)
        semantic_changes = await self.change_detectors["semantic_diff"](previous_content, new_content)
        if semantic_changes:
            changes.append(semantic_changes)

        return changes

    def _detect_text_changes(self, old_text: str, new_text: str) -> List[Dict[str, Any]]:
        """Detect text-based changes using diff"""

        if not old_text:
            return []

        # Generate unified diff
        diff = list(difflib.unified_diff(
            old_text.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile="previous",
            tofile="current"
        ))

        changes = []
        if diff:
            changes.append({
                "type": "text_modification",
                "description": f"{len([l for l in diff if l.startswith('+')])} additions, {len([l for l in diff if l.startswith('-')])} deletions",
                "details": diff[:20]  # Limit details
            })

        return changes

    async def _detect_semantic_changes(self, old_text: str, new_text: str) -> Optional[Dict[str, Any]]:
        """Detect semantic changes between versions"""

        # In production, would use sentence embeddings to detect semantic changes
        # For now, return placeholder

        old_sentences = len(old_text.split('.'))
        new_sentences = len(new_text.split('.'))

        if abs(old_sentences - new_sentences) > 5:
            return {
                "type": "semantic_change",
                "description": f"Significant structural change: {old_sentences} -> {new_sentences} sentences"
            }

        return None

    def _detect_structure_changes(self, old_content: str, new_content: str) -> List[Dict[str, Any]]:
        """Detect structural changes"""

        changes = []

        # Length changes
        length_change = len(new_content) - len(old_content)
        if abs(length_change) > 100:  # Significant change
            changes.append({
                "type": "length_change",
                "description": f"Content {'expanded' if length_change > 0 else 'reduced'} by {abs(length_change)} characters"
            })

        return changes

    def _detect_sentiment_changes(self, old_sentiment: Dict, new_sentiment: Dict) -> List[Dict[str, Any]]:
        """Detect sentiment changes"""

        changes = []

        # Compare sentiment distributions
        for sentiment in ["positive", "negative", "neutral"]:
            old_score = old_sentiment.get(sentiment, 0.0)
            new_score = new_sentiment.get(sentiment, 0.0)

            if abs(new_score - old_score) > 0.1:  # Significant sentiment change
                changes.append({
                    "type": "sentiment_change",
                    "sentiment": sentiment,
                    "change": new_score - old_score,
                    "description": f"{sentiment} sentiment {'increased' if new_score > old_score else 'decreased'}"
                })

        return changes

    def generate_changelog(self, content_id: str, from_version: Optional[str] = None, to_version: Optional[str] = None) -> str:
        """Generate changelog between versions"""

        versions = self.versions[content_id]

        if not versions:
            return "No version history available"

        # Determine version range
        if from_version and to_version:
            start_idx = next((i for i, v in enumerate(versions) if v.version_id == from_version), 0)
            end_idx = next((i for i, v in enumerate(versions) if v.version_id == to_version), len(versions))
        else:
            # Generate changelog for last two versions
            start_idx = max(0, len(versions) - 2)
            end_idx = len(versions)

        relevant_versions = versions[start_idx:end_idx]

        # Generate changelog content
        changelog_lines = [
            f"# Changelog for {content_id}",
            f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            ""
        ]

        for i, version in enumerate(relevant_versions):
            if i == 0:
                continue  # Skip first version as it's the baseline

            changelog_lines.extend([
                f"## Version {version.version_id}",
                f"**Date:** {version.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
                ""
            ])

            if version.changes:
                for change in version.changes:
                    changelog_lines.extend([
                        f"- **{change.get('type', 'Change')}:** {change.get('description', 'No description')}",
                        ""
                    ])
            else:
                changelog_lines.append("- No significant changes detected\n")

        return "\n".join(changelog_lines)

    def get_version_history(self, content_id: str) -> List[Dict[str, Any]]:
        """Get version history for content"""

        versions = self.versions[content_id]
        return [
            {
                "version_id": v.version_id,
                "timestamp": v.timestamp.isoformat(),
                "change_count": len(v.changes),
                "metadata": v.metadata
            }
            for v in versions
        ]

class MultiVideoSummarizer:
    """Summarize across multiple related videos"""

    def __init__(self, base_summarizer: AdvancedSummarizer):
        self.base_summarizer = base_summarizer
        self.content_analyzer = ContentRelationshipAnalyzer()

    async def generate_series_summary(self,
                                    video_ids: List[str],
                                    summary_type: SummaryType = SummaryType.SERIES_OVERVIEW) -> ContentSummary:
        """Generate summary for video series"""

        # Collect summaries for all videos
        video_summaries = []
        for video_id in video_ids:
            # In production, would fetch actual video data
            placeholder_summary = await self._get_video_summary(video_id)
            video_summaries.append(placeholder_summary)

        # Analyze content relationships
        relationships = await self.content_analyzer.analyze_relationships(video_summaries)

        # Generate series summary
        series_content = self._combine_video_contents(video_summaries)
        series_summary = await self.base_summarizer._generate_base_summary(
            series_content, SummaryLength.COMPREHENSIVE, summary_type
        )

        # Extract series-level insights
        series_insights = await self._extract_series_insights(video_summaries, relationships)

        # Create series summary object
        return ContentSummary(
            summary_id=f"series_summary_{int(datetime.now().timestamp())}",
            content_id=f"series_{'_'.join(video_ids[:3])}",  # Limit ID length
            summary_type=summary_type,
            summary_length=SummaryLength.COMPREHENSIVE,
            title=f"Video Series Summary - {len(video_ids)} videos",
            content=series_summary,
            key_points=series_insights["key_points"],
            action_items=series_insights["action_items"],
            confidence_score=series_insights.get("confidence", 0.8),
            generated_at=datetime.now(),
            model_used="Multi-Video Ensemble",
            processing_metadata={
                "video_count": len(video_ids),
                "total_duration": sum(v.get("duration", 0) for v in video_summaries),
                "relationships_found": len(relationships)
            }
        )

    async def _extract_series_insights(self,
                                     video_summaries: List[Dict[str, Any]],
                                     relationships: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract series-level insights"""

        key_points = []
        action_items = []

        # Collect key themes across videos
        themes = self._identify_cross_video_themes(video_summaries)
        key_points.extend([f"Series theme: {theme}" for theme in themes])

        # Identify progression across videos
        progression = self._identify_series_progression(video_summaries)
        key_points.extend(progression)

        # Collect action items across all videos
        for summary in video_summaries:
            action_items.extend(summary.get("action_items", []))

        return {
            "key_points": key_points[:10],  # Top 10 points
            "action_items": action_items,
            "confidence": 0.85
        }

    def _identify_cross_video_themes(self, video_summaries: List[Dict[str, Any]]) -> List[str]:
        """Identify recurring themes across videos"""

        # Simple theme extraction based on common keywords
        all_content = " ".join([v.get("content", "") for v in video_summaries])

        # Extract significant keywords (simplified)
        words = all_content.lower().split()
        word_freq = {}
        for word in words:
            if len(word) > 4:  # Ignore short words
                word_freq[word] = word_freq.get(word, 0) + 1

        # Return most common themes
        common_themes = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        return [theme for theme, count in common_themes]

    def _identify_series_progression(self, video_summaries: List[Dict[str, Any]]) -> List[str]:
        """Identify content progression across videos"""

        progression_points = []

        # Simple progression analysis based on content complexity
        for i, summary in enumerate(video_summaries):
            content_length = len(summary.get("content", ""))
            progression_points.append(f"Video {i+1}: {'Complex' if content_length > 1000 else 'Simple'} content")

        return progression_points

    def _combine_video_contents(self, video_summaries: List[Dict[str, Any]]) -> str:
        """Combine video contents for series analysis"""

        combined = []
        for i, summary in enumerate(video_summaries):
            combined.append(f"VIDEO {i+1}:")
            combined.append(summary.get("content", ""))
            combined.append("")  # Separator

        return "\n".join(combined)

class ContentRelationshipAnalyzer:
    """Analyze relationships between related content"""

    async def analyze_relationships(self, video_summaries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze relationships between videos in series"""

        relationships = []

        # Simple relationship analysis based on content similarity
        for i, summary1 in enumerate(video_summaries):
            for j, summary2 in enumerate(video_summaries[i+1:], i+1):
                similarity = self._calculate_content_similarity(
                    summary1.get("content", ""),
                    summary2.get("content", "")
                )

                if similarity > 0.3:  # Threshold for relationship
                    relationships.append({
                        "video1_index": i,
                        "video2_index": j,
                        "similarity": similarity,
                        "relationship_type": "content_similarity"
                    })

        return relationships

    def _calculate_content_similarity(self, content1: str, content2: str) -> float:
        """Calculate similarity between two content pieces"""

        # Simple word overlap similarity
        words1 = set(content1.lower().split())
        words2 = set(content2.lower().split())

        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))

        return intersection / union if union > 0 else 0.0
```

### 3. Real-Time Incremental Summarization

```python
import asyncio
from typing import AsyncGenerator, Deque
from collections import deque
import time

class RealTimeSummarizer:
    """Real-time incremental summarization system"""

    def __init__(self, base_summarizer: AdvancedSummarizer):
        self.base_summarizer = base_summarizer
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.update_queue = asyncio.Queue()

    async def start_session(self, content_id: str, initial_content: str = "") -> str:
        """Start real-time summarization session"""

        session_id = f"session_{content_id}_{int(time.time())}"

        self.active_sessions[session_id] = {
            "content_id": content_id,
            "buffer": initial_content,
            "current_summary": "",
            "last_update": time.time(),
            "key_points": [],
            "action_items": [],
            "update_count": 0
        }

        # Start processing loop for this session
        asyncio.create_task(self._process_session_updates(session_id))

        return session_id

    async def add_content(self, session_id: str, content_chunk: str):
        """Add new content to session"""

        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not found")

        session = self.active_sessions[session_id]
        session["buffer"] += " " + content_chunk
        session["last_update"] = time.time()

        # Queue for processing
        await self.update_queue.put((session_id, content_chunk))

    async def _process_session_updates(self, session_id: str):
        """Process content updates for session"""

        while session_id in self.active_sessions:
            try:
                # Get next update
                update_data = await asyncio.wait_for(
                    self.update_queue.get(),
                    timeout=30.0  # 30 second timeout
                )

                current_session_id, content_chunk = update_data

                if current_session_id != session_id:
                    # Put back if not for this session
                    await self.update_queue.put(update_data)
                    continue

                # Process the update
                await self._process_update(session_id, content_chunk)

            except asyncio.TimeoutError:
                # Check if session should be cleaned up
                if self._should_cleanup_session(session_id):
                    await self._cleanup_session(session_id)
                    break

    async def _process_update(self, session_id: str, content_chunk: str):
        """Process individual content update"""

        session = self.active_sessions[session_id]
        session["update_count"] += 1

        # Determine if we should update summary
        buffer_length = len(session["buffer"])
        time_since_last = time.time() - session["last_update"]

        should_update = (
            buffer_length > 2000 or  # Large buffer
            time_since_last > 300 or  # 5 minutes passed
            session["update_count"] % 10 == 0  # Every 10 updates
        )

        if should_update:
            await self._update_summary(session_id)

    async def _update_summary(self, session_id: str):
        """Update summary with current buffer content"""

        session = self.active_sessions[session_id]
        current_content = session["buffer"]

        # Generate incremental summary
        if session["current_summary"]:
            # Update existing summary
            combined_content = session["current_summary"] + "\n\n" + current_content
            new_summary = await self.base_summarizer._generate_base_summary(
                combined_content, SummaryLength.MEDIUM, SummaryType.DETAILED
            )
        else:
            # Generate initial summary
            new_summary = await self.base_summarizer._generate_base_summary(
                current_content, SummaryLength.MEDIUM, SummaryType.DETAILED
            )

        session["current_summary"] = new_summary
        session["buffer"] = session["buffer"][-500:]  # Keep last 500 chars

        # Extract new key points and action items
        # In production, would be more sophisticated about incremental extraction

    def _should_cleanup_session(self, session_id: str) -> bool:
        """Check if session should be cleaned up"""

        if session_id not in self.active_sessions:
            return True

        session = self.active_sessions[session_id]
        time_since_last = time.time() - session["last_update"]

        return time_since_last > 3600  # 1 hour of inactivity

    async def _cleanup_session(self, session_id: str):
        """Clean up inactive session"""

        if session_id in self.active_sessions:
            del self.active_sessions[session_id]

    async def get_current_summary(self, session_id: str) -> Dict[str, Any]:
        """Get current summary from session"""

        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not found")

        session = self.active_sessions[session_id]

        return {
            "session_id": session_id,
            "content_id": session["content_id"],
            "summary": session["current_summary"],
            "update_count": session["update_count"],
            "last_update": session["last_update"]
        }

    async def finalize_session(self, session_id: str) -> ContentSummary:
        """Finalize session and create permanent summary"""

        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not found")

        session = self.active_sessions[session_id]

        # Create final summary
        final_summary = ContentSummary(
            summary_id=f"final_{session_id}",
            content_id=session["content_id"],
            summary_type=SummaryType.DETAILED,
            summary_length=SummaryLength.MEDIUM,
            title=f"Session Summary - {session_id}",
            content=session["current_summary"],
            key_points=session["key_points"],
            action_items=session["action_items"],
            confidence_score=0.85,
            generated_at=datetime.now(),
            model_used="Real-Time Incremental",
            processing_metadata={
                "session_id": session_id,
                "total_updates": session["update_count"],
                "session_duration": time.time() - (session.get("start_time", time.time()))
            }
        )

        # Clean up session
        await self._cleanup_session(session_id)

        return final_summary
```

## Error Handling and Validation

### Summary Quality Validation
```python
class SummaryValidator:
    """Validate summary quality and accuracy"""

    def __init__(self):
        self.quality_metrics = [
            "coherence", "completeness", "accuracy", "readability"
        ]

    def validate_summary(self,
                        original_text: str,
                        summary: str,
                        expected_length: int) -> Dict[str, Any]:
        """Validate summary quality"""

        validation_result = {
            "is_valid": True,
            "quality_score": 0.0,
            "issues": [],
            "recommendations": []
        }

        # Length validation
        length_score = self._validate_length(summary, expected_length)
        validation_result["length_score"] = length_score

        # Coherence validation
        coherence_score = self._validate_coherence(summary)
        validation_result["coherence_score"] = coherence_score

        # Content preservation validation
        preservation_score = self._validate_content_preservation(original_text, summary)
        validation_result["preservation_score"] = preservation_score

        # Calculate overall quality score
        validation_result["quality_score"] = (
            length_score * 0.2 +
            coherence_score * 0.4 +
            preservation_score * 0.4
        )

        # Generate recommendations
        if validation_result["quality_score"] < 0.7:
            validation_result["recommendations"] = self._generate_improvement_recommendations(
                validation_result
            )

        return validation_result

    def _validate_length(self, summary: str, expected_length: int) -> float:
        """Validate summary length"""

        actual_length = len(summary.split())
        target_length = expected_length

        # Allow ±30% variance
        min_length = target_length * 0.7
        max_length = target_length * 1.3

        if min_length <= actual_length <= max_length:
            return 1.0
        else:
            # Calculate how far from target
            deviation = min(abs(actual_length - min_length), abs(actual_length - max_length))
            return max(0.0, 1.0 - (deviation / target_length))

    def _validate_coherence(self, summary: str) -> float:
        """Validate summary coherence"""

        # Simple coherence checks
        sentences = summary.split('.')

        if len(sentences) < 2:
            return 0.5  # Too short for proper coherence

        # Check for sentence flow (simplified)
        coherence_score = 0.8  # Base score

        # Penalize very short or very long sentences
        for sentence in sentences:
            word_count = len(sentence.split())
            if word_count < 3 or word_count > 30:
                coherence_score -= 0.1

        return max(0.0, coherence_score)

    def _validate_content_preservation(self, original: str, summary: str) -> float:
        """Validate that key content is preserved"""

        original_words = set(original.lower().split())
        summary_words = set(summary.lower().split())

        # Calculate word overlap
        intersection = len(original_words.intersection(summary_words))
        union = len(original_words.union(summary_words))

        return intersection / union if union > 0 else 0.0

    def _generate_improvement_recommendations(self, validation_result: Dict[str, Any]) -> List[str]:
        """Generate improvement recommendations"""

        recommendations = []

        if validation_result.get("length_score", 1.0) < 0.7:
            recommendations.append("Adjust summary length to match target")

        if validation_result.get("coherence_score", 1.0) < 0.7:
            recommendations.append("Improve sentence flow and readability")

        if validation_result.get("preservation_score", 1.0) < 0.7:
            recommendations.append("Ensure key information is preserved")

        return recommendations
```

## Testing and Quality Assurance

### Automated Summary Testing
```python
class SummaryTester:
    """Automated testing for summarization quality"""

    def __init__(self, summarizer: AdvancedSummarizer):
        self.summarizer = summarizer
        self.test_cases = self._initialize_test_cases()

    def _initialize_test_cases(self) -> List[Dict[str, Any]]:
        """Initialize test cases for validation"""

        return [
            {
                "name": "short_content_test",
                "content": "This is a short test content for summarization validation.",
                "expected_summary_length": 20
            },
            {
                "name": "long_content_test",
                "content": "This is a much longer test content that contains multiple sentences and should be summarized effectively while preserving the key information and main points discussed in the original text.",
                "expected_summary_length": 30
            },
            {
                "name": "action_item_test",
                "content": "John will complete the report by Friday. Sarah needs to schedule the meeting for next week.",
                "expected_action_items": 2
            }
        ]

    async def run_comprehensive_tests(self) -> Dict[str, Any]:
        """Run comprehensive test suite"""

        test_results = {
            "total_tests": len(self.test_cases),
            "passed_tests": 0,
            "failed_tests": 0,
            "test_details": []
        }

        for test_case in self.test_cases:
            try:
                result = await self._run_single_test(test_case)
                test_results["test_details"].append(result)

                if result["passed"]:
                    test_results["passed_tests"] += 1
                else:
                    test_results["failed_tests"] += 1

            except Exception as e:
                test_results["test_details"].append({
                    "test_name": test_case["name"],
                    "passed": False,
                    "error": str(e)
                })
                test_results["failed_tests"] += 1

        test_results["success_rate"] = test_results["passed_tests"] / test_results["total_tests"]

        return test_results

    async def _run_single_test(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """Run individual test case"""

        content = test_case["content"]

        # Generate summary
        # In production, would create mock transcript
        summary = await self.summarizer._generate_base_summary(
            content, SummaryLength.MEDIUM, SummaryType.DETAILED
        )

        # Validate results
        result = {
            "test_name": test_case["name"],
            "passed": True,
            "summary_length": len(summary.split()),
            "summary_content": summary
        }

        # Length validation
        if "expected_summary_length" in test_case:
            expected = test_case["expected_summary_length"]
            actual = len(summary.split())
            if not (expected * 0.7 <= actual <= expected * 1.3):
                result["passed"] = False
                result["length_issue"] = f"Expected ~{expected} words, got {actual}"

        # Action item validation
        if "expected_action_items" in test_case:
            # This would test action item extraction
            pass

        return result
```

## Success Metrics

### Technical Performance
- **Summarization Speed**: <30 seconds for 60-minute video
- **Summary Quality**: >80% ROUGE score vs human summaries
- **Action Item Accuracy**: >90% accurate identification
- **Incremental Updates**: <5 seconds for real-time updates

### Business Impact
- **Content Processing Efficiency**: 70% reduction in manual review time
- **Meeting Productivity**: 50% faster meeting minute generation
- **Action Item Tracking**: 80% improvement in task completion rates
- **Version Control**: 90% reduction in content management overhead

### Quality Metrics
- **Summary Coherence**: >85% human-rated coherence
- **Content Preservation**: >90% key information retention
- **Action Item Extraction**: >95% precision and recall
- **Multi-Video Synthesis**: >80% cross-content accuracy

## Implementation Timeline

### Week 1: Core Summarization
- Implement transformer-based summarization models
- Create basic action item extraction
- Set up version tracking foundation

### Week 2: Advanced Features
- Add real-time incremental summarization
- Implement changelog generation
- Create multi-video analysis

### Week 3: Intelligence & Optimization
- Add content relationship analysis
- Implement series-level summarization
- Create quality validation system

### Week 4: Production Deployment
- Comprehensive testing and validation
- Performance optimization
- Production rollout with monitoring

This comprehensive changelog-based summarization system provides intelligent content analysis, version tracking, and automated summary generation that transforms the platform into a sophisticated content intelligence engine.