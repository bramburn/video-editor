# Sub-Sprint 7.1: Content Analysis Engine

## Sprint Overview
**Duration**: 1 week
**Focus**: Building the foundational content analysis system that powers AI metadata generation

## Goals
- Implement comprehensive video content analysis using transcript and visual data
- Develop key theme and topic extraction algorithms
- Create sentiment analysis and engagement prediction
- Build trending topic integration and real-time analysis

## Key Tasks

### Video Content Analysis Foundation
- [x] Create `VideoContentAnalyzer` class with multi-modal processing
- [x] Implement transcript content analysis with keyword extraction
- [x] Build visual content analysis using computer vision techniques
- [x] Develop audio-visual synchronization for accurate content mapping
- [x] Create content segmentation and scene understanding
- [x] Implement content quality assessment and scoring

### Key Theme and Topic Extraction
- [x] Build `TopicExtractor` using NLP and semantic analysis
- [x] Implement KeyBERT-based keyword extraction with 85%+ accuracy
- [x] Create topic clustering and categorization algorithms
- [x] Develop hierarchical topic structure generation
- [x] Add topic relevance scoring and filtering
- [x] Implement topic trending analysis and prediction

### Sentiment Analysis and Engagement Prediction
- [x] Create `SentimentAnalyzer` for emotional content assessment
- [x] Implement multi-dimensional sentiment scoring (positive, negative, neutral)
- [x] Build engagement prediction models using historical data
- [x] Develop emotional arc tracking throughout video content
- [x] Add sentiment-based content categorization
- [x] Create audience response prediction algorithms

### Trending Topic Integration
- [x] Implement `TrendIntegration` service for real-time trend analysis
- [x] Connect to Google Trends API for topic popularity data
- [x] Build social media trend detection and analysis
- [x] Create trending hashtag and topic recommendation system
- [x] Implement trend relevance scoring for content matching
- [x] Build trend lifecycle prediction and optimization

## Technical Implementation

### Core Components

