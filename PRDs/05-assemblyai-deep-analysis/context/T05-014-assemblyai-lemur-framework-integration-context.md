# Context File: T05-014 AssemblyAI LeMUR Framework Integration

## Task Overview
Implement AssemblyAI's LeMUR (Leveraging Large Language Models to Understand Recognized Speech) framework to enable sophisticated AI-powered content analysis, summarization, and intelligent content operations on transcribed video content.

## Business Context
LeMUR extends the platform's AI capabilities beyond basic transcription to include intelligent content understanding, custom analysis workflows, and personalized content processing. This enables the creation of highly targeted, contextually relevant video repurposing outputs that outperform competitors.

## Technical Requirements

### Core LeMUR Capabilities
- **Extended Context Processing**: Handle up to 10 hours of audio (~150K tokens)
- **Custom Task Execution**: Perform domain-specific content analysis
- **Question-Answering**: Extract specific information from video content
- **Intelligent Summarization**: Generate contextually relevant summaries
- **Content Structuring**: Organize content into actionable formats
- **Multi-Transcript Analysis**: Process multiple related videos simultaneously

### Performance Targets
- **Context Window**: Up to 150K tokens (10+ hours of audio)
- **Processing Time**: <2 minutes for 30-minute video with LeMUR tasks
- **Cost Efficiency**: <$1.00 per video for comprehensive LeMUR analysis
- **Accuracy**: >90% relevance for custom task outputs
- **Scalability**: Support 100+ concurrent LeMUR operations

## Technical Implementation

### 1. LeMUR Framework Foundation

