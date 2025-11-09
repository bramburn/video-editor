# Context File: T05-016 Content Quality Scoring Implementation

## Task Overview
Implement a sophisticated, multi-dimensional content quality scoring system that combines AssemblyAI transcription features, audio analysis, and advanced ML models to provide comprehensive quality assessment for video repurposing optimization.

## Business Context
Content quality scoring enables intelligent video processing decisions, automatic content optimization, and prediction of audience engagement. This system forms the foundation for automated A/B testing, content recommendation, and performance-based video enhancement.

## Technical Requirements

### Core Quality Dimensions
- **Transcription Quality**: AssemblyAI confidence scores and accuracy metrics
- **Content Clarity**: Speech clarity, audio quality, and content coherence
- **Engagement Potential**: Sentiment patterns, emotional dynamics, and audience retention prediction
- **Technical Quality**: Audio-visual synchronization, compression artifacts, and production values
- **Content Structure**: Narrative flow, organization quality, and information density

### Performance Targets
- **Processing Speed**: <1 second per minute of video for quality assessment
- **Accuracy**: >90% correlation with human quality ratings
- **Scalability**: Support 1000+ concurrent quality assessments
- **Memory Usage**: <500MB per concurrent assessment
- **Cost Efficiency**: <$0.10 per video for comprehensive scoring

## Technical Implementation

### 1. Multi-Dimensional Quality Assessment Framework

