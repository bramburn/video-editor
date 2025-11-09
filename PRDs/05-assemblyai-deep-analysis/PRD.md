# PRD 05: Assembly.ai Deep Analysis

## 1. Title & Overview

**Project:** AI Video Repurposing Platform - Assembly.ai Deep Analysis
**Summary:** This sprint enables Assembly.ai's advanced features including auto-chapters, sentiment analysis, and PII redaction. It builds upon the transcription foundation to provide AI-powered content understanding and chapter-based video organization.
**Dependencies:** PRD 01: Environment & API Setup, PRD 02: Video Ingestion & Basic Resizing, PRD 03: Transcript-Driven Scene Detection

## 2. Goals & Success Metrics

**Business Objectives:**
- Leverage Assembly.ai's AI-powered content analysis for intelligent video organization
- Implement automatic chapter detection to improve content navigation
- Add sentiment analysis for emotional content identification
- Enable PII redaction for privacy compliance
- Create chapter-to-highlight mapping for better clip generation

**Developer & System Success Metrics:**
- Auto-chapters detect 8-12 logical segments in 30-min video
- Sentiment scores correlate with manual excitement ratings (ρ >0.6)
- PII redaction works on 100% of phone numbers and emails
- Database queries return analysis in <100ms
- Chapter summaries generate first 3 sentences accurately
- Processing time <5 min for 30-min video with all features

## 3. User Personas

**David (Backend Developer):** Responsible for implementing Assembly.ai advanced features and database optimization.

**Sarah (Video Producer):** Creates educational content and needs automatic chapter detection for better organization and compliance.

**Alex (Content Creator):** Wants to understand audience engagement through sentiment analysis and needs PII protection for sensitive content.

## 4. Requirements Breakdown

| Phase | Sprint | User Story | Acceptance Criteria | Duration |
|---------|---------|-------------|-------------------|----------|
| **Phase 2: AI Intelligence** | **Sprint 5: Auto-Chapters Integration** | As David, I want to enable Assembly.ai auto-chapters feature so that I can automatically segment videos into logical sections. | 1. Auto-chapters are detected for 8-12 segments in 30-min video<br>2. Chapter boundaries align with natural content transitions<br>3. Chapter titles are generated automatically from content<br>4. Processing time <3 min for 30-min video<br>5. Chapter data is stored in PostgreSQL JSONB column | **2 Weeks** |
| | | As David, I want to extract sentiment analysis scores per chapter so that I can identify emotional content patterns. | 1. Sentiment scores are calculated for each chapter<br>2. Positive/negative sentiment is identified accurately<br>3. Sentiment trends are tracked across video duration<br>4. Processing time <2 min for 30-min video<br>5. Sentiment data enables content engagement analysis | |
| | | As Sarah, I want PII redaction options so that I can protect sensitive information in educational content. | 1. Phone numbers are detected and redacted automatically<br>2. Email addresses are identified and redacted automatically<br>3. PII redaction maintains video quality<br>4. Processing time <1 min for 30-min video<br>5. Redaction logs are maintained for compliance | |
| | | As Alex, I want chapter summary generator so that I can create quick previews of each section. | 1. First 3 sentences are extracted from each chapter<br>2. Summaries are concise and accurate<br>3. Processing time <30s for all chapters<br>4. Summaries are stored with chapter metadata<br>5. Summary generation works for 100+ chapters | |
| | | As David, I want to store all analysis in PostgreSQL JSONB column so that I can efficiently query and retrieve enriched metadata. | 1. All Assembly.ai features are stored in JSONB format<br>2. Database queries return analysis in <100ms<br>3. Indexes are created on video_id, timestamps, and sentiment<br>4. Processing time <5 min for 30-min video with all features<br>5. Storage efficiency improves by 60% with JSONB | |
| | | As David, I want to create chapter-to-highlight mapping system so that I can merge auto-chapters with highlight candidates for better clip generation. | 1. Auto-chapters are merged with audio peak data<br>2. Sentiment scores are used to rank chapters<br>3. Chapter boundaries are preserved in highlight mapping<br>4. Processing time <2 min for 30-min video<br>5. Top 3 chapters are prioritized in each segment | |

## 5. Timeline & Sprints

**Total Estimated Time:** 2 Weeks
**Sprint 5:** Assembly.ai Deep Analysis (2 Weeks)

## 6. Risks & Assumptions

**Assumptions:**
- Assembly.ai auto-chapters feature is available and reliable
- Transcripts are accurate enough for meaningful sentiment analysis
- Users understand sentiment analysis implications for content strategy
- PostgreSQL can handle JSONB data efficiently

**Risks:**
- Auto-chapters may not align with human-perceived segments
  - **Mitigation:** Provide manual override options and learning feedback
- Sentiment analysis may not reflect cultural nuances
  - **Mitigation:** Implement confidence scoring and user calibration
- PII redaction may be too aggressive and remove important content
  - **Mitigation:** Provide adjustable redaction levels and preview mode
- JSONB storage may impact database performance
  - **Mitigation:** Implement proper indexing and query optimization

## 7. Success Metrics

- Auto-chapters detect 8-12 logical segments in 30-min video
- Sentiment scores correlate with manual excitement ratings (ρ >0.6)
- PII redaction works on 100% of phone numbers and emails
- Database queries return analysis in <100ms
- Chapter summaries generate first 3 sentences accurately
- Processing time <5 min for 30-min video with all features
- Top 3 chapters are prioritized in each segment

## 8. Dependencies & Technical Requirements

**Previous PRDs:**
- PRD 01: Environment & API Setup (required for Assembly.ai integration)
- PRD 02: Video Ingestion & Basic Resizing (required for video processing)
- PRD 03: Transcript-Driven Scene Detection (required for transcription foundation)

**External APIs:**
- Assembly.ai API (auto-chapters, sentiment analysis, PII redaction)

**Python Libraries:**
- Assembly.ai SDK (advanced features)
- LangChain (AI workflow orchestration)
- PostgreSQL with JSONB support

**Database Requirements:**
- PostgreSQL with JSONB column for enriched metadata
- Indexes on video_id, timestamps, and sentiment
- Query optimization for complex JSONB operations

## Integration Points

This PRD enables subsequent functionality:
- PRD 06: Transcript-Driven B-Roll Engine (requires chapter-based organization)
- PRD 07: AI Metadata Generation (requires sentiment analysis)
- PRD 08: Auto Clipping Orchestration (requires chapter-aware highlight mapping)
- PRD 14: User Dashboard & Manual Overrides (extends analysis visualization)