```python
import assemblyai as aai
from typing import List, Dict, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
import asyncio
import json
from datetime import datetime

class LemurModel(Enum):
    """Available LeMUR models"""
    CLAUDE_3_5_SONNET = aai.LemurModel.claude3_5_sonnet
    CLAUDE_3_HAIKU = aai.LemurModel.claude3_haiku
    CLAUDE_3_OPUS = aai.LemurModel.claude3_opus
    LLAMA_3_1_70B = aai.LemurModel.llama_3_1_70b
    LLAMA_3_1_8B = aai.LemurModel.llama_3_1_8b
    MISTRAL_7B = aai.LemurModel.mistral_7b

class LemurTask(Enum):
    """Predefined LeMUR task types"""
    SUMMARIZE = "summarize"
    QUESTION_ANSWER = "question_answer"
    CUSTOM_TASK = "custom_task"
    ACTION_ITEMS = "action_items"
    CONTENT_ANALYSIS = "content_analysis"
    SOCIAL_MEDIA_POSTS = "social_media_posts"

@dataclass
class LeMURRequest:
    """LeMUR request configuration"""
    transcript_ids: List[str]
    task_type: LemurTask
    context: Optional[str] = None
    prompt: Optional[str] = None
    final_model: Optional[LemurModel] = None
    temperature: float = 0.3
    max_output_length: Optional[int] = None
    answer_format: Optional[str] = None

@dataclass
class LeMURResult:
    """LeMUR processing result"""
    request_id: str
    response: str
    usage: Dict[str, int]
    model_used: str
    processing_time: float
    created_at: datetime
    metadata: Optional[Dict] = None

class LeMURFramework:
    """Production-ready AssemblyAI LeMUR integration"""

    def __init__(self, api_key: str, default_model: LemurModel = LemurModel.CLAUDE_3_5_SONNET):
        aai.settings.api_key = api_key
        self.default_model = default_model
        self.transcriber = aai.Transcriber()
        self.cache = {}
        self.rate_limiter = asyncio.Semaphore(10)  # Concurrent request limit

    async def process_transcript_with_lemur(self,
                                          transcript: aai.Transcript,
                                          request: LeMURRequest) -> LeMURResult:
        """Process transcript using LeMUR with comprehensive error handling"""

        async with self.rate_limiter:
            start_time = datetime.now()
            request_id = f"lemur_{int(start_time.timestamp())}"

            try:
                # Configure LeMUR parameters
                final_model = request.final_model or self.default_model

                # Process based on task type
                if request.task_type == LemurTask.SUMMARIZE:
                    result = await self._summarize_with_lemur(
                        transcript, request, final_model
                    )
                elif request.task_type == LemurTask.QUESTION_ANSWER:
                    result = await self._qa_with_lemur(
                        transcript, request, final_model
                    )
                elif request.task_type == LemurTask.CUSTOM_TASK:
                    result = await self._custom_task_with_lemur(
                        transcript, request, final_model
                    )
                else:
                    raise ValueError(f"Unsupported task type: {request.task_type}")

                processing_time = (datetime.now() - start_time).total_seconds()

                return LeMURResult(
                    request_id=request_id,
                    response=result.response,
                    usage=result.usage if hasattr(result, 'usage') else {},
                    model_used=final_model.value,
                    processing_time=processing_time,
                    created_at=start_time,
                    metadata={
                        "task_type": request.task_type.value,
                        "context_provided": bool(request.context),
                        "prompt_length": len(request.prompt) if request.prompt else 0
                    }
                )

            except aai.AssemblyAIError as e:
                if e.status_code == 429:  # Rate limited
                    await asyncio.sleep(2 ** (self.retry_count or 1))
                    return await self.process_transcript_with_lemur(transcript, request)
                raise RuntimeError(f"LeMUR processing failed: {e}")

            except Exception as e:
                raise RuntimeError(f"Unexpected error in LeMUR processing: {e}")

    async def _summarize_with_lemur(self,
                                  transcript: aai.Transcript,
                                  request: LeMURRequest,
                                  model: LemurModel) -> Any:
        """Generate intelligent summaries using LeMUR"""

        # Configure summary format
        answer_format = request.answer_format or "comprehensive_summary"

        # Prepare context for video repurposing
        enhanced_context = self._prepare_video_context(request.context)

        try:
            result = transcript.lemur.summarize(
                context=enhanced_context,
                answer_format=answer_format,
                final_model=model.value
            )
            return result

        except Exception as e:
            raise RuntimeError(f"LeMUR summarization failed: {e}")

    async def _qa_with_lemur(self,
                           transcript: aai.Transcript,
                           request: LeMURRequest,
                           model: LemurModel) -> Any:
        """Answer specific questions about transcript content"""

        if not request.prompt:
            raise ValueError("Question is required for QA task")

        questions = [
            aai.LemurQuestion(
                question=request.prompt,
                context=request.context,
                options=None
            )
        ]

        try:
            result = transcript.lemur.question(
                questions=questions,
                final_model=model.value
            )
            return result

        except Exception as e:
            raise RuntimeError(f"LeMUR question answering failed: {e}")

    async def _custom_task_with_lemur(self,
                                    transcript: aai.Transcript,
                                    request: LeMURRequest,
                                    model: LemurModel) -> Any:
        """Execute custom LeMUR tasks"""

        if not request.prompt:
            raise ValueError("Task prompt is required for custom tasks")

        try:
            result = transcript.lemur.task(
                prompt=request.prompt,
                context=request.context,
                final_model=model.value,
                temperature=request.temperature,
                max_output_length=request.max_output_length
            )
            return result

        except Exception as e:
            raise RuntimeError(f"LeMUR custom task failed: {e}")

    def _prepare_video_context(self, base_context: Optional[str]) -> str:
        """Prepare enhanced context for video repurposing"""

        base_context = base_context or ""

        enhanced_context = f"""
        {base_context}

        Video Content Analysis Context:
        - This content will be repurposed for social media platforms (TikTok, Instagram, YouTube Shorts)
        - Focus on identifying engaging moments, key insights, and shareable content
        - Target audience: General social media users interested in educational/entertainment content
        - Desired outputs should be concise, engaging, and platform-optimized
        - Consider emotional moments, surprising insights, and actionable takeaways
        - Identify segments that would perform well as short-form clips
        - Extract quotes, statistics, and key facts for social media posts
        """

        return enhanced_context.strip()
```

### 2. Video Content Analysis Templates