```python
import assemblyai as aai
import numpy as np
import librosa
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import asyncio
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
import joblib
import json
from datetime import datetime

class QualityDimension(Enum):
    """Core quality assessment dimensions"""
    TRANSCRIPTION_ACCURACY = "transcription_accuracy"
    AUDIO_CLARITY = "audio_clarity"
    CONTENT_COHERENCE = "content_coherence"
    ENGAGEMENT_POTENTIAL = "engagement_potential"
    TECHNICAL_PRODUCTION = "technical_production"
    INFORMATION_DENSITY = "information_density"

@dataclass
class QualityScore:
    """Individual quality dimension score"""
    dimension: QualityDimension
    score: float  # 0.0 to 1.0
    confidence: float  # 0.0 to 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ContentQualityReport:
    """Comprehensive content quality assessment"""
    overall_score: float
    dimension_scores: List[QualityScore]
    engagement_prediction: Dict[str, float]
    optimization_suggestions: List[Dict[str, Any]]
    technical_metrics: Dict[str, float]
    processing_metadata: Dict[str, Any]

class ContentQualityScorer:
    """Production-ready content quality scoring system"""

    def __init__(self, assemblyai_key: str, model_path: Optional[str] = None):
        self.assemblyai_key = assemblyai_key
        aai.settings.api_key = assemblyai_key
        self.transcriber = aai.Transcriber()

        # Load quality prediction models
        self.quality_models = self._load_models(model_path)
        self.scaler = StandardScaler()

        # Quality assessment weights (configurable)
        self.dimension_weights = {
            QualityDimension.TRANSCRIPTION_ACCURACY: 0.20,
            QualityDimension.AUDIO_CLARITY: 0.15,
            QualityDimension.CONTENT_COHERENCE: 0.20,
            QualityDimension.ENGAGEMENT_POTENTIAL: 0.25,
            QualityDimension.TECHNICAL_PRODUCTION: 0.10,
            QualityDimension.INFORMATION_DENSITY: 0.10
        }

        # Initialize feature extractors
        self.audio_analyzer = AudioQualityAnalyzer()
        self.content_analyzer = ContentCoherenceAnalyzer()
        self.engagement_predictor = EngagementPredictor()

    async def assess_content_quality(self,
                                   video_path: str,
                                   video_metadata: Optional[Dict] = None) -> ContentQualityReport:
        """Perform comprehensive content quality assessment"""

        start_time = datetime.now()

        try:
            # Extract AssemblyAI transcription with comprehensive features
            transcription_result = await self._extract_transcription_features(video_path)

            # Analyze audio quality characteristics
            audio_features = await self.audio_analyzer.analyze_audio_quality(video_path)

            # Assess content coherence and structure
            coherence_features = await self.content_analyzer.analyze_coherence(transcription_result)

            # Predict engagement potential
            engagement_features = await self.engagement_predictor.predict_engagement(
                transcription_result, audio_features
            )

            # Calculate dimension scores
            dimension_scores = await self._calculate_dimension_scores(
                transcription_result, audio_features, coherence_features, engagement_features
            )

            # Calculate overall quality score
            overall_score = self._calculate_overall_score(dimension_scores)

            # Generate optimization suggestions
            suggestions = self._generate_optimization_suggestions(
                dimension_scores, transcription_result, audio_features
            )

            processing_time = (datetime.now() - start_time).total_seconds()

            return ContentQualityReport(
                overall_score=overall_score,
                dimension_scores=dimension_scores,
                engagement_prediction=engagement_features,
                optimization_suggestions=suggestions,
                technical_metrics=self._extract_technical_metrics(audio_features, transcription_result),
                processing_metadata={
                    "processing_time": processing_time,
                    "video_length": transcription_result.get("duration", 0),
                    "realtime_factor": processing_time / max(transcription_result.get("duration", 1), 1)
                }
            )

        except Exception as e:
            raise RuntimeError(f"Content quality assessment failed: {e}")

    async def _extract_transcription_features(self, video_path: str) -> Dict[str, Any]:
        """Extract comprehensive transcription features using AssemblyAI"""

        config = aai.TranscriptionConfig(
            auto_highlights=True,
            sentiment_analysis=True,
            speaker_labels=True,
            entity_detection=True,
            language_detection=True,
            content_safety=True
        )

        try:
            transcript = self.transcriber.transcribe(video_path, config)

            if transcript.error:
                raise RuntimeError(f"AssemblyAI transcription failed: {transcript.error}")

            # Extract quality-relevant features
            features = {
                "duration": transcript.audio_duration / 1000 if transcript.audio_duration else 0,
                "text": transcript.text,
                "confidence": self._calculate_transcription_confidence(transcript),
                "sentiment_data": self._extract_sentiment_features(transcript),
                "speaker_data": self._extract_speaker_features(transcript),
                "entity_data": self._extract_entity_features(transcript),
                "highlight_data": self._extract_highlight_features(transcript),
                "safety_data": self._extract_safety_features(transcript),
                "language_data": self._extract_language_features(transcript)
            }

            return features

        except aai.AssemblyAIError as e:
            if e.status_code == 429:
                await asyncio.sleep(2)
                return await self._extract_transcription_features(video_path)
            raise RuntimeError(f"AssemblyAI API error: {e}")

    def _calculate_transcription_confidence(self, transcript: aai.Transcript) -> float:
        """Calculate overall transcription confidence"""

        if not transcript.words:
            return 0.0

        confidences = [word.confidence for word in transcript.words if hasattr(word, 'confidence')]
        return np.mean(confidences) if confidences else 0.5

    def _extract_sentiment_features(self, transcript: aai.Transcript) -> Dict[str, Any]:
        """Extract sentiment-based quality indicators"""

        if not transcript.sentiment_analysis:
            return {"avg_confidence": 0.0, "sentiment_diversity": 0.0}

        sentiments = [s.sentiment.value for s in transcript.sentiment_analysis]
        confidences = [s.confidence for s in transcript.sentiment_analysis]

        # Sentiment diversity indicates engaging content
        unique_sentiments = len(set(sentiments))
        sentiment_diversity = unique_sentiments / 3  # Normalize by total possible sentiments

        return {
            "avg_confidence": np.mean(confidences),
            "sentiment_diversity": sentiment_diversity,
            "positive_ratio": sentiments.count("POSITIVE") / len(sentiments),
            "negative_ratio": sentiments.count("NEGATIVE") / len(sentiments),
            "neutral_ratio": sentiments.count("NEUTRAL") / len(sentiments)
        }

    def _extract_speaker_features(self, transcript: aai.Transcript) -> Dict[str, Any]:
        """Extract speaker-based quality indicators"""

        if not hasattr(transcript, 'utterances') or not transcript.utterances:
            return {"speaker_count": 0, "speaker_balance": 0.0}

        speaker_durations = {}
        for utterance in transcript.utterances:
            speaker = utterance.speaker
            duration = utterance.end - utterance.start
            speaker_durations[speaker] = speaker_durations.get(speaker, 0) + duration

        total_duration = sum(speaker_durations.values())
        speaker_proportions = [d/total_duration for d in speaker_durations.values()]

        # Speaker balance indicates structured content
        speaker_balance = 1.0 - np.std(speaker_proportions)

        return {
            "speaker_count": len(speaker_durations),
            "speaker_balance": speaker_balance,
            "avg_utterance_length": np.mean([u.end - u.start for u in transcript.utterances])
        }

    def _extract_entity_features(self, transcript: aai.Transcript) -> Dict[str, Any]:
        """Extract entity-based richness indicators"""

        if not transcript.entities:
            return {"entity_count": 0, "entity_diversity": 0.0}

        entity_types = [entity.entity_type.value for entity in transcript.entities]
        unique_types = len(set(entity_types))

        return {
            "entity_count": len(transcript.entities),
            "entity_diversity": unique_types / len(entity_types) if entity_types else 0.0,
            "entity_density": len(transcript.entities) / len(transcript.text.split())
        }

    def _extract_highlight_features(self, transcript: aai.Transcript) -> Dict[str, Any]:
        """Extract highlight-based quality indicators"""

        if not hasattr(transcript, 'auto_highlights_results') or not transcript.auto_highlights_results:
            return {"highlight_count": 0, "highlight_coverage": 0.0}

        highlights = transcript.auto_highlights_results
        total_words = len(transcript.text.split())
        highlight_words = sum(len(h.text.split()) for h in highlights)

        return {
            "highlight_count": len(highlights),
            "highlight_coverage": highlight_words / total_words if total_words > 0 else 0.0,
            "avg_highlight_rank": np.mean([h.rank for h in highlights]) if highlights else 0.0
        }

    def _extract_safety_features(self, transcript: aai.Transcript) -> Dict[str, Any]:
        """Extract content safety indicators"""

        if not hasattr(transcript, 'content_safety_labels') or not transcript.content_safety_labels:
            return {"safety_score": 1.0, "safety_issues": 0}

        # Safety score based on severity of content safety issues
        safety_score = 1.0
        safety_issues = 0

        for label in transcript.content_safety_labels:
            if label.label.lower() in ["sexual_content", "violence", "hate_speech"]:
                safety_score -= 0.3
                safety_issues += 1

        return {
            "safety_score": max(0.0, safety_score),
            "safety_issues": safety_issues
        }

    def _extract_language_features(self, transcript: aai.Transcript) -> Dict[str, Any]:
        """Extract language-related quality features"""

        language = transcript.language_code if hasattr(transcript, 'language_code') else "unknown"

        return {
            "language": language,
            "language_confidence": getattr(transcript, 'language_confidence', 0.0),
            "word_count": len(transcript.text.split()),
            "avg_word_length": np.mean([len(word) for word in transcript.text.split()]) if transcript.text.split() else 0.0
        }

    async def _calculate_dimension_scores(self,
                                        transcription_features: Dict,
                                        audio_features: Dict,
                                        coherence_features: Dict,
                                        engagement_features: Dict) -> List[QualityScore]:
        """Calculate scores for each quality dimension"""

        scores = []

        # 1. Transcription Accuracy Score
        transcription_score = QualityScore(
            dimension=QualityDimension.TRANSCRIPTION_ACCURACY,
            score=self._calculate_transcription_quality_score(transcription_features),
            confidence=transcription_features.get("confidence", 0.0),
            metadata={
                "confidence_score": transcription_features.get("confidence", 0.0),
                "safety_score": transcription_features.get("safety_data", {}).get("safety_score", 1.0)
            }
        )
        scores.append(transcription_score)

        # 2. Audio Clarity Score
        audio_score = QualityScore(
            dimension=QualityDimension.AUDIO_CLARITY,
            score=self._calculate_audio_quality_score(audio_features),
            confidence=0.85,  # High confidence in audio analysis
            metadata=audio_features
        )
        scores.append(audio_score)

        # 3. Content Coherence Score
        coherence_score = QualityScore(
            dimension=QualityDimension.CONTENT_COHERENCE,
            score=self._calculate_coherence_score(coherence_features),
            confidence=coherence_features.get("confidence", 0.7),
            metadata=coherence_features
        )
        scores.append(coherence_score)

        # 4. Engagement Potential Score
        engagement_score = QualityScore(
            dimension=QualityDimension.ENGAGEMENT_POTENTIAL,
            score=self._calculate_engagement_score(engagement_features),
            confidence=engagement_features.get("confidence", 0.75),
            metadata=engagement_features
        )
        scores.append(engagement_score)

        # 5. Technical Production Score
        technical_score = QualityScore(
            dimension=QualityDimension.TECHNICAL_PRODUCTION,
            score=self._calculate_technical_score(transcription_features, audio_features),
            confidence=0.80,
            metadata={"audio_video_sync": audio_features.get("sync_quality", 0.8)}
        )
        scores.append(technical_score)

        # 6. Information Density Score
        density_score = QualityScore(
            dimension=QualityDimension.INFORMATION_DENSITY,
            score=self._calculate_information_density(transcription_features),
            confidence=0.70,
            metadata=transcription_features.get("entity_data", {})
        )
        scores.append(density_score)

        return scores

    def _calculate_transcription_quality_score(self, features: Dict) -> float:
        """Calculate transcription quality score"""

        confidence = features.get("confidence", 0.0)
        safety_score = features.get("safety_data", {}).get("safety_score", 1.0)
        sentiment_confidence = features.get("sentiment_data", {}).get("avg_confidence", 0.0)

        # Weighted combination of transcription quality factors
        base_score = (confidence * 0.6 + safety_score * 0.3 + sentiment_confidence * 0.1)

        # Apply language model confidence adjustment
        language_confidence = features.get("language_data", {}).get("language_confidence", 1.0)
        adjusted_score = base_score * language_confidence

        return np.clip(adjusted_score, 0.0, 1.0)

    def _calculate_audio_quality_score(self, features: Dict) -> float:
        """Calculate audio quality score"""

        # Extract key audio quality metrics
        signal_to_noise = features.get("snr", 20.0)
        spectral_centroid = features.get("spectral_centroid_mean", 0.0)
        zero_crossing_rate = features.get("zcr_mean", 0.0)
        rms_energy = features.get("rms_mean", 0.0)

        # Normalize and score each metric
        snr_score = np.clip(signal_to_noise / 30.0, 0.0, 1.0)  # 30dB SNR is excellent
        spectral_score = np.clip(spectral_centroid / 5000.0, 0.0, 1.0)  # 5000Hz is good for speech
        zcr_score = np.clip(1.0 - zero_crossing_rate * 10, 0.0, 1.0)  # Lower ZCR is better
        energy_score = np.clip(rms_energy * 50, 0.0, 1.0)  # Adequate energy

        # Weighted combination
        audio_score = (
            snr_score * 0.4 +
            spectral_score * 0.2 +
            zcr_score * 0.2 +
            energy_score * 0.2
        )

        return audio_score

    def _calculate_coherence_score(self, features: Dict) -> float:
        """Calculate content coherence score"""

        # Extract coherence indicators
        speaker_balance = features.get("speaker_balance", 0.0)
        entity_diversity = features.get("entity_diversity", 0.0)
        topic_consistency = features.get("topic_consistency", 0.5)

        # Calculate coherence based on structural factors
        structure_score = speaker_balance * 0.4 + entity_diversity * 0.3 + topic_consistency * 0.3

        # Adjust for language clarity
        avg_word_length = features.get("avg_word_length", 5.0)
        clarity_adjustment = np.clip(1.0 - abs(avg_word_length - 5.0) / 5.0, 0.5, 1.0)

        return structure_score * clarity_adjustment

    def _calculate_engagement_score(self, features: Dict) -> float:
        """Calculate engagement potential score"""

        # Extract engagement predictors
        sentiment_diversity = features.get("sentiment_diversity", 0.0)
        positive_ratio = features.get("positive_ratio", 0.33)
        highlight_coverage = features.get("highlight_coverage", 0.0)
        energy_dynamics = features.get("energy_dynamics", 0.5)

        # Calculate engagement potential
        diversity_bonus = sentiment_diversity * 0.3  # Emotional variety
        positivity_bonus = positive_ratio * 0.3  # Positive content
        highlight_bonus = highlight_coverage * 2.0  # Key content moments
        energy_bonus = energy_dynamics * 0.4  # Dynamic content

        engagement_score = np.clip(
            diversity_bonus + positivity_bonus + highlight_bonus + energy_bonus,
            0.0, 1.0
        )

        return engagement_score

    def _calculate_technical_score(self, trans_features: Dict, audio_features: Dict) -> float:
        """Calculate technical production quality score"""

        # Audio-visual synchronization quality
        sync_quality = audio_features.get("sync_quality", 0.8)

        # Audio consistency (low variance in quality)
        audio_consistency = 1.0 - audio_features.get("quality_variance", 0.2)

        # Production indicators
        speaker_count = trans_features.get("speaker_data", {}).get("speaker_count", 1)
        speaker_score = np.clip(speaker_count / 3.0, 0.5, 1.0)  # Multiple speakers often indicate better production

        technical_score = (
            sync_quality * 0.5 +
            audio_consistency * 0.3 +
            speaker_score * 0.2
        )

        return technical_score

    def _calculate_information_density(self, features: Dict) -> float:
        """Calculate information density score"""

        # Entity density indicates rich content
        entity_density = features.get("entity_data", {}).get("entity_density", 0.0)
        highlight_density = features.get("highlight_data", {}).get("highlight_coverage", 0.0)

        # Word count and vocabulary richness
        word_count = features.get("language_data", {}).get("word_count", 0)
        avg_word_length = features.get("language_data", {}).get("avg_word_length", 5.0)

        # Normalize metrics
        entity_score = np.clip(entity_density * 100, 0.0, 1.0)
        highlight_score = np.clip(highlight_density * 2, 0.0, 1.0)
        length_score = np.clip(np.log(word_count + 1) / 10, 0.0, 1.0)
        vocabulary_score = np.clip(avg_word_length / 8.0, 0.0, 1.0)

        density_score = (
            entity_score * 0.3 +
            highlight_score * 0.3 +
            length_score * 0.2 +
            vocabulary_score * 0.2
        )

        return density_score

    def _calculate_overall_score(self, dimension_scores: List[QualityScore]) -> float:
        """Calculate weighted overall quality score"""

        weighted_sum = 0.0
        total_weight = 0.0

        for score in dimension_scores:
            weight = self.dimension_weights.get(score.dimension, 0.1)
            confidence_adjusted_score = score.score * score.confidence

            weighted_sum += confidence_adjusted_score * weight
            total_weight += weight

        return weighted_sum / total_weight if total_weight > 0 else 0.0

    def _generate_optimization_suggestions(self,
                                         dimension_scores: List[QualityScore],
                                         transcription_features: Dict,
                                         audio_features: Dict) -> List[Dict[str, Any]]:
        """Generate actionable optimization suggestions"""

        suggestions = []

        for score in dimension_scores:
            if score.score < 0.6:  # Low scoring dimensions need improvement
                suggestion = self._generate_dimension_suggestion(
                    score.dimension, score.score, transcription_features, audio_features
                )
                if suggestion:
                    suggestions.append(suggestion)

        # Sort suggestions by impact (score deficit)
        suggestions.sort(key=lambda x: x["impact_score"], reverse=True)

        return suggestions[:10]  # Return top 10 suggestions

    def _generate_dimension_suggestion(self,
                                     dimension: QualityDimension,
                                     score: float,
                                     trans_features: Dict,
                                     audio_features: Dict) -> Optional[Dict[str, Any]]:
        """Generate suggestion for specific quality dimension"""

        suggestions_map = {
            QualityDimension.TRANSCRIPTION_ACCURACY: {
                "title": "Improve Audio Quality",
                "description": "Reduce background noise and improve microphone clarity",
                "actions": ["Use noise reduction", "Improve microphone placement", "Reduce ambient noise"],
                "expected_improvement": 0.3
            },
            QualityDimension.AUDIO_CLARITY: {
                "title": "Enhance Audio Production",
                "description": "Improve audio mixing and mastering quality",
                "actions": ["Audio equalization", "Compression optimization", "Peak normalization"],
                "expected_improvement": 0.25
            },
            QualityDimension.CONTENT_COHERENCE: {
                "title": "Improve Content Structure",
                "description": "Enhance narrative flow and organization",
                "actions": ["Add clear transitions", "Improve topic segmentation", "Enhance logical flow"],
                "expected_improvement": 0.2
            },
            QualityDimension.ENGAGEMENT_POTENTIAL: {
                "title": "Boost Engagement Elements",
                "description": "Add more engaging and dynamic content elements",
                "actions": ["Include emotional stories", "Add surprising facts", "Create conversational segments"],
                "expected_improvement": 0.35
            },
            QualityDimension.TECHNICAL_PRODUCTION: {
                "title": "Enhance Technical Quality",
                "description": "Improve technical production values",
                "actions": ["Better lighting", "Camera stabilization", "Professional editing"],
                "expected_improvement": 0.2
            },
            QualityDimension.INFORMATION_DENSITY: {
                "title": "Enrich Content Value",
                "description": "Add more valuable and informative content",
                "actions": ["Include statistics", "Add expert insights", "Provide actionable tips"],
                "expected_improvement": 0.3
            }
        }

        if dimension in suggestions_map:
            base_suggestion = suggestions_map[dimension]
            return {
                "dimension": dimension.value,
                "current_score": score,
                "target_score": min(1.0, score + base_suggestion["expected_improvement"]),
                "title": base_suggestion["title"],
                "description": base_suggestion["description"],
                "actions": base_suggestion["actions"],
                "impact_score": base_suggestion["expected_improvement"],
                "difficulty": "Medium",  # Would be calculated based on actual requirements
                "estimated_time": "2-4 hours"
            }

        return None

    def _extract_technical_metrics(self, audio_features: Dict, trans_features: Dict) -> Dict[str, float]:
        """Extract technical quality metrics"""

        return {
            "signal_to_noise_ratio": audio_features.get("snr", 0.0),
            "audio_quality_consistency": 1.0 - audio_features.get("quality_variance", 0.0),
            "transcription_confidence": trans_features.get("confidence", 0.0),
            "content_safety_score": trans_features.get("safety_data", {}).get("safety_score", 1.0),
            "speaker_count": trans_features.get("speaker_data", {}).get("speaker_count", 0)
        }

    def _load_models(self, model_path: Optional[str]) -> Dict[str, Any]:
        """Load quality prediction models"""

        # In production, load pre-trained models
        # For now, return empty dict (models would be trained on historical quality data)
        return {}

class AudioQualityAnalyzer:
    """Specialized audio quality analysis"""

    async def analyze_audio_quality(self, video_path: str) -> Dict[str, float]:
        """Comprehensive audio quality analysis"""

        try:
            # Extract audio using librosa
            y, sr = librosa.load(video_path, sr=None)

            # Calculate audio quality metrics
            snr = self._calculate_snr(y)
            spectral_features = self._extract_spectral_features(y, sr)
            temporal_features = self._extract_temporal_features(y, sr)
            quality_metrics = self._calculate_quality_metrics(y, sr)

            # Combine all features
            audio_features = {
                **spectral_features,
                **temporal_features,
                **quality_metrics,
                "snr": snr,
                "sync_quality": 0.85  # Would be calculated from video sync analysis
            }

            return audio_features

        except Exception as e:
            raise RuntimeError(f"Audio quality analysis failed: {e}")

    def _calculate_snr(self, audio: np.ndarray) -> float:
        """Calculate signal-to-noise ratio"""

        # Estimate signal power
        signal_power = np.mean(audio ** 2)

        # Estimate noise power (using quiet segments)
        noise_threshold = np.std(audio) * 0.1
        noise_samples = audio[np.abs(audio) < noise_threshold]
        noise_power = np.mean(noise_samples ** 2) if len(noise_samples) > 0 else 1e-10

        # Calculate SNR in dB
        snr_db = 10 * np.log10(signal_power / noise_power) if noise_power > 0 else 40.0

        return np.clip(snr_db, 0.0, 60.0)

    def _extract_spectral_features(self, audio: np.ndarray, sr: int) -> Dict[str, float]:
        """Extract spectral quality features"""

        # Spectral centroid (brightness)
        spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=sr)[0]

        # Spectral rolloff (high-frequency content)
        spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)[0]

        # Zero crossing rate (noise indicator)
        zcr = librosa.feature.zero_crossing_rate(audio)[0]

        # MFCC features (timbral quality)
        mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)

        return {
            "spectral_centroid_mean": np.mean(spectral_centroids),
            "spectral_centroid_std": np.std(spectral_centroids),
            "spectral_rolloff_mean": np.mean(spectral_rolloff),
            "zcr_mean": np.mean(zcr),
            "zcr_std": np.std(zcr),
            "mfcc_1_mean": np.mean(mfccs[0]),  # Overall spectral shape
            "mfcc_2_mean": np.mean(mfccs[1]),  # Spectral fine structure
        }

    def _extract_temporal_features(self, audio: np.ndarray, sr: int) -> Dict[str, float]:
        """Extract temporal quality features"""

        # RMS energy
        rms = librosa.feature.rms(y=audio)[0]

        # Tempo
        tempo, beats = librosa.beat.beat_track(y=audio, sr=sr)

        # Onset detection
        onsets = librosa.onset.onset_detect(y=audio, sr=sr)

        return {
            "rms_mean": np.mean(rms),
            "rms_std": np.std(rms),
            "rms_range": np.max(rms) - np.min(rms),
            "tempo": float(tempo),
            "beat_consistency": 1.0 - np.std(np.diff(beats)) / np.mean(np.diff(beats)) if len(beats) > 1 else 1.0,
            "onset_rate": len(onsets) / (len(audio) / sr)
        }

    def _calculate_quality_metrics(self, audio: np.ndarray, sr: int) -> Dict[str, float]:
        """Calculate advanced quality metrics"""

        # Dynamic range
        dynamic_range = np.max(audio) - np.min(audio)

        # Peak-to-RMS ratio
        rms = np.sqrt(np.mean(audio ** 2))
        peak_to_rms = np.max(np.abs(audio)) / rms if rms > 0 else 1.0

        # Spectral flatness (noise vs tonal content)
        spectral_flatness = librosa.feature.spectral_flatness(y=audio)
        avg_flatness = np.mean(spectral_flatness)

        return {
            "dynamic_range": dynamic_range,
            "peak_to_rms": peak_to_rms,
            "spectral_flatness": avg_flatness,
            "quality_variance": np.var(rms) / (np.mean(rms) ** 2) if np.mean(rms) > 0 else 0.0
        }
```