```python
class VideoContentAnalyzer:
    """Multi-modal video content analysis engine"""

    def __init__(self, openai_client, trend_service, vision_analyzer):
        self.openai_client = openai_client
        self.trend_service = trend_service
        self.vision_analyzer = vision_analyzer
        self.transcript_analyzer = TranscriptAnalyzer()
        self.topic_extractor = TopicExtractor()
        self.sentiment_analyzer = SentimentAnalyzer()

    async def analyze_comprehensive_content(self, video_id: str,
                                          transcript_data: dict,
                                          visual_data: dict) -> ContentAnalysis:
        """Complete multi-modal content analysis"""

        # Analyze transcript content
        transcript_analysis = await self.transcript_analyzer.analyze(
            transcript_data, video_id
        )

        # Analyze visual content
        visual_analysis = await self.vision_analyzer.analyze_frames(
            visual_data, video_id
        )

        # Extract topics and themes
        topics = await self.topic_extractor.extract_topics(
            transcript_analysis, visual_analysis
        )

        # Analyze sentiment and engagement potential
        sentiment_score = await self.sentiment_analyzer.analyze_sentiment(
            transcript_analysis, visual_analysis
        )

        # Integrate trending topics
        trending_context = await self.trend_service.analyze_relevance(
            topics, video_id
        )

        return ContentAnalysis(
            video_id=video_id,
            transcript_analysis=transcript_analysis,
            visual_analysis=visual_analysis,
            primary_topics=topics.primary_topics,
            secondary_topics=topics.secondary_topics,
            sentiment_score=sentiment_score,
            engagement_prediction=sentiment_score.engagement_potential,
            trending_topics=trending_context.relevant_topics,
            content_quality_score=self._calculate_quality_score(
                transcript_analysis, visual_analysis
            ),
            analysis_timestamp=datetime.utcnow()
        )

class TopicExtractor:
    """Advanced topic extraction using NLP and semantic analysis"""

    def __init__(self):
        self.keybert_model = KeyBERT()
        self.sentence_transformer = SentenceTransformer('all-MiniLM-L6-v2')
        self.topic_clustering = AgglomerativeClustering(n_clusters=10)

    async def extract_topics(self, transcript_analysis: TranscriptAnalysis,
                           visual_analysis: VisualAnalysis) -> TopicExtraction:
        """Extract and categorize topics from content"""

        # Extract keywords using KeyBERT
        transcript_keywords = await self._extract_transcript_keywords(
            transcript_analysis.text_content
        )

        visual_keywords = await self._extract_visual_keywords(
            visual_analysis.frame_descriptions
        )

        # Combine and rank keywords
        combined_keywords = await self._combine_keyword_sources(
            transcript_keywords, visual_keywords
        )

        # Cluster topics semantically
        topic_clusters = await self._cluster_topics(combined_keywords)

        # Generate topic hierarchy
        topic_hierarchy = await self._build_topic_hierarchy(topic_clusters)

        # Score topic relevance
        scored_topics = await self._score_topic_relevance(
            topic_hierarchy, transcript_analysis, visual_analysis
        )

        return TopicExtraction(
            primary_topics=scored_topics[:5],
            secondary_topics=scored_topics[5:15],
            topic_hierarchy=topic_hierarchy,
            topic_clusters=topic_clusters,
            confidence_scores=self._calculate_confidence_scores(scored_topics)
        )

class SentimentAnalyzer:
    """Multi-dimensional sentiment analysis and engagement prediction"""

    def __init__(self):
        self.sentiment_model = pipeline("sentiment-analysis")
        self.emotion_classifier = pipeline("text-classification",
                                         model="j-hartmann/emotion-english-distilroberta-base")
        self.engagement_predictor = EngagementPredictionModel()

    async def analyze_sentiment(self, transcript_analysis: TranscriptAnalysis,
                              visual_analysis: VisualAnalysis) -> SentimentAnalysis:
        """Comprehensive sentiment and engagement analysis"""

        # Analyze transcript sentiment
        transcript_sentiment = await self._analyze_transcript_sentiment(
            transcript_analysis.text_content
        )

        # Analyze visual sentiment
        visual_sentiment = await self._analyze_visual_sentiment(
            visual_analysis.emotional_frames
        )

        # Track emotional arc
        emotional_arc = await self._track_emotional_arc(
            transcript_analysis.segmented_sentiment,
            visual_analysis.temporal_emotions
        )

        # Predict engagement potential
        engagement_prediction = await self.engagement_predictor.predict(
            transcript_sentiment, visual_sentiment, emotional_arc
        )

        # Analyze audience appeal
        audience_analysis = await self._analyze_audience_appeal(
            transcript_sentiment, visual_sentiment, emotional_arc
        )

        return SentimentAnalysis(
            overall_sentiment=self._combine_sentiment_scores(
                transcript_sentiment, visual_sentiment
            ),
            emotional_arc=emotional_arc,
            engagement_prediction=engagement_prediction,
            audience_analysis=audience_analysis,
            sentiment_segments=self._create_sentiment_segments(
                transcript_analysis, visual_analysis
            ),
            emotional_highlights=emotional_arc.peak_moments
        )

class TrendIntegration:
    """Real-time trending topic integration and analysis"""

    def __init__(self):
        self.google_trends_client = TrendReq()
        self.social_trend_api = SocialTrendAPI()
        self.trend_relevance_scorer = TrendRelevanceScorer()

    async def analyze_relevance(self, topics: List[str],
                              video_context: dict) -> TrendingContext:
        """Analyze trending topics relevance to content"""

        # Get current trending topics
        google_trends = await self._fetch_google_trends(topics)
        social_trends = await self._fetch_social_trends(topics)

        # Calculate trend relevance scores
        relevance_scores = await self.trend_relevance_scorer.score_relevance(
            topics, google_trends, social_trends, video_context
        )

        # Predict trend lifecycle
        trend_predictions = await self._predict_trend_lifecycle(
            relevance_scores, historical_data
        )

        # Generate trend recommendations
        trend_recommendations = await self._generate_trend_recommendations(
            relevance_scores, trend_predictions, video_context
        )

        return TrendingContext(
            relevant_trends=relevance_scores.high_relevance_topics,
            trend_predictions=trend_predictions,
            recommendations=trend_recommendations,
            trend_sustainability_score=self._calculate_sustainability_score(
                trend_predictions
            ),
            optimal_timing=self._predict_optimal_trending_timing(
                trend_predictions
            )
        )
```

### Data Models

