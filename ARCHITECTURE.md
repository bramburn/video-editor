# AI Video Repurposing Platform - Architecture Documentation

## Executive Summary

The AI Video Repurposing Platform is a **cloud-native, API-first** Python service that transforms long-form videos into platform-optimized social media clips. The architecture prioritizes **cost efficiency** (~$39 per 100 videos), **scalability**, and **minimal local ML dependencies** by leveraging external AI services for heavy computational tasks.

## Core Architecture Principles

### 1. API-First Design
- All functionality exposed via REST APIs
- Async processing with webhook callbacks
- Rate limiting and authentication built-in
- Comprehensive API documentation (Swagger/OpenAPI)

### 2. Cost-Optimized AI Integration
- Strategic use of external APIs vs. local processing
- Smart caching to reduce redundant API calls
- Token usage tracking and cost monitoring
- Fallback mechanisms for service outages

### 3. Deterministic Video Processing
- CPU-first video processing (MoviePy + FFmpeg)
- No GPU dependencies for core functionality
- Optional GPU acceleration for scaling (Sprint 15)
- Reproducible outputs with quality metrics

### 4. Transcript-Driven Workflows
- All video editing decisions based on transcript analysis
- Word-level timestamps for precise clipping
- Speaker diarization and sentiment analysis
- Semantic B-roll insertion based on content context

## Technology Stack

### Core Framework & Language
```
Python 3.11+ (Poetry package management)
FastAPI (async web framework)
Pydantic (data validation)
Celery + Redis (async job queue)
PostgreSQL (primary database + JSONB)
```

### Video Processing Layer
```
MoviePy (Python video editing)
FFmpeg-Python (video encoding)
OpenCV (computer vision - lightweight)
librosa (audio analysis)
```

### AI & ML Services
```
Assembly.ai (transcription + sentiment)
OpenAI GPT-4o-mini (metadata generation)
spaCy (local NLP - 40MB model)
LangChain (AI workflow orchestration)
```

### External APIs
```
Pexels API (stock footage)
Unsplash API (stock footage)
TikTok Content Posting API
Instagram Graph API
YouTube API v3
```

### Infrastructure & DevOps
```
Docker (containerization)
GitHub Actions (CI/CD)
Grafana (monitoring)
Azure/AWS (cloud hosting)
```

## System Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        A[Web Dashboard<br/>Streamlit] --> B[API Gateway<br/>FastAPI]
        C[Mobile Apps] --> B
        D[Third-party Integrations] --> B
    end

    subgraph "API Gateway Layer"
        B --> E[Authentication<br/>JWT + API Keys]
        B --> F[Rate Limiting<br/>10 req/min/user]
        B --> G[Request Validation<br/>Pydantic Models]
    end

    subgraph "Processing Layer"
        G --> H[Job Queue<br/>Celery + Redis]
        H --> I[Video Processing<br/>Workers]
        H --> J[AI Processing<br/>Workers]
    end

    subgraph "AI Services Layer"
        J --> K[Assembly.ai<br/>Transcription]
        J --> L[OpenAI<br/>Metadata Gen]
        J --> M[spaCy<br/>Local NLP]
        J --> N[Pexels/Unsplash<br/>B-Roll Search]
    end

    subgraph "Data Layer"
        I --> O[PostgreSQL<br/>Video Metadata]
        J --> O
        O --> P[Redis Cache<br/>API Responses]
        O --> Q[File Storage<br/>Videos + Clips]
    end

    subgraph "External Platforms"
        B --> R[TikTok API]
        B --> S[Instagram API]
        B --> T[YouTube API]
    end
```

## Component Architecture

### 1. API Gateway (Sprint 12)
**Purpose**: Central entry point for all client requests

**Components**:
- FastAPI application with async endpoints
- JWT authentication and API key management
- Request validation with Pydantic models
- Rate limiting (10 requests/min per user)
- Webhook system for job status notifications

**Key Endpoints**:
```
POST /api/v1/video/upload
GET  /api/v1/video/{job_id}/status
POST /api/v1/video/transcribe
POST /api/v1/video/generate-clips
POST /api/v1/video/export
POST /api/v1/publish
```

### 2. Video Processing Pipeline (Sprints 1-4)

#### Video Ingestion & Storage
```
Input Formats: MP4, MOV, AVI (max 2GB)
Storage: Cloud storage with CDN access
Processing: Async job queue with status tracking
```

#### Multi-Platform Resizing Engine
```
TikTok: 1080x1920 (9:16), unlimited duration
Reels: 1080x1920 (9:16), max 90s
Shorts: 1080x1920 (9:16), max 60s