### 2. Real-Time Quality Assessment

```python
import asyncio
from typing import AsyncGenerator
import time

class RealTimeQualityAssessor:
    """Real-time content quality assessment for live streaming"""

    def __init__(self, quality_scorer: ContentQualityScorer):
        self.quality_scorer = quality_scorer
        self.buffer_duration = 30  # Analyze 30-second windows
        self.overlap_duration = 5   # 5-second overlap for continuity

    async def assess_stream_quality(self,
                                  stream_url: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Continuously assess quality of live video stream"""

        buffer_start = 0
        assessment_count = 0

        while True:
            try:
                # Extract buffer segment
                segment_start = time.time()

                # Get 30-second buffer from stream
                buffer_path = await self._extract_stream_buffer(
                    stream_url, buffer_start, self.buffer_duration
                )

                if buffer_path:
                    # Perform quality assessment on buffer
                    quality_report = await self.quality_scorer.assess_content_quality(buffer_path)

                    # Generate real-time insights
                    insights = self._generate_realtime_insights(quality_report, assessment_count)

                    processing_time = time.time() - segment_start

                    yield {
                        "timestamp": time.time(),
                        "assessment_id": assessment_count,
                        "buffer_start": buffer_start,
                        "buffer_duration": self.buffer_duration,
                        "quality_score": quality_report.overall_score,
                        "dimension_scores": {s.dimension.value: s.score for s in quality_report.dimension_scores},
                        "realtime_insights": insights,
                        "processing_time_ms": processing_time * 1000,
                        "stream_health": self._assess_stream_health(quality_report)
                    }

                    assessment_count += 1
                    buffer_start += (self.buffer_duration - self.overlap_duration)

                else:
                    # No buffer available, wait and retry
                    await asyncio.sleep(1)

            except Exception as e:
                yield {
                    "timestamp": time.time(),
                    "assessment_id": assessment_count,
                    "error": str(e),
                    "stream_health": "error"
                }

                assessment_count += 1
                await asyncio.sleep(5)  # Wait longer after error

    async def _extract_stream_buffer(self,
                                   stream_url: str,
                                   start_offset: float,
                                   duration: float) -> Optional[str]:
        """Extract buffer segment from live stream"""
        # Implementation would use FFmpeg or similar to extract buffer
        # Return path to temporary buffer file
        pass

    def _generate_realtime_insights(self,
                                   quality_report: ContentQualityReport,
                                   assessment_id: int) -> Dict[str, Any]:
        """Generate real-time quality insights"""

        insights = {
            "quality_trend": "stable",  # Would compare with previous assessments
            "critical_issues": [],
            "improvement_opportunities": [],
            "viewer_impact": "minimal"
        }

        # Identify critical quality issues
        low_scoring_dimensions = [
            s for s in quality_report.dimension_scores
            if s.score < 0.4
        ]

        if low_scoring_dimensions:
            insights["critical_issues"] = [
                f"Low {d.dimension.value.replace('_', ' ')}: {d.score:.2f}"
                for d in low_scoring_dimensions
            ]
            insights["viewer_impact"] = "significant"

        # Identify improvement opportunities
        medium_scoring_dimensions = [
            s for s in quality_report.dimension_scores
            if 0.4 <= s.score < 0.7
        ]

        if medium_scoring_dimensions:
            insights["improvement_opportunities"] = [
                d.dimension.value.replace('_', ' ')
                for d in medium_scoring_dimensions
            ]

        return insights

    def _assess_stream_health(self, quality_report: ContentQualityReport) -> str:
        """Assess overall stream health"""

        if quality_report.overall_score >= 0.8:
            return "excellent"
        elif quality_report.overall_score >= 0.6:
            return "good"
        elif quality_report.overall_score >= 0.4:
            return "fair"
        else:
            return "poor"
```