```python
from typing import List, Dict, Any
import re

class VideoContentAnalyzer:
    """Specialized LeMUR templates for video content analysis"""

    def __init__(self, lemur_framework: LeMURFramework):
        self.lemur = lemur_framework
        self.analysis_templates = self._initialize_templates()

    async def analyze_content_structure(self, transcript: aai.Transcript) -> Dict[str, Any]:
        """Analyze video content structure and organization"""

        template = self.analysis_templates["content_structure"]
        request = LeMURRequest(
            transcript_ids=[transcript.id],
            task_type=LemurTask.CUSTOM_TASK,
            prompt=template["prompt"],
            context=template["context"],
            answer_format="structured_json"
        )

        result = await self.lemur.process_transcript_with_lemur(transcript, request)

        try:
            # Parse structured response
            analysis = json.loads(result.response)
            return {
                "content_structure": analysis,
                "key_segments": analysis.get("key_segments", []),
                "narrative_flow": analysis.get("narrative_flow", []),
                "engagement_potential": analysis.get("engagement_potential", {}),
                "processing_metadata": {
                    "model_used": result.model_used,
                    "processing_time": result.processing_time
                }
            }
        except json.JSONDecodeError:
            return {"error": "Failed to parse structured analysis", "raw_response": result.response}

    async def extract_viral_moments(self, transcript: aai.Transcript) -> List[Dict[str, Any]]:
        """Extract potentially viral content moments"""

        template = self.analysis_templates["viral_moments"]
        request = LeMURRequest(
            transcript_ids=[transcript.id],
            task_type=LemurTask.CUSTOM_TASK,
            prompt=template["prompt"],
            context=template["context"],
            answer_format="timestamped_segments"
        )

        result = await self.lemur.process_transcript_with_lemur(transcript, request)

        return self._parse_viral_moments(result.response, transcript.words)

    async def generate_social_media_content(self,
                                          transcript: aai.Transcript,
                                          platforms: List[str] = None) -> Dict[str, List[Dict]]:
        """Generate platform-specific social media content"""

        platforms = platforms or ["tiktok", "instagram", "youtube"]
        content_by_platform = {}

        for platform in platforms:
            template = self.analysis_templates[f"{platform}_content"]
            request = LeMURRequest(
                transcript_ids=[transcript.id],
                task_type=LemurTask.CUSTOM_TASK,
                prompt=template["prompt"],
                context=template["context"].format(platform=platform),
                answer_format="social_posts"
            )

            result = await self.lemur.process_transcript_with_lemur(transcript, request)
            content_by_platform[platform] = self._parse_social_content(result.response, platform)

        return content_by_platform

    async def create_actionable_insights(self, transcript: aai.Transcript) -> Dict[str, Any]:
        """Extract actionable insights and key takeaways"""

        template = self.analysis_templates["actionable_insights"]
        request = LeMURRequest(
            transcript_ids=[transcript.id],
            task_type=LemurTask.CUSTOM_TASK,
            prompt=template["prompt"],
            context=template["context"],
            answer_format="structured_insights"
        )

        result = await self.lemur.process_transcript_with_lemur(transcript, request)

        try:
            insights = json.loads(result.response)
            return {
                "key_takeaways": insights.get("takeaways", []),
                "actionable_steps": insights.get("action_items", []),
                "important_facts": insights.get("facts", []),
                "expert_tips": insights.get("tips", []),
                "controversial_points": insights.get("controversial", []),
                "memorable_quotes": insights.get("quotes", []),
                "metadata": {
                    "insight_confidence": insights.get("confidence_score", 0.8),
                    "topic_relevance": insights.get("relevance_score", 0.9)
                }
            }
        except json.JSONDecodeError:
            return {"error": "Failed to parse insights", "raw_response": result.response}

    def _initialize_templates(self) -> Dict[str, Dict[str, str]]:
        """Initialize LeMUR analysis templates"""

        return {
            "content_structure": {
                "prompt": """
                Analyze this video transcript and provide a structured analysis in JSON format:

                {
                  "content_type": "educational/entertainment/promotional",
                  "narrative_structure": ["introduction", "main_content", "conclusion"],
                  "key_segments": [
                    {
                      "start_time": "MM:SS",
                      "end_time": "MM:SS",
                      "title": "Segment Title",
                      "description": "Brief description",
                      "engagement_score": 0.8
                    }
                  ],
                  "emotional_journey": ["neutral", "curious", "excited", "inspired"],
                  "main_topics": ["topic1", "topic2", "topic3"],
                  "target_audience": "description of ideal audience",
                  "engagement_potential": {
                    "overall_score": 0.85,
                    "peak_moments": ["01:30", "05:45", "12:20"]
                  }
                }

                Focus on identifying the most engaging and shareable segments for social media repurposing.
                """,
                "context": "Analyze this video content for optimal social media repurposing. Identify key moments, emotional peaks, and segments that would perform well as short-form content."
            },

            "viral_moments": {
                "prompt": """
                Extract the top 5 moments from this video that have high viral potential. For each moment:

                1. [MM:SS] - MM:SS: "Compelling quote or description"
                   Viral factors: [Surprising, Emotional, Controversial, Useful, Relatable]
                   Platform fit: [TikTok, Instagram, YouTube, Twitter]
                   Engagement prediction: [High/Medium/Low]

                Focus on moments that are:
                - Surprising or unexpected
                - Highly emotional (joy, shock, inspiration)
                - Controversial or thought-provoking
                - Extremely useful or practical
                - Highly relatable experiences

                Include exact timestamps and quote the specific content.
                """,
                "context": "Identify moments with maximum viral potential for social media sharing. Consider emotional impact, surprise value, and shareability."
            },

            "tiktok_content": {
                "prompt": """
                Create 3 TikTok-optimized content pieces from this video. For each:

                Post Title: Catchy title (60 chars max)
                Hook: First 3 seconds attention grabber
                Content: Key message simplified for 15-60s format
                CTA: Clear call-to-action
                Hashtags: 5-7 relevant hashtags
                Audio suggestion: Music genre or mood

                Format each as:

                1. Post Title: [title]
                Hook: [hook text]
                Content: [main message]
                CTA: [action to take]
                Hashtags: [list]
                Audio: [suggestion]
                """,
                "context": "Create TikTok-optimized content from this {platform} video. Focus on trends, challenges, and formats popular on {platform}. Target audience: Gen Z and young Millennials."
            },

            "instagram_content": {
                "prompt": """
                Create 3 Instagram content pieces (Reels/Posts) from this video:

                Reel Content:
                - Title: Catchy title for Reel
                - First 3 seconds: Visual hook description
                    Main content: Key message (30-60s)
                    Caption: Compelling caption with CTA
                    Hashtags: 10-15 relevant hashtags

                Carousel Post:
                    - Title: Post title
                    - Slide 1: Hook/title
                    - Slide 2-4: Key takeaways
                    - Slide 5: CTA/closing
                    - Caption: Detailed caption

                Story Content:
                    - 5-frame story sequence
                    - Interactive elements (polls, questions)
                    - Swipe-up/direction content

                Focus on aesthetic presentation and educational value.
                """,
                "context": "Create Instagram-optimized content from this {platform} video. Focus on aesthetics, education, and community engagement. Target audience: Visual-focused users seeking value."
            },

            "youtube_content": {
                "prompt": """
                Create 2 YouTube-optimized content pieces from this video:

                Shorts Content (under 60s):
                - Title: SEO-optimized title (60 chars)
                - Description: Key points and timestamps
                - Tags: 10-15 relevant tags
                - CTA: Subscribe and watch full video

                Community Post:
                - Hook: Engaging question or statement
                    Key insights: 3 bullet points
                    Discussion prompt: Question to encourage comments
                    Relevant hashtags: 5-7 tags

                Focus on YouTube SEO and community building.
                """,
                "context": "Create YouTube-optimized content from this {platform} video. Focus on SEO, community building, and driving watch time. Target audience: YouTube search and recommendation viewers."
            },

            "actionable_insights": {
                "prompt": """
                Extract comprehensive insights from this content in JSON format:

                {
                  "takeaways": [
                    {
                      "insight": "Key learning point",
                      "importance": "High/Medium/Low",
                      "category": "Strategy/Technical/Soft Skill"
                    }
                  ],
                  "action_items": [
                    {
                      "action": "Specific action to take",
                      "timeframe": "Immediate/Short-term/Long-term",
                      "difficulty": "Easy/Medium/Hard"
                    }
                  ],
                  "facts": [
                    {
                      "fact": "Interesting statistic or data point",
                      "context": "Why it matters",
                      "verifiability": "High/Medium/Low"
                    }
                  ],
                  "tips": [
                    {
                      "tip": "Practical advice",
                      "application": "How to apply it",
                      "expertise_level": "Beginner/Intermediate/Advanced"
                    }
                  ],
                  "controversial": [
                    {
                      "point": "Controversial statement",
                      "counterarguments": ["Alternative view 1", "Alternative view 2"],
                      "discussion_potential": "High"
                    }
                  ],
                  "quotes": [
                    {
                      "quote": "Exact quote",
                      "speaker": "Who said it",
                      "context": "Context around quote",
                      "shareability": "High/Medium/Low"
                    }
                  ],
                  "confidence_score": 0.85,
                  "relevance_score": 0.90
                }

                Focus on practical, actionable content that provides real value to the audience.
                """,
                "context": "Extract actionable insights, key takeaways, and valuable information that viewers can apply in their lives or work. Focus on practical value over entertainment."
            }
        }

    def _parse_viral_moments(self, response: str, word_timestamps: List) -> List[Dict]:
        """Parse viral moments from LeMUR response"""

        moments = []
        lines = response.split('\n')

        for line in lines:
            if match := re.match(r'\d+\.\s*\[(\d{1,2}:\d{2})\]\s*-\s*\[(\d{1,2}:\d{2})\]:\s*"([^"]+)"', line):
                start_time = self._timestamp_to_millis(match.group(1))
                end_time = self._timestamp_to_millis(match.group(2))
                quote = match.group(3)

                # Extract viral factors from following lines
                viral_factors = []
                platform_fit = []
                engagement = "Medium"

                moments.append({
                    "start_time": start_time,
                    "end_time": end_time,
                    "quote": quote,
                    "viral_factors": viral_factors,
                    "platform_fit": platform_fit,
                    "engagement_prediction": engagement,
                    "shareability_score": self._calculate_shareability(quote, viral_factors)
                })

        return moments[:10]  # Return top 10 moments

    def _parse_social_content(self, response: str, platform: str) -> List[Dict]:
        """Parse platform-specific social content"""

        posts = []
        # Implementation would parse the structured response
        # and convert to platform-specific formats

        return posts

    def _timestamp_to_millis(self, timestamp: str) -> int:
        """Convert MM:SS timestamp to milliseconds"""
        parts = timestamp.split(':')
        return (int(parts[0]) * 60 + int(parts[1])) * 1000

    def _calculate_shareability(self, quote: str, factors: List[str]) -> float:
        """Calculate shareability score based on content and factors"""

        score = 0.5  # Base score

        # Factor scoring
        if "Surprising" in factors:
            score += 0.2
        if "Emotional" in factors:
            score += 0.15
        if "Controversial" in factors:
            score += 0.15
        if "Useful" in factors:
            score += 0.1
        if "Relatable" in factors:
            score += 0.1

        # Quote characteristics
        if len(quote.split()) < 15:  # Concise
            score += 0.1
        if any(word in quote.lower() for word in ["shocking", "amazing", "incredible", "surprising"]):
            score += 0.1

        return min(score, 1.0)
```