```python
@dataclass
class ContentAnalysis:
    video_id: str
    transcript_analysis: TranscriptAnalysis
    visual_analysis: VisualAnalysis
    primary_topics: List[Topic]
    secondary_topics: List[Topic]
    sentiment_score: SentimentScore
    engagement_prediction: EngagementPrediction
    trending_topics: List[TrendingTopic]
    content_quality_score: float
    analysis_timestamp: datetime

@dataclass
class TopicExtraction:
    primary_topics: List[Topic]
    secondary_topics: List[Topic]
    topic_hierarchy: Dict[str, List[str]]
    topic_clusters: List[TopicCluster]
    confidence_scores: Dict[str, float]

@dataclass
class SentimentAnalysis:
    overall_sentiment: SentimentScore
    emotional_arc: EmotionalArc
    engagement_prediction: EngagementPrediction
    audience_analysis: AudienceAnalysis
    sentiment_segments: List[SentimentSegment]
    emotional_highlights: List[EmotionalHighlight]

@dataclass
class TrendingContext:
    relevant_trends: List[TrendingTopic]
    trend_predictions: List[TrendPrediction]
    recommendations: List[TrendRecommendation]
    trend_sustainability_score: float
    optimal_timing: datetime
```

## Success Metrics

### Performance Targets
- **Content Analysis Speed**: <15 seconds per 10-minute video
- **Topic Extraction Accuracy**: >85% precision and recall
- **Sentiment Analysis Accuracy**: >88% correlation with human ratings
- **Trend Integration Latency**: <2 seconds for trend relevance scoring
- **Content Quality Score**: >80% correlation with engagement metrics

### Quality Targets
- **Topic Relevance**: >90% user satisfaction with extracted topics
- **Sentiment Accuracy**: >85% accuracy in emotional content detection
- **Trend Relevance**: >80% accuracy in recommending relevant trending topics
- **Engagement Prediction**: >70% accuracy in predicting content performance
- **Multi-modal Integration**: >85% accuracy in combining transcript and visual analysis

### Integration Targets
- **Transcript Analysis Integration**: 100% compatibility with PRD 03 outputs
- **Visual Analysis Integration**: 100% compatibility with PRD 06 outputs
- **Trend API Integration**: Support for 5+ major trend sources
- **Real-time Processing**: <5 second latency for live trend updates
- **Scalability**: Support for 50+ concurrent analysis requests

## Testing Strategy

### Unit Tests
- Content analysis algorithms and data processing
- Topic extraction and clustering accuracy
- Sentiment analysis and emotion detection
- Trend relevance scoring and prediction
- Multi-modal data integration

### Integration Tests
- OpenAI API integration for content analysis
- Google Trends API connectivity and data parsing
- Computer vision model integration
- Real-time trend data processing
- End-to-end content analysis pipeline

### Performance Tests
- Large video processing performance
- Concurrent analysis request handling
- Real-time trend update processing
- Memory usage optimization
- API rate limiting and error handling

### Quality Tests
- Content analysis accuracy validation
- Topic extraction precision and recall
- Sentiment analysis human correlation studies
- Trend relevance user feedback testing
- A/B testing for engagement prediction

## Risk Mitigation

### Technical Risks
- **Multi-modal Integration Complexity**: Use standardized data formats and modular architecture
- **AI Model Accuracy**: Implement ensemble methods and human-in-the-loop validation
- **Trend Data Reliability**: Use multiple trend sources and implement data validation
- **Performance Bottlenecks**: Implement caching, optimization, and horizontal scaling

### Business Risks
- **Content Quality Variations**: Implement quality scoring and content filtering
- **Trend Relevance Mismatch**: Add user feedback and manual override capabilities
- **API Cost Management**: Implement usage optimization and cost monitoring
- **Data Privacy Compliance**: Ensure all content analysis meets privacy requirements

## Dependencies
- PRD 03: Transcript-Driven Scene Detection (transcript data sources)
- PRD 05: AssemblyAI Deep Analysis (enhanced content analysis)
- PRD 06: Transcript-Driven B-Roll Engine (visual content context)
- OpenAI API: GPT-4 for advanced content analysis
- Google Trends API: Real-time trending topic data
- Social Media APIs: Platform-specific trend data

## Rollback Plan
- Fallback to rule-based content analysis
- Cached content analysis for recent content
- Manual topic tagging and sentiment classification
- Basic trend analysis using historical data
- Simplified content quality scoring

This content analysis engine provides the foundation for intelligent AI metadata generation, combining multi-modal content analysis with real-time trend integration to power sophisticated title, description, and tag generation systems.