# Dependencies: Assembly.ai Deep Analysis

## Previous PRDs
- PRD 01: Environment & API Setup (required for Assembly.ai integration)
- PRD 02: Video Ingestion & Basic Resizing (required for video processing)
- PRD 03: Transcript-Driven Scene Detection (required for transcription foundation)

## External APIs
- **Assembly.ai**: Advanced features including auto-chapters, sentiment analysis, and PII redaction

## Python Libraries
- **Assembly.ai SDK**: Advanced features for deep content analysis
- **LangChain**: AI workflow orchestration for complex analysis
- **PostgreSQL**: JSONB storage for enriched metadata

## System Requirements

### Development Environment
- Python 3.11+ with Assembly.ai SDK support
- Assembly.ai API key with advanced feature permissions
- PostgreSQL with JSONB column for complex metadata storage

### Production Infrastructure
- Assembly.ai account with sufficient quota for advanced features
- PostgreSQL database optimized for JSONB queries and indexing
- Sufficient storage for analysis results and metadata

## Data Processing Requirements
- Auto-chapters detection with configurable sensitivity
- Sentiment analysis with confidence scoring
- PII redaction with adjustable strictness levels
- Chapter summary generation with configurable length
- JSONB storage and retrieval with sub-100ms query performance

## Integration Points

This PRD enables subsequent functionality:
- PRD 06: Transcript-Driven B-Roll Engine (requires chapter-based organization)
- PRD 07: AI Metadata Generation (requires sentiment analysis)
- PRD 08: Auto Clipping Orchestration (requires chapter-aware content)
- PRD 14: User Dashboard & Manual Overrides (extends analysis visualization)

## Performance Requirements

### Analysis Speed
- Auto-chapters detection <3 min for 30-min video
- Sentiment analysis <2 min for 30-min video
- PII redaction processing <1 min for 30-min video
- Chapter summary generation <30s for all chapters

### Storage Efficiency
- JSONB storage <200MB for 30-min video with all features
- Query performance <100ms for complex metadata retrieval
- Analysis cache hit rate >85% for repeated content

## Security Requirements

### API Security
- Assembly.ai API key stored securely with advanced permissions
- Rate limiting for advanced feature calls
- Input validation for complex analysis requests
- Audit logging for all PII redaction operations

### Data Privacy
- Configurable PII redaction levels for different content types
- User consent management for advanced analysis
- Secure storage of sentiment data and chapter metadata
- Compliance with data protection regulations for enhanced content
- Audit trail for all PII redactions and modifications