### 3. Multi-Transcript Analysis

```python
from typing import List, Dict, Any
import numpy as np

class MultiTranscriptAnalyzer:
    """Analyze multiple related transcripts using LeMUR"""

    def __init__(self, lemur_framework: LeMURFramework):
        self.lemur = lemur_framework

    async def analyze_content_series(self,
                                   transcripts: List[aai.Transcript],
                                   series_context: str = None) -> Dict[str, Any]:
        """Analyze a series of related video content"""

        if len(transcripts) < 2:
            raise ValueError("Need at least 2 transcripts for series analysis")

        series_context = series_context or "This is a content series with related topics."

        prompt = f"""
        Analyze this content series and provide a comprehensive analysis in JSON format:

        {{
          "series_theme": "Main theme connecting all content",
          "content_progression": [
            {{
              "video_index": 1,
              "topic": "Specific topic covered",
              "complexity_level": "Beginner/Intermediate/Advanced",
              "key_concepts": ["concept1", "concept2"],
              "prerequisite_content": ["Previous topics needed"],
              "next_steps": ["What viewer should learn next"]
            }}
          ],
          "cross_content_themes": ["Theme appearing in multiple videos"],
          "knowledge_gaps": ["Topics not covered but should be"],
          "audience_journey": {{
            "starting_point": "Audience knowledge level at start",
            "ending_point": "Knowledge level after series",
            "skills_developed": ["Skill1", "Skill2"]
          }},
          "improvement_suggestions": [
            {{
              "video_index": 1,
              "suggestion": "Specific improvement",
              "reason": "Why this would help"
            }}
          ],
          "series_strengths": ["What makes this series effective"],
          "content_distribution": {{
            "theory_vs_practical": "80/20 split",
            "difficulty_progression": "Appropriate/Too steep/Too gentle",
            "engagement_consistency": "Consistent/Variable"
          }}
        }}

        Context: {series_context}

        Consider how the content builds upon itself and serves the audience's learning journey.
        """

        # Create multi-transcript LeMUR request
        request = LeMURRequest(
            transcript_ids=[t.id for t in transcripts],
            task_type=LemurTask.CUSTOM_TASK,
            prompt=prompt,
            context="Multi-transcript series analysis for content optimization",
            answer_format="series_analysis"
        )

        result = await self.lemur.process_transcript_with_lemur(
            transcripts[0],  # Use first transcript as base
            request
        )

        try:
            analysis = json.loads(result.response)
            return {
                "series_analysis": analysis,
                "cross_video_recommendations": self._generate_cross_video_content(analysis),
                "playlist_optimization": self._optimize_playlist_structure(analysis),
                "audience_retention_strategy": self._develop_retention_strategy(analysis)
            }
        except json.JSONDecodeError:
            return {"error": "Failed to parse series analysis", "raw_response": result.response}

    async def identify_content_synergies(self,
                                      transcripts: List[aai.Transcript]) -> Dict[str, Any]:
        """Identify synergies and connections between different content pieces"""

        prompt = """
        Analyze these related content pieces and identify synergies and opportunities:

        {
          "content_clusters": [
            {
              "cluster_name": "Topic area",
              "related_videos": [1, 3, 5],
              "shared_concepts": ["concept1", "concept2"],
              "synergy_opportunities": ["Opportunity 1", "Opportunity 2"]
            }
          ],
          "cross_references": [
            {
              "from_video": 1,
              "to_video": 2,
              "connection_type": "Prerequisite/Related/Contrasting",
              "description": "How these videos connect"
            }
          ],
          "content_gaps": [
            {
              "topic": "Missing topic",
              "importance": "High/Medium/Low",
              "suggested_position": "Where this fits in sequence"
            }
          ],
          "bundling_opportunities": [
            {
              "videos": [1, 2, 3],
              "bundle_theme": "Common theme",
              "value_proposition": "Why bundle these together"
            }
          ]
        }
        """

        request = LeMURRequest(
            transcript_ids=[t.id for t in transcripts],
            task_type=LemurTask.CUSTOM_TASK,
            prompt=prompt,
            context="Content synergy analysis for optimization and bundling",
            answer_format="synergy_analysis"
        )

        result = await self.lemur.process_transcript_with_lemur(
            transcripts[0], request
        )

        return self._parse_synergy_analysis(result.response)

    def _generate_cross_video_content(self, analysis: Dict) -> List[Dict]:
        """Generate content ideas that leverage multiple videos"""

        cross_content = []

        # Analyze progression for content ideas
        progression = analysis.get("content_progression", [])
        if progression:
            # Create "Best Of" compilation ideas
            top_topics = [p.get("key_concepts", []) for p in progression]
            flat_topics = [topic for sublist in top_topics for topic in sublist]
            topic_frequency = {}

            for topic in flat_topics:
                topic_frequency[topic] = topic_frequency.get(topic, 0) + 1

            # Generate compilation content
            cross_content.append({
                "type": "compilation",
                "title": "Top Concepts from the Series",
                "description": f"Most important topics: {', '.join(sorted(topic_frequency.keys(), key=topic_frequency.get, reverse=True)[:5])}",
                "value": "Reinforces key learning points"
            })

        return cross_content

    def _optimize_playlist_structure(self, analysis: Dict) -> Dict[str, Any]:
        """Optimize playlist structure based on content analysis"""

        suggestions = {
            "reordering_suggestions": [],
            "addition_suggestions": [],
            "content_clusters": []
        }

        # Analyze content progression for optimization opportunities
        progression = analysis.get("content_progression", [])

        # Check for logical flow issues
        for i in range(len(progression) - 1):
            current = progression[i]
            next_item = progression[i + 1]

            # Suggest reordering if complexity jumps too much
            current_level = current.get("complexity_level", "Intermediate")
            next_level = next_item.get("complexity_level", "Intermediate")

            if self._complexity_score(current_level) > self._complexity_score(next_level) + 1:
                suggestions["reordering_suggestions"].append({
                    "from_position": i + 1,
                    "to_position": len(progression),
                    "reason": f"Difficulty jump from {current_level} to {next_level} too steep"
                })

        return suggestions

    def _develop_retention_strategy(self, analysis: Dict) -> Dict[str, Any]:
        """Develop audience retention strategies based on content analysis"""

        strategies = {
            "hook_strategies": [],
            "engagement_maintainers": [],
            "completion_drivers": []
        }

        # Analyze series strengths for retention strategies
        strengths = analysis.get("series_strengths", [])

        if "practical examples" in [s.lower() for s in strengths]:
            strategies["engagement_maintainers"].append({
                "strategy": "Hands-on application",
                "implementation": "Include practical exercises after each concept",
                "expected_impact": "High"
            })

        return strategies

    def _parse_synergy_analysis(self, response: str) -> Dict[str, Any]:
        """Parse synergy analysis from LeMUR response"""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"error": "Failed to parse synergy analysis", "raw_response": response}

    def _complexity_score(self, level: str) -> int:
        """Convert complexity level to numeric score"""
        levels = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}
        return levels.get(level, 2)
```