Processing: Smart center-crop with face detection fallback
Quality: PSNR >35dB vs manual FFmpeg
```

#### Transcript-Driven Editing
```
Transcription: Assembly.ai (99% accuracy, word-level timestamps)
Speaker Diarization: Speaker 0, Speaker 1 tagging
Silence Detection: librosa-based (>1.5s pauses)
Filler Removal: "um", "uh", "like" with audio smoothing
```

### 3. AI Intelligence Layer (Sprints 5-8)

#### Content Analysis Engine
```
Auto-Chapters: Assembly.ai semantic segmentation
Sentiment Analysis: Per-chapter emotional scoring
Keyword Extraction: spaCy noun chunks + OpenAI expansion
Boring Segment Detection: Low energy + no keywords
```

#### B-Roll Insertion System
```
Keyword Generation: 3-5 terms per boring segment
Search Strategy: Pexels → Unsplash fallback
Caching Layer: Redis (top 10 clips per keyword)
Smart Timing: Overlay during detected boring segments
```

#### Metadata Generation Pipeline
```
Title Generation: 3 variants per clip (GPT-4o-mini)
Description Generator: Platform-specific tone adaptation
Hashtag Generator: Keywords + trending database
CTA Generator: Platform-appropriate call-to-actions
Emoji Suggestions: Sentiment-based emoji placement
```

### 4. Enhancement & Assembly Layer (Sprints 9-11)

#### Caption System
```
Rendering: Word-by-word using MoviePy timestamps
Platform Styles: TikTok (bold white), Reels (subtle), Shorts (high contrast)
Keyword Highlighting: Proper nouns, numbers, action verbs
Progress Bars: Animated progress for Shorts/Reels
```

#### Compositing Engine
```
B-Roll Timing: 2-5s overlays during boring segments
Transitions: Crossfade (0.3s), fade-to-black (0.5s)
Audio Ducking: -20dB reduction during overlays
Aspect Ratio: Platform-specific adaptation
Quality Checks: Duration, resolution, sync verification
```

#### Export System
```
Platform Profiles:
- TikTok: H.264, 6 Mbps, AAC 128kbps
- Reels: H.264, 5 Mbps, AAC 128kbps
- Shorts: VP9, 4 Mbps, AAC 128kbps

Optimization: <50MB per clip, thumbnail generation
Batch Export: 3 clips × 3 platforms in <6 min
```

### 5. Integration & Delivery Layer (Sprints 12-15)

#### Social Media Integration
```
Direct Publishing: OAuth 2.0 to all platforms
Scheduling: Optimal posting times (2PM-4PM local)
Rate Limiting: Platform-specific handling (25 posts/day)
Status Tracking: Pending, posted, failed, retry states
```

#### User Dashboard
```
Technology: Streamlit (low-code, fast development)
Features: Video upload, job monitoring, clip editing
Manual Override: Drag boundaries, reorder B-roll
Feedback Loop: User corrections improve AI choices
```

## Data Architecture

### Database Schema (PostgreSQL)

#### Core Tables
```sql
videos
- id, user_id, original_filename, duration, resolution
- status, created_at, updated_at, processing_config

transcripts
- video_id, content, word_timestamps, speaker_diarization
- sentiment_scores, auto_chapters, pii_flags

clips
- video_id, start_time, end_time, platform, confidence_score
- metadata_json, b_roll_clips, captions_json

jobs
- id, video_id, job_type, status, progress
- error_details, webhook_url, created_at

api_usage
- user_id, date, service, tokens_used, cost
- request_type, response_time, success
```

#### JSONB Usage
```sql
-- Rich metadata storage
clips.metadata_json = {
  "title_variants": ["Title 1", "Title 2", "Title 3"],
  "descriptions": {"tiktok": "...", "reels": "...", "shorts": "..."},
  "hashtags": ["#video", "#content", "#viral"],
  "cta_suggestions": ["Link in bio", "Follow for part 2"]
}