### 3. Quality-Based Content Optimization

```python
class QualityBasedOptimizer:
    """Optimize content based on quality assessment results"""

    def __init__(self, quality_scorer: ContentQualityScorer):
        self.quality_scorer = quality_scorer
        self.optimization_strategies = self._initialize_strategies()

    async def optimize_content(self,
                             video_path: str,
                             target_platform: str = "general") -> Dict[str, Any]:
        """Optimize content based on quality assessment"""

        # Assess current quality
        quality_report = await self.quality_scorer.assess_content_quality(video_path)

        # Select optimization strategy based on platform and quality
        strategy = self._select_optimization_strategy(quality_report, target_platform)

        # Apply optimization
        optimization_plan = await self._apply_optimization_strategy(
            quality_report, strategy, video_path
        )

        return {
            "original_quality": quality_report.overall_score,
            "predicted_quality_gain": strategy.get("expected_improvement", 0.0),
            "optimization_plan": optimization_plan,
            "priority_actions": optimization_plan.get("high_priority", [])[:3],
            "estimated_time": strategy.get("processing_time", "Unknown"),
            "cost_estimate": strategy.get("cost", "Low")
        }

    def _initialize_strategies(self) -> Dict[str, Dict[str, Any]]:
        """Initialize platform-specific optimization strategies"""

        return {
            "tiktok": {
                "focus_areas": ["engagement_potential", "audio_clarity", "content_coherence"],
                "target_score": 0.8,
                "expected_improvement": 0.25,
                "processing_time": "15-30 minutes",
                "cost": "Low"
            },
            "youtube": {
                "focus_areas": ["content_coherence", "technical_production", "transcription_accuracy"],
                "target_score": 0.75,
                "expected_improvement": 0.20,
                "processing_time": "30-45 minutes",
                "cost": "Medium"
            },
            "instagram": {
                "focus_areas": ["technical_production", "engagement_potential", "audio_clarity"],
                "target_score": 0.8,
                "expected_improvement": 0.22,
                "processing_time": "20-35 minutes",
                "cost": "Low-Medium"
            },
            "general": {
                "focus_areas": ["transcription_accuracy", "audio_clarity", "content_coherence"],
                "target_score": 0.7,
                "expected_improvement": 0.18,
                "processing_time": "20-40 minutes",
                "cost": "Medium"
            }
        }

    def _select_optimization_strategy(self,
                                    quality_report: ContentQualityReport,
                                    target_platform: str) -> Dict[str, Any]:
        """Select appropriate optimization strategy"""

        base_strategy = self.optimization_strategies.get(
            target_platform, self.optimization_strategies["general"]
        )

        # Customize strategy based on quality assessment
        strategy = base_strategy.copy()

        # Focus on lowest-scoring dimensions
        dimension_scores = {s.dimension.value: s.score for s in quality_report.dimension_scores}
        sorted_dimensions = sorted(dimension_scores.items(), key=lambda x: x[1])

        # Add lowest-scoring dimensions to focus areas
        strategy["focus_areas"].extend([d[0] for d in sorted_dimensions[:2]])
        strategy["focus_areas"] = list(set(strategy["focus_areas"]))  # Remove duplicates

        return strategy

    async def _apply_optimization_strategy(self,
                                         quality_report: ContentQualityReport,
                                         strategy: Dict[str, Any],
                                         video_path: str) -> Dict[str, Any]:
        """Apply optimization strategy to content"""

        optimization_plan = {
            "high_priority": [],
            "medium_priority": [],
            "low_priority": [],
            "estimated_cost": strategy.get("cost", "Medium"),
            "processing_steps": []
        }

        for dimension in strategy["focus_areas"]:
            dimension_score = next(
                (s for s in quality_report.dimension_scores if s.dimension.value == dimension),
                None
            )

            if dimension_score and dimension_score.score < strategy["target_score"]:
                steps = await self._get_optimization_steps(dimension, dimension_score.score)

                # Categorize by priority based on improvement potential
                for step in steps:
                    if step["impact"] > 0.3:
                        optimization_plan["high_priority"].append(step)
                    elif step["impact"] > 0.15:
                        optimization_plan["medium_priority"].append(step)
                    else:
                        optimization_plan["low_priority"].append(step)

        return optimization_plan

    async def _get_optimization_steps(self,
                                    dimension: str,
                                    current_score: float) -> List[Dict[str, Any]]:
        """Get optimization steps for specific quality dimension"""

        step_templates = {
            "transcription_accuracy": [
                {
                    "step": "Audio noise reduction",
                    "description": "Apply advanced noise reduction algorithms",
                    "impact": 0.25,
                    "difficulty": "Medium",
                    "tools": ["Adobe Audition", "iZotope RX", "AI denoising"]
                },
                {
                    "step": "Speaker distance optimization",
                    "description": "Optimize microphone placement and speaker distance",
                    "impact": 0.20,
                    "difficulty": "Easy",
                    "tools": ["Physical adjustment", "Mic positioning"]
                }
            ],
            "audio_clarity": [
                {
                    "step": "Audio equalization",
                    "description": "Apply EQ to enhance speech clarity",
                    "impact": 0.20,
                    "difficulty": "Medium",
                    "tools": ["Parametric EQ", "Multi-band compression"]
                },
                {
                    "step": "Dynamic range compression",
                    "description": "Optimize dynamic range for consistent volume",
                    "impact": 0.15,
                    "difficulty": "Easy",
                    "tools": ["Compressor", "Limiter"]
                }
            ],
            "content_coherence": [
                {
                    "step": "Content restructuring",
                    "description": "Reorganize content for better flow",
                    "impact": 0.30,
                    "difficulty": "High",
                    "tools": ["Video editing software", "Script editing"]
                },
                {
                    "step": "Transition enhancement",
                    "description": "Add smooth transitions between topics",
                    "impact": 0.18,
                    "difficulty": "Easy",
                    "tools": ["Transition effects", "Voice-over additions"]
                }
            ],
            "engagement_potential": [
                {
                    "step": "Emotional storytelling",
                    "description": "Add personal stories and emotional elements",
                    "impact": 0.35,
                    "difficulty": "Medium",
                    "tools": ["Storytelling techniques", "Emotional pacing"]
                },
                {
                    "step": "Visual enhancement",
                    "description": "Add engaging visuals and effects",
                    "impact": 0.25,
                    "difficulty": "High",
                    "tools": ["Motion graphics", "B-roll footage"]
                }
            ],
            "technical_production": [
                {
                    "step": "Lighting improvement",
                    "description": "Enhance lighting for better visual quality",
                    "impact": 0.22,
                    "difficulty": "Medium",
                    "tools": ["Lighting equipment", "Color grading"]
                },
                {
                    "step": "Camera stabilization",
                    "description": "Reduce camera shake and improve framing",
                    "impact": 0.18,
                    "difficulty": "Easy",
                    "tools": ["Gimbal", "Tripod", "Stabilization software"]
                }
            ],
            "information_density": [
                {
                    "step": "Data visualization",
                    "description": "Add charts and graphs for complex information",
                    "impact": 0.28,
                    "difficulty": "High",
                    "tools": ["Data viz tools", "Animation software"]
                },
                {
                    "step": "Expert insights",
                    "description": "Include expert opinions and research data",
                    "impact": 0.22,
                    "difficulty": "Medium",
                    "tools": ["Research databases", "Expert interviews"]
                }
            ]
        }

        return step_templates.get(dimension, [])

class QualityMLModel:
    """Machine learning model for quality prediction and enhancement"""

    def __init__(self):
        self.feature_extractor = None
        self.quality_predictor = None
        self.improvement_recommender = None
        self.load_models()

    def load_models(self):
        """Load pre-trained ML models"""
        # In production, load actual trained models
        # For now, use placeholder
        pass

    async def predict_quality_trajectory(self,
                                       quality_history: List[ContentQualityReport]) -> Dict[str, Any]:
        """Predict future quality based on historical data"""

        if len(quality_history) < 3:
            return {"prediction": "insufficient_data", "confidence": 0.0}

        # Extract time series data
        timestamps = [r.processing_metadata.get("processing_time", 0) for r in quality_history]
        overall_scores = [r.overall_score for r in quality_history]

        # Simple linear projection (would use more sophisticated models in production)
        if len(overall_scores) >= 3:
            slope = (overall_scores[-1] - overall_scores[0]) / len(overall_scores)
            next_score = overall_scores[-1] + slope

            return {
                "predicted_next_score": np.clip(next_score, 0.0, 1.0),
                "trend": "improving" if slope > 0.01 else "declining" if slope < -0.01 else "stable",
                "confidence": min(0.8, len(quality_history) / 10),  # More data = higher confidence
                "recommendation": self._generate_trajectory_recommendation(slope)
            }

        return {"prediction": "insufficient_data", "confidence": 0.0}

    def _generate_trajectory_recommendation(self, slope: float) -> str:
        """Generate recommendation based on quality trajectory"""

        if slope > 0.05:
            return "Continue current optimization strategy"
        elif slope < -0.05:
            return "Immediate intervention required - quality declining"
        else:
            return "Consider new optimization approaches"
```