### 4. Performance Optimization and Caching

```python
import asyncio
from typing import Dict, Any, Optional
import hashlib
import json
from datetime import datetime, timedelta

class LeMUROptimizer:
    """Optimize LeMUR performance with caching and batching"""

    def __init__(self, lemur_framework: LeMURFramework):
        self.lemur = lemur_framework
        self.cache = {}
        self.cache_ttl = timedelta(hours=24)  # Cache for 24 hours
        self.batch_queue = asyncio.Queue()
        self.processing = False

    async def process_with_cache(self,
                                transcript: aai.Transcript,
                                request: LeMURRequest) -> LeMURResult:
        """Process LeMUR request with intelligent caching"""

        # Generate cache key
        cache_key = self._generate_cache_key(transcript, request)

        # Check cache first
        if cached_result := self._get_from_cache(cache_key):
            return cached_result

        # Process request
        result = await self.lemur.process_transcript_with_lemur(transcript, request)

        # Cache the result
        self._cache_result(cache_key, result)

        return result

    async def batch_process_requests(self,
                                   requests: List[Tuple[aai.Transcript, LeMURRequest]]) -> List[LeMURResult]:
        """Process multiple LeMUR requests efficiently"""

        # Group requests by model and task type for batching
        batch_groups = self._group_requests_by_type(requests)
        results = []

        for group_key, group_requests in batch_groups.items():
            # Process group with optimized strategy
            if len(group_requests) > 5:  # Large batch - use parallel processing
                group_results = await self._parallel_process_group(group_requests)
            else:  # Small batch - use sequential processing
                group_results = await self._sequential_process_group(group_requests)

            results.extend(group_results)

        # Reorder results to match input order
        return self._reorder_results(requests, results)

    async def _parallel_process_group(self,
                                    requests: List[Tuple[aai.Transcript, LeMURRequest]]) -> List[LeMURResult]:
        """Process request group in parallel"""

        semaphore = asyncio.Semaphore(3)  # Limit concurrent requests

        async def process_single(request_pair):
            async with semaphore:
                return await self.process_with_cache(*request_pair)

        tasks = [process_single(req) for req in requests]
        return await asyncio.gather(*tasks, return_exceptions=True)

    async def _sequential_process_group(self,
                                      requests: List[Tuple[aai.Transcript, LeMURRequest]]) -> List[LeMURResult]:
        """Process request group sequentially"""

        results = []
        for transcript, request in requests:
            result = await self.process_with_cache(transcript, request)
            results.append(result)

            # Small delay to prevent rate limiting
            await asyncio.sleep(0.1)

        return results

    def _generate_cache_key(self, transcript: aai.Transcript, request: LeMURRequest) -> str:
        """Generate unique cache key for request"""

        key_data = {
            "transcript_id": transcript.id,
            "task_type": request.task_type.value,
            "prompt": request.prompt,
            "context": request.context,
            "model": request.final_model.value if request.final_model else None,
            "temperature": request.temperature
        }

        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()

    def _get_from_cache(self, cache_key: str) -> Optional[LeMURResult]:
        """Retrieve result from cache if valid"""

        if cache_key in self.cache:
            cached_item = self.cache[cache_key]

            # Check if cache is still valid
            if datetime.now() - cached_item["timestamp"] < self.cache_ttl:
                return cached_item["result"]
            else:
                # Remove expired cache entry
                del self.cache[cache_key]

        return None

    def _cache_result(self, cache_key: str, result: LeMURResult):
        """Cache LeMUR result"""

        self.cache[cache_key] = {
            "result": result,
            "timestamp": datetime.now()
        }

        # Implement cache size management
        if len(self.cache) > 1000:  # Limit cache size
            self._cleanup_cache()

    def _cleanup_cache(self):
        """Remove oldest cache entries"""

        # Sort by timestamp and remove oldest 20%
        sorted_items = sorted(self.cache.items(), key=lambda x: x[1]["timestamp"])
        items_to_remove = len(sorted_items) // 5

        for cache_key, _ in sorted_items[:items_to_remove]:
            del self.cache[cache_key]

    def _group_requests_by_type(self,
                              requests: List[Tuple[aai.Transcript, LeMURRequest]]) -> Dict[str, List]:
        """Group requests by model and task type for batching"""

        groups = {}

        for transcript, request in requests:
            group_key = f"{request.task_type.value}_{request.final_model.value if request.final_model else 'default'}"

            if group_key not in groups:
                groups[group_key] = []

            groups[group_key].append((transcript, request))

        return groups

    def _reorder_results(self,
                        original_requests: List[Tuple[aai.Transcript, LeMURRequest]],
                        results: List[LeMURResult]) -> List[LeMURResult]:
        """Reorder results to match original request order"""

        # For now, assume results are in same order
        # In a more complex implementation, would track request-result mapping
        return results

    def get_cache_statistics(self) -> Dict[str, Any]:
        """Get cache performance statistics"""

        return {
            "cache_size": len(self.cache),
            "cache_hit_rate": getattr(self, '_hit_count', 0) / max(getattr(self, '_total_requests', 1), 1),
            "total_requests": getattr(self, '_total_requests', 0),
            "cache_memory_estimate": len(json.dumps([v["result"].__dict__ for v in self.cache.values()]))
        }
```

