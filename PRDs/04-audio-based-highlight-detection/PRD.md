# PRD 04: Audio-Based Highlight Detection

## 1. Title & Overview

**Project:** AI Video Repurposing Platform - Audio-Based Highlight Detection
**Summary:** This sprint implements rule-based highlight detection using RMS energy analysis and keyword scoring. It generates top 20 candidate timestamps (15-90s segments) without requiring AI models, providing a foundation for intelligent clipping.
**Dependencies:** PRD 01: Environment & API Setup, PRD 02: Video Ingestion & Basic Resizing, PRD 03: Transcript-Driven Scene Detection

## 2. Goals & Success Metrics

**Business Objectives:**
- Identify engaging content segments without expensive AI processing
- Provide manual override capabilities for highlight selection
- Establish baseline highlight detection for future AI enhancement
- Enable quick processing of long-form videos into candidate clips

**Developer & System Success Metrics:**
- Detect 20+ potential clips from 30-min video
- 70% of human-selected highlights appear in top 10 candidates
- Processing time <2 min for 30-min video
- All clips respect sentence boundaries
- Manual override UI allows highlight refinement

## 3. User Personas

**David (Backend Developer):** Responsible for implementing audio analysis algorithms and highlight scoring logic.

**Maria (Video Producer):** Creates long-form content and needs to quickly identify the most engaging segments for social media.

**Alex (Content Creator):** Wants automated highlight suggestions but needs manual control to select the best segments for different platforms.

## 4. Requirements Breakdown

| Phase | Sprint | User Story | Acceptance Criteria | Duration |
|---------|---------|-------------|-------------------|----------|
| **Phase 1: Foundation** | **Sprint 4: Audio Analysis Foundation** | As David, I want to implement RMS energy analysis using librosa so that I can identify audio peaks in videos. | 1. librosa extracts RMS energy from audio waveform<br>2. Energy peaks are identified with configurable thresholds<br>3. Processing time <30s for 30-min video<br>4. Energy analysis maintains audio quality<br>5. Results are stored for highlight scoring | **2 Weeks** |
| | | As David, I want to build keyword scoring system so that I can weight transcript nouns/verbs by frequency for highlight detection. | 1. spaCy extracts nouns and verbs from transcript<br>2. Frequency scoring algorithm weights important keywords<br>3. Keyword density is calculated per time segment<br>4. Processing time <10s for 5-min transcript<br>5. Scores are normalized for consistent comparison | |
| | | As David, I want to create simple highlight detection algorithm that combines energy spikes with keyword density. | 1. Algorithm combines RMS peaks + keyword density<br>2. Generates top 20 candidate timestamps (15-90s)<br>3. All candidates respect sentence boundaries<br>4. Confidence scores are calculated for each candidate<br>5. Processing time <1 min for 30-min video | |
| | | As Maria, I want manual highlight override UI so that I can review and adjust AI-selected highlights. | 1. Streamlit dashboard displays top 20 candidates<br>2. Users can adjust highlight boundaries manually<br>3. Candidates can be approved/rejected/modified<br>4. Override selections are saved for training data<br>5. UI updates highlight list in <2s | |
| | | As Alex, I want clip boundary smoothing so that I can avoid mid-sentence cuts in my highlights. | 1. Boundary detection identifies sentence endings<br>2. Clips are adjusted to nearest sentence boundaries<br>3. Processing time <5s for boundary smoothing<br>4. Audio sync is preserved after boundary adjustment<br>5. 95% of clips avoid mid-sentence cuts | |

## 5. Timeline & Sprints

**Total Estimated Time:** 2 Weeks
**Sprint 4:** Audio-Based Highlight Detection (2 Weeks)

## 6. Risks & Assumptions

**Assumptions:**
- Audio quality is sufficient for reliable RMS energy analysis
- Transcripts contain enough keywords for meaningful frequency analysis
- Users can identify engaging content segments better than rule-based algorithms
- Manual override UI provides sufficient control for highlight refinement

**Risks:**
- Rule-based detection may miss nuanced or context-dependent highlights
  - **Mitigation:** Provide manual override options and learning feedback loop
- Keyword frequency scoring may not reflect actual engagement
  - **Mitigation:** Implement confidence scoring and user feedback integration
- Audio quality issues may affect RMS energy analysis
  - **Mitigation:** Implement audio quality checks and user notifications
- Processing time may increase with very long videos
  - **Mitigation:** Implement progress tracking and time estimates

## 7. Success Metrics

- Detect 20+ potential clips from 30-min video
- 70% of human-selected highlights appear in top 10 candidates
- Processing time <2 min for 30-min video
- All clips respect sentence boundaries
- Manual override UI allows highlight refinement
- 95% of clips avoid mid-sentence cuts
- User satisfaction rating >3.5/5 for manual override experience

## 8. Dependencies & Technical Requirements

**Previous PRDs:**
- PRD 01: Environment & API Setup (required for all infrastructure)
- PRD 02: Video Ingestion & Basic Resizing (required for video processing)
- PRD 03: Transcript-Driven Scene Detection (required for transcripts and keyword analysis)

**Python Libraries:**
- librosa (audio analysis and RMS energy calculation)
- spaCy (NLP processing and keyword extraction)
- Streamlit (manual override dashboard UI)

**Audio Processing:**
- RMS energy analysis for peak detection
- Frequency-based keyword scoring
- Sentence boundary detection for clip smoothing

**UI Components:**
- Streamlit dashboard for highlight review
- Interactive timeline for manual adjustments
- Real-time preview of selected highlights

## Integration Points

This PRD enables subsequent functionality:
- PRD 05: Assembly.ai Deep Analysis (requires highlight candidate foundation)
- PRD 06: Transcript-Driven B-Roll Engine (requires text-to-video mapping)
- PRD 08: Auto Clipping Orchestration (requires highlight candidates)
- PRD 14: User Dashboard & Manual Overrides (extends manual override UI)