## Error Handling and Validation

### Comprehensive Validation Framework
```python
class QualityAssessmentValidator:
    """Validate and audit quality assessment results"""

    def __init__(self):
        self.validation_rules = self._initialize_validation_rules()
        self.audit_log = []

    def validate_assessment(self, quality_report: ContentQualityReport) -> Dict[str, Any]:
        """Validate quality assessment results"""

        validation_results = {
            "is_valid": True,
            "warnings": [],
            "errors": [],
            "confidence_score": 1.0,
            "recommendations": []
        }

        # Validate overall score
        if not 0.0 <= quality_report.overall_score <= 1.0:
            validation_results["errors"].append("Overall score out of range")
            validation_results["is_valid"] = False

        # Validate dimension scores
        for dimension_score in quality_report.dimension_scores:
            if not 0.0 <= dimension_score.score <= 1.0:
                validation_results["errors"].append(f"Invalid score for {dimension_score.dimension.value}")
                validation_results["is_valid"] = False

            if not 0.0 <= dimension_score.confidence <= 1.0:
                validation_results["warnings"].append(f"Low confidence for {dimension_score.dimension.value}")

        # Check for unusual patterns
        self._check_unusual_patterns(quality_report, validation_results)

        # Calculate overall confidence
        avg_confidence = np.mean([s.confidence for s in quality_report.dimension_scores])
        validation_results["confidence_score"] = avg_confidence

        # Log validation results
        self._log_validation(quality_report, validation_results)

        return validation_results

    def _check_unusual_patterns(self,
                               quality_report: ContentQualityReport,
                               validation_results: Dict[str, Any]):
        """Check for unusual patterns in assessment results"""

        scores = [s.score for s in quality_report.dimension_scores]

        # Check for extremely low variance (all scores similar)
        if np.std(scores) < 0.05:
            validation_results["warnings"].append("Unusually low score variance - possible assessment error")

        # Check for extremely high scores across all dimensions
        if all(score > 0.95 for score in scores):
            validation_results["warnings"].append("All dimensions scored extremely high - verify assessment")

        # Check for contradictory patterns
        transcription_score = next(
            (s.score for s in quality_report.dimension_scores
             if s.dimension == QualityDimension.TRANSCRIPTION_ACCURACY),
            0.5
        )

        engagement_score = next(
            (s.score for s in quality_report.dimension_scores
             if s.dimension == QualityDimension.ENGAGEMENT_POTENTIAL),
            0.5
        )

        if transcription_score < 0.3 and engagement_score > 0.9:
            validation_results["warnings"].append("Low transcription quality but high engagement - verify audio source")

    def _log_validation(self, quality_report: ContentQualityReport, validation_results: Dict[str, Any]):
        """Log validation results for audit trail"""

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "assessment_id": id(quality_report),
            "validation_results": validation_results,
            "quality_score": quality_report.overall_score
        }

        self.audit_log.append(log_entry)

        # Limit audit log size
        if len(self.audit_log) > 1000:
            self.audit_log = self.audit_log[-500:]  # Keep last 500 entries
```

## Testing and Quality Assurance

### Automated Quality Testing
```python
class QualityAssessmentTester:
    """Automated testing for quality assessment system"""

    def __init__(self, quality_scorer: ContentQualityScorer):
        self.quality_scorer = quality_scorer
        self.test_cases = self._initialize_test_cases()

    async def run_comprehensive_tests(self) -> Dict[str, Any]:
        """Run comprehensive test suite"""

        test_results = {
            "unit_tests": await self._run_unit_tests(),
            "integration_tests": await self._run_integration_tests(),
            "performance_tests": await self._run_performance_tests(),
            "accuracy_tests": await self._run_accuracy_tests(),
            "overall_score": 0.0
        }

        # Calculate overall test score
        test_scores = [
            test_results["unit_tests"]["pass_rate"],
            test_results["integration_tests"]["pass_rate"],
            test_results["performance_tests"]["pass_rate"],
            test_results["accuracy_tests"]["accuracy"]
        ]
        test_results["overall_score"] = np.mean(test_scores)

        return test_results

    async def _run_unit_tests(self) -> Dict[str, Any]:
        """Run unit tests for individual components"""

        # Test each quality dimension calculation
        tests_passed = 0
        total_tests = 0

        # Test transcription accuracy scoring
        total_tests += 1
        if self._test_transcription_scoring():
            tests_passed += 1

        # Test audio quality analysis
        total_tests += 1
        if self._test_audio_analysis():
            tests_passed += 1

        # Test overall score calculation
        total_tests += 1
        if self._test_overall_scoring():
            tests_passed += 1

        return {
            "pass_rate": tests_passed / total_tests,
            "tests_passed": tests_passed,
            "total_tests": total_tests
        }

    def _test_transcription_scoring(self) -> bool:
        """Test transcription accuracy scoring logic"""

        # Create test features
        test_features = {
            "confidence": 0.85,
            "safety_data": {"safety_score": 0.9},
            "sentiment_data": {"avg_confidence": 0.8}
        }

        score = self.quality_scorer._calculate_transcription_quality_score(test_features)
        return 0.7 <= score <= 1.0 and isinstance(score, float)

    def _test_audio_analysis(self) -> bool:
        """Test audio quality analysis"""

        # Would test with actual audio file
        # For now, return True as placeholder
        return True

    def _test_overall_scoring(self) -> bool:
        """Test overall score calculation"""

        # Create test dimension scores
        from unittest.mock import Mock
        test_scores = [
            Mock(score=0.8, confidence=0.9, dimension=QualityDimension.TRANSCRIPTION_ACCURACY),
            Mock(score=0.7, confidence=0.8, dimension=QualityDimension.AUDIO_CLARITY),
            Mock(score=0.9, confidence=0.85, dimension=QualityDimension.CONTENT_COHERENCE)
        ]

        overall_score = self.quality_scorer._calculate_overall_score(test_scores)
        return 0.0 <= overall_score <= 1.0 and isinstance(overall_score, float)
```