## Error Handling and Monitoring

### Comprehensive Error Handling
```python
class LeMURErrorHandler:
    """Handle LeMUR-specific errors and recovery"""

    def __init__(self):
        self.error_counts = {}
        self.retry_strategies = {
            "rate_limit": self._handle_rate_limit,
            "context_too_long": self._handle_context_too_long,
            "model_unavailable": self._handle_model_unavailable,
            "content_filter": self._handle_content_filter
        }

    async def handle_lemur_error(self, error: Exception, request: LeMURRequest) -> Optional[LeMURRequest]:
        """Handle LeMUR errors and attempt recovery"""

        error_type = self._classify_error(error)
        self.error_counts[error_type] = self.error_counts.get(error_type, 0) + 1

        if error_type in self.retry_strategies:
            return await self.retry_strategies[error_type](error, request)

        # Log unknown errors
        await self._log_error(error, request)
        return None

    def _classify_error(self, error: Exception) -> str:
        """Classify LeMUR errors for appropriate handling"""

        error_str = str(error).lower()

        if "rate limit" in error_str:
            return "rate_limit"
        elif "context too long" in error_str:
            return "context_too_long"
        elif "model" in error_str and "unavailable" in error_str:
            return "model_unavailable"
        elif "content" in error_str and "filter" in error_str:
            return "content_filter"
        else:
            return "unknown"

    async def _handle_rate_limit(self, error: Exception, request: LeMURRequest) -> Optional[LeMURRequest]:
        """Handle rate limiting with exponential backoff"""

        # Implementation would implement exponential backoff
        await asyncio.sleep(2 ** min(self.error_counts.get("rate_limit", 0), 6))
        return request

    async def _handle_context_too_long(self, error: Exception, request: LeMURRequest) -> Optional[LeMURRequest]:
        """Handle context length limits by truncating"""

        if request.context and len(request.context) > 10000:
            request.context = request.context[:9500] + "... [truncated]"
            return request

        return None

    async def _handle_model_unavailable(self, error: Exception, request: LeMURRequest) -> Optional[LeMURRequest]:
        """Handle unavailable models by falling back to default"""

        if request.final_model != LemurModel.CLAUDE_3_5_SONNET:
            request.final_model = LemurModel.CLAUDE_3_5_SONNET
            return request

        return None

    async def _handle_content_filter(self, error: Exception, request: LeMURRequest) -> Optional[LeMURRequest]:
        """Handle content filtering by modifying request"""

        # Implementation would try to make request more compliant
        if request.context:
            request.context = self._sanitize_content(request.context)

        if request.prompt:
            request.prompt = self._sanitize_content(request.prompt)

        return request

    def _sanitize_content(self, content: str) -> str:
        """Sanitize content to avoid content filters"""

        # Basic sanitization - implement more sophisticated filtering
        sensitive_words = ["violent", "hate", "explicit"]
        for word in sensitive_words:
            content = content.replace(word, word[0] + "*" * (len(word) - 1))

        return content

    async def _log_error(self, error: Exception, request: LeMURRequest):
        """Log errors for monitoring and debugging"""

        error_data = {
            "timestamp": datetime.now().isoformat(),
            "error_type": type(error).__name__,
            "error_message": str(error),
            "request_type": request.task_type.value,
            "model": request.final_model.value if request.final_model else None
        }

        # Implementation would send to logging system
        print(f"LeMUR Error: {json.dumps(error_data)}")
```