-- Transcript with timestamps
transcripts.word_timestamps = [
  {"word": "Hello", "start": 1.2, "end": 1.5, "speaker": 0},
  {"word": "world", "start": 1.6, "end": 1.9, "speaker": 0}
]
```

### Caching Strategy (Redis)

#### Cache Keys & TTL
```
transcript:{video_id}           - 7 days
b-roll:{keyword_hash}           - 30 days
metadata:{clip_hash}            - 24 hours
api_response:{endpoint_hash}    - 1 hour
rate_limit:{user_id}:{minute}   - 1 minute
```

#### Cache Invalidation
```
- Manual cache clearing for admin operations
- Automatic expiration based on TTL
- Version-based invalidation for schema changes
```

## Security Architecture

### Authentication & Authorization
```
JWT Tokens: 15-minute access, 7-day refresh
API Keys: Per-user rate limiting
OAuth 2.0: Social media platform integration
Role-Based Access: User, Admin, System
```

### Data Protection
```
Encryption: TLS 1.3 in transit, AES-256 at rest
PII Redaction: Optional automatic detection
API Key Management: Environment variables + Vault
Audit Logging: All data access logged
```

### Input Validation
```
File Upload: Max 2GB, MP4/MOV/AVI only
Rate Limiting: 10 requests/minute/user
Request Size: Max 10MB payload
Input Sanitization: All user inputs validated
```

## Performance & Scaling

### Horizontal Scaling
```
API Gateway: Load balancer + multiple instances
Processing Workers: Auto-scale based on queue length
Database: Read replicas for analytics queries
CDN: Video content distribution globally
```

### Performance Targets
```
Video Upload: <30s for 2GB file
Transcription: <3 min for 10-min video
Clip Generation: <15 min for 30-min video
API Latency: <1s for 95th percentile
Concurrent Users: 1000 simultaneous
```

### Cost Optimization
```
Batch Processing: Group similar operations
Smart Caching: 60% reduction in API calls
GPU Acceleration: Optional for scale (Sprint 15)
Cost Monitoring: Daily alerts >$10 spend
```

## Monitoring & Observability

### Metrics Collection
```
System Metrics: CPU, RAM, disk, network
Application Metrics: Request latency, error rates
Business Metrics: Videos processed, user engagement
Cost Metrics: API usage per video, monthly spend
```

### Alerting
```
System Health: CPU >80%, RAM >85%, disk >90%
Application: Error rate >5%, latency >2s
Business: Processing failures, cost overruns
Security: Failed logins, suspicious activity
```

### Logging Strategy
```
Structured Logging: JSON format with correlation IDs
Log Levels: DEBUG, INFO, WARN, ERROR, FATAL
Retention: 30 days for application logs, 1 year for audit logs
Centralized: ELK stack or cloud logging service
```

## Deployment Architecture

### Container Strategy
```
Base Image: Python 3.11 Alpine Linux
Multi-stage builds: Minimize final image size
Health Checks: Readiness and liveness probes
Resource Limits: CPU/memory limits per container
```

### CI/CD Pipeline
```
Source Control: GitHub with feature branches
Automated Tests: Unit, integration, E2E tests
Security Scanning: Dependency, container, code scanning
Deploy Strategy: Blue-green deployment with rollback
```

### Environment Management
```
Development: Local Docker Compose setup
Staging: Production-like environment for testing
Production: High-availability deployment
Configuration: Environment-specific config management
```

## API Rate Limits & Quotas

### Per-User Limits
```
API Requests: 10 requests/minute
Video Processing: 100 videos/day maximum
File Upload: 2GB maximum per video
Storage: 10GB per user tier
```

### Service-Specific Limits
```
Assembly.ai: Based on plan limits
OpenAI: Token limits per minute/hour
Pexels/Unsplash: Free tier limits
Social Media: Platform rate limits
```

## Disaster Recovery & Backup

### Data Backup Strategy
```
Database: Daily automated backups, 30-day retention
File Storage: Cross-region replication
Configuration: Version-controlled in Git
Recovery Time: <4 hours for full system restore
```

### High Availability
```
Multi-AZ Deployment: Application and database
Failover Routing: Automatic health check routing
Graceful Degradation: Core functionality during outages
Communication: Status page and alert notifications
```

## Future Architecture Considerations

### Scalability Enhancements
```
Microservices Migration: Split monolithic services
Event-Driven Architecture: Async message passing
Edge Computing: Processing closer to users
Serverless Components: Cost-optimized scaling
```

### AI/ML Evolution
```
Local Model Hosting: Reduce external dependencies
Custom Model Training: Domain-specific improvements
Real-time Processing: Live video analysis
Advanced Analytics: Predictive insights
```

### Platform Expansion
```
Additional Social Platforms: LinkedIn, Twitter, etc.
Video Formats: Vertical, square, cinematic
Interactive Elements: Polls, stickers, effects
Multi-language Support: Global content adaptation
```

---

## Architecture Decision Records (ADRs)

### ADR-001: API-First Over Desktop Application
**Decision**: Build API-first platform rather than desktop application
**Rationale**: Better scalability, multi-platform support, easier integration
**Consequences**: Requires web UI development, more complex authentication

### ADR-002: External AI Services vs Local ML
**Decision**: Use external AI services for heavy computational tasks
**Rationale**: 90% cost reduction, no GPU requirements, faster development
**Consequences**: Internet dependency, API rate limits, vendor lock-in

### ADR-003: PostgreSQL vs NoSQL Database
**Decision**: Use PostgreSQL with JSONB for metadata storage
**Rationale**: ACID compliance, complex queries, JSONB flexibility
**Consequences**: Scaling limitations vs pure NoSQL solutions

### ADR-004: Celery + Redis for Job Queue
**Decision**: Use Celery with Redis for async video processing
**Rationale**: Mature ecosystem, reliable, good monitoring tools
**Consequences**: Additional infrastructure complexity, Redis maintenance

### ADR-005: Streamlit for Dashboard
**Decision**: Use Streamlit for internal dashboard
**Rationale**: Rapid development, Python-native, low learning curve
**Consequences**: Limited customization, performance constraints