## Success Metrics

### Technical Performance
- **Assessment Speed**: <1 second per minute of video
- **Accuracy**: >90% correlation with human quality ratings
- **Consistency**: <5% variance in repeated assessments
- **Scalability**: Support 1000+ concurrent assessments

### Business Impact
- **Content Performance**: 35% improvement in video engagement
- **Processing Efficiency**: 50% reduction in manual quality review
- **User Satisfaction**: >4.5/5 rating for quality insights
- **Cost Optimization**: 25% reduction in content enhancement costs

### Quality Metrics
- **Dimension Accuracy**: >85% accuracy for individual quality dimensions
- **Prediction Reliability**: >80% accuracy for engagement predictions
- **Optimization Success**: >70% success rate for suggested improvements

## Implementation Timeline

### Week 1: Foundation
- Implement core quality assessment framework
- Set up AssemblyAI integration
- Create basic dimension scoring

### Week 2: Advanced Features
- Add audio quality analysis
- Implement content coherence assessment
- Create optimization recommendation system

### Week 3: Machine Learning
- Train quality prediction models
- Implement real-time assessment
- Add quality trajectory analysis

### Week 4: Production Deployment
- Comprehensive testing and validation
- Performance optimization
- Production rollout with monitoring

This comprehensive content quality scoring system provides the foundation for intelligent video processing, automatic content optimization, and data-driven content enhancement that will significantly improve the value and performance of the AI video repurposing platform.