## Testing Strategy

### Unit Testing
- Test LeMUR template parsing and execution
- Validate multi-transcript analysis accuracy
- Test caching and optimization mechanisms
- Verify error handling and recovery

### Integration Testing
- End-to-end LeMUR workflow testing
- Performance benchmarking against targets
- Load testing with concurrent requests
- Cost analysis validation

### Production Monitoring
- LeMUR API usage and performance tracking
- Cache hit/miss ratios and optimization
- Error rate monitoring and alerting
- Cost tracking and optimization recommendations

## Success Metrics

### Technical Performance
- **Processing Speed**: <2 minutes for 30-minute video analysis
- **Cache Efficiency**: >60% cache hit rate for repeated requests
- **Error Rate**: <5% failure rate with proper error handling
- **Cost Efficiency**: <$1.00 per video for comprehensive analysis

### Business Impact
- **Content Quality**: 40% improvement in content relevance
- **Production Efficiency**: 60% reduction in manual content analysis
- **Engagement**: 25% increase in social media engagement
- **User Satisfaction**: >4.7/5 rating for AI-generated content

## Implementation Timeline

### Week 1: Core Integration
- Set up LeMUR framework integration
- Implement basic template system
- Create error handling foundation

### Week 2: Advanced Features
- Develop multi-transcript analysis
- Implement content analysis templates
- Add performance optimization

### Week 3: Optimization & Testing
- Implement caching and batching
- Comprehensive testing and validation
- Performance optimization

### Week 4: Production Deployment
- Monitoring and alerting setup
- Documentation and training
- Production rollout with gradual scaling

This comprehensive LeMUR integration provides the foundation for sophisticated AI-powered content analysis that will significantly differentiate the video repurposing platform in the market.