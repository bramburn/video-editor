# AI Video Repurposing Platform - API-First Roadmap

## Product Vision
Build a lightweight Python platform that transforms long-form videos into 2-3 platform-optimized clips using API-first AI services. The system leverages transcript-driven B-roll insertion, automated captions, and AI-generated metadata without heavy local ML models.

---

## Tech Stack (API-First, Minimal Local ML)

| Component | Technology | Cost per 100 Videos | Rationale |
|-----------|------------|---------------------|-----------|
| **Video Processing** | MoviePy, FFmpeg-Python | $0 | Deterministic, CPU-only |
| **Transcription** | Assembly.ai API | $36 | 99% accuracy, includes sentiment & timestamps |
| **Audio Analysis** | librosa | $0 | Lightweight, no ML model download |
| **Keyword Extraction** | spaCy (local) | $0 | 40MB model, runs on CPU |
| **B-Roll Search** | Pexels + Unsplash APIs | $0 | Free, keyword-based (skip CLIP) |
| **Metadata Gen** | OpenAI GPT-4o-mini | $3 | $0.03/video for titles/descriptions |
| **AI Orchestration** | LangChain | $0 | Workflow management only |
| **Total** | | **~$39** | 90% cheaper than full local ML setup |

---

## Development Phases (18 Sprints, 36 Weeks)

### **Phase 1: Foundation & Video Infrastructure** (Sprints 1-4)

#### **Sprint 1: Environment & API Setup**
**Epic: Development Foundation**

**Stories:**
1. Set up Python 3.11+ environment with Poetry
2. Install MoviePy, FFmpeg-Python, librosa, spaCy
3. Configure Assembly.ai API client with async webhook handling
4. Set up OpenAI API client with cost tracking middleware
5. Integrate Pexels & Unsplash API clients with rate limiting
6. Build secure API key management system (environment variables + Vault)

**LangChain Integration:**
- `CallbackManager` to log API costs per video
- `PromptTemplate` for Assembly.ai query optimization

**Milestone 1.1: API Connectivity Validated**
- **Test Criteria:**
  - Assembly.ai transcribes 10-min test video in <3 min
  - OpenAI API responds with <2s latency
  - Pexels returns 10+ results per keyword query
  - Cost tracking logs 100% of API calls
- **Deliverable:** `healthcheck` endpoint verifying all API connections

---

#### **Sprint 2: Video Ingestion & Basic Resizing**
**Epic: Core Video Pipeline**

**Stories:**
1. Build video upload service (max 2GB, MP4/MOV/AVI)
2. Implement async job queue (Celery + Redis) for processing
3. Create video metadata extractor (duration, resolution, FPS)
4. Develop multi-platform resizing engine:
   - TikTok: 1080x1920 (9:16)
   - Reels: 1080x1920 (9:16, max 90s)
   - Shorts: 1080x1920 (9:16, max 60s)
5. Add smart center-crop with face detection fallback (OpenCV Haar cascade - lightweight)
6. Build preview generation (720p watermarked)

**LangChain Integration:** None - deterministic processing

**Milestone 1.2: Resize Pipeline Production-Ready**
- **Test Criteria:**
  - Resize 1080p video to 3 formats in <90s total
  - Face detection succeeds in 80% of talking-head videos
  - Output PSNR >35dB vs. manual FFmpeg resize
  - Watermarked preview generates in <30s
- **Deliverable:** `/api/v1/video/resize` endpoint with webhook callbacks

---

#### **Sprint 3: Transcript-Driven Scene Detection**
**Epic: Transcript-Based Editing Foundation**

**Stories:**
1. Build Assembly.ai integration for transcription with word-level timestamps
2. Implement speaker diarization tagging (Speaker 0, Speaker 1)
3. Create transcript parser that maps text to video segments
4. Build silence detection using librosa (trim >1.5s pauses)
5. Develop filler word removal service ("um", "uh", "like") with audio smoothing
6. Create transcript editing API: select text → extract video clip

**LangChain Integration:**
- `LLMChain` to clean up Assembly.ai transcripts (remove "uh", "you know")
- `StructuredOutputParser` for timestamp JSON validation

**Milestone 1.3: Transcription Editing Functional**
- **Test Criteria:**
  - Transcribe 30-min video with <8% WER (Word Error Rate)
  - Text selection maps to video with frame-level accuracy (±50ms)
  - Remove 10 filler words without audio glitches
  - Silence trimming reduces video length by 5-10% naturally
- **Deliverable:** `/api/v1/video/transcribe` and `/api/v1/video/edit-by-text` endpoints

---

#### **Sprint 4: Audio-Based Highlight Detection**
**Epic: Pre-AI Highlight Scoring**

**Stories:**
1. Implement RMS energy analysis (librosa) to find audio peaks
2. Build keyword scoring: weight transcript nouns/verbs by frequency
3. Create simple highlight detection: combine energy spikes + keyword density
4. Generate top 20 candidate timestamps (15-90s segments)
5. Build manual highlight override UI (Streamlit dashboard)
6. Implement clip boundary smoothing (avoid mid-sentence cuts)

**LangChain Integration:** None - rule-based scoring

**Milestone 1.4: Highlight Candidates Identified**
- **Test Criteria:**
  - Detect 20+ potential clips from 30-min video
  - 70% of human-selected highlights appear in top 10 candidates
  - Processing time <2 min for 30-min video
  - All clips respect sentence boundaries
- **Deliverable:** Highlight candidate API with confidence scores

---

### **Phase 2: AI Intelligence Layer** (Sprints 5-8)

#### **Sprint 5: Assembly.ai Deep Analysis**
**Epic: AI-Powered Content Understanding**

**Stories:**
1. Enable Assembly.ai **auto-chapters** feature for pre-segmented content
2. Extract **sentiment analysis** scores per chapter
3. Build chapter-to-highlight mapping (merge auto-chapters with audio peaks)
4. Implement **PII redaction** (optional, for privacy)
5. Create chapter summary generator (first 3 sentences of each chapter)
6. Store all analysis in PostgreSQL (JSONB column)

**LangChain Integration:**
- `SequentialChain`: 1) Get auto-chapters → 2) Score by sentiment → 3) Rank by engagement

**Milestone 2.1: AI Analysis Enriched**
- **Test Criteria:**
  - Auto-chapters detect 8-12 logical segments in 30-min video
  - Sentiment scores correlate with manual excitement ratings (ρ >0.6)
  - PII redaction works on 100% of phone numbers, emails
  - Database queries return analysis in <100ms
- **Deliverable:** Enriched transcript object with chapters, sentiment, PII flags

---

#### **Sprint 6: Transcript-Driven B-Roll Engine**
**Epic: Smart B-Roll Insertion**

**Stories:**
1. Build **keyword extraction** from transcript (spaCy noun chunks + OpenAI keyword expansion)
2. Implement **boring segment detection**: low energy + no keywords = B-roll target
3. Create B-roll query generator: 3-5 keywords per boring segment
4. Build Pexels/Unsplash search with fallback logic (if <3 results, broaden query)
5. Develop B-roll **caching layer** (Redis): store top 10 clips per keyword
6. Implement **smart overlay timing**: overlay B-roll during detected boring segments

**LangChain Integration:**
- `LLMChain`: Expand transcript keywords to Pexels search terms
- Example prompt: "Expand 'coffee machine' to 5 search-friendly terms: espresso, brewing, cafe, barista, caffeine"

**Milestone 2.2: B-Roll Auto-Insertion Working**
- **Test Criteria:**
  - Identify 3-5 boring segments per 10-min video
  - Fetch relevant B-roll for 80% of segments (human rating >3/5)
  - Cache reduces API calls by 60% on repeat keywords
  - Composited video renders in <2 min with 3 B-roll inserts
- **Deliverable:** `/api/v1/video/add-broll` endpoint with keyword-driven sourcing

---

#### **Sprint 7: AI Metadata Generation**
**Epic: Platform-Optimized Content**

**Stories:**
1. Build LangChain workflow for **title generation** (3 variants per clip)
2. Create **description generator** with platform tone adaptation:
   - TikTok: Casual, emoji-heavy, <100 chars
   - Reels: Aspirational, hashtag-rich, <150 chars
   - Shorts: SEO-focused, keyword-dense, <200 chars
3. Implement **hashtag generator**: extract keywords + trending hashtag DB (CSV)
4. Build **CTA generator**: "Link in bio", "Follow for part 2", "Comment below"
5. Create **emoji suggestion** engine (high sentiment = 🔥, 😊, ⚡)
6. Store all metadata with clip associations

**LangChain Integration:**
- `SequentialChain`: 1) Summarize transcript → 2) Generate platform variants → 3) Create hashtags
- `PromptTemplate` with platform-specific few-shot examples

**Milestone 2.3: Metadata Production-Ready**
- **Test Criteria:**
  - Generate 3 title variants in <5s per clip
  - Human rating: 90% of descriptions "good enough" for publishing
  - Hashtags: 5-10 relevant tags per platform, 0 duplicates
  - Emoji suggestions: 70% match manual emoji placement
- **Deliverable:** `/api/v1/content/generate-metadata` endpoint

---

#### **Sprint 8: Auto Clipping Orchestration**
**Epic: Intelligent Clip Assembly**

**Stories:**
1. Combine **auto-chapters** + **audio peaks** + **sentiment** to rank clip candidates
2. Build **duration optimizer**: 15s, 30s, 60s variants per highlight
3. Implement **narrative coherence check**: ensure clip starts/ends at sentence boundaries
4. Create **clip deduplication**: Jaccard similarity <0.3 for transcript overlap
5. Generate **3 final clips** per video (top-ranked + 2 diverse alternatives)
6. Build **clip preview** (720p, 30s max) for quick review

**LangChain Integration:**
- `Agent`: Decides final clip boundaries by querying multiple data sources (chapters, sentiment, audio)
- `Memory`: Stores clip generation decisions for user feedback learning

**Milestone 2.4: Auto Clipping Finalized**
- **Test Criteria:**
  - 3 distinct clips from 30-min video (diversity score >0.5)
  - All clips pass narrative coherence test (no mid-sentence cuts)
  - Clip ranking: top clip matches human choice 75% of the time
  - Preview generation <30s per clip
- **Deliverable:** `/api/v1/video/generate-clips` endpoint returning 3 clip manifests

---

### **Phase 3: Visual Enhancement & Final Assembly** (Sprints 9-11)

#### **Sprint 9: Animated Caption System**
**Epic: Dynamic Text Overlays**

**Stories:**
1. Build **word-by-word caption renderer** using MoviePy + transcript timestamps
2. Implement **platform text styles**:
   - TikTok: Bold white text, black outline, centered
   - Reels: Sans-serif, subtle drop shadow, safe zones
   - Shorts: Bold, high contrast, large font
3. Create **keyword highlighting**: bold proper nouns, numbers, action verbs
4. Add **emoji insertion** at sentiment peaks (using Assembly.ai sentiment scores)
5. Build **progress bar** for Shorts/Reels (animated, 2px height)
6. Implement **burn-in captions** (permanent, not soft subtitles)

**LangChain Integration:** None - deterministic rendering

**Milestone 3.1: Captions Production-Ready**
- **Test Criteria:**
  - Caption sync accuracy within ±150ms
  - Render 10-min video with captions in <2 min
  - Text remains readable on 6-inch mobile screen
  - Emoji placement: 80% of users find them engaging (not distracting)
- **Deliverable:** `/api/v1/video/add-captions` endpoint with style templates

---

#### **Sprint 10: B-Roll Compositing & Transitions**
**Epic: Seamless Video Assembly**

**Stories:**
1. Build **B-roll timing engine**: overlay during boring segments (2-5s duration)
2. Implement **transition effects**: crossfade (0.3s), fade-to-black (0.5s)
3. Create **audio ducking**: lower B-roll audio volume by -20dB
4. Develop **aspect ratio adaptation**: ensure B-roll fits target platform (crop/letterbox)
5. Build **render queue**: process clips in parallel (max 3 concurrent)
6. Add **quality checks**: verify output duration, resolution, audio sync

**LangChain Integration:** None - video processing only

**Milestone 3.2: Compositing Validated**
- **Test Criteria:**
  - B-roll transitions rated "smooth" by 80% of test users
  - Audio remains clear during overlays (SNR >25dB)
  - Render 3 clips with B-roll in <5 min total
  - Zero audio sync errors in 50 test clips
- **Deliverable:** Final video assembly pipeline producing platform-ready MP4s

---

#### **Sprint 11: Multi-Platform Export & Optimization**
**Epic: Platform-Specific Delivery**

**Stories:**
1. Build **platform encoder profiles**:
   - TikTok: H.264, 6 Mbps bitrate, AAC 128kbps
   - Reels: H.264, 5 Mbps, AAC 128kbps
   - Shorts: VP9 (optional), 4 Mbps, AAC 128kbps
2. Implement **thumbnail generator**: 3 options per clip (keyframe + text overlay)
3. Create **metadata injection**: embed title/hashtags in MP4 metadata
4. Build **file size optimizer**: ensure <50MB per clip (platform limits)
5. Develop **batch export**: generate all 3 platform variants in one job
6. Add **upload readiness check**: validate codec, duration, aspect ratio

**LangChain Integration:** None

**Milestone 3.3: Export Engine Complete**
- **Test Criteria:**
  - All exports meet platform technical specs (100% acceptance)
  - Thumbnail generation <5s per clip
  - File sizes <50MB for 60s 1080p clips
  - Batch export of 3 clips × 3 platforms in <6 min
- **Deliverable:** `/api/v1/video/export` endpoint with platform profiles

---

### **Phase 4: Platform Integration & Delivery** (Sprints 12-15)

#### **Sprint 12: API Gateway & Webhooks**
**Epic: Production API Layer**

**Stories:**
1. Build **FastAPI service** with Pydantic models
2. Implement **JWT authentication** + API key management
3. Create **webhook system**: notify on job start, progress (25%, 50%, 75%, 100%), completion
4. Build **rate limiting**: 10 requests/min per user, 100 vids/day per user
5. Develop **error handling**: graceful failures with detailed logs
6. Add **usage analytics**: track API calls, processing time, AI costs

**LangChain Integration:** `CallbackManager` for LLM token usage logging

**Milestone 4.1: API Production-Ready**
- **Test Criteria:**
  - API serves 50 concurrent requests with <1s latency
  - 99.9% uptime over 7 days
  - Webhooks deliver with <5s delay
  - Rate limiting blocks 100% of excessive requests
- **Deliverable:** Public API docs (Swagger UI) + Postman collection

---

#### **Sprint 13: Social Media API Integration**
**Epic: Direct Publishing**

**Stories:**
1. Integrate **TikTok Content Posting API** (OAuth 2.0, video upload)
2. Integrate **Instagram Graph API** for Reels (business accounts only)
3. Build **YouTube API v3** integration for Shorts
4. Implement **scheduling service**: queue posts for optimal times (2PM-4PM local)
5. Create **dry run mode**: simulate post without publishing
6. Develop **post status tracking**: pending, posted, failed, retry

**LangChain Integration:**
- `Agent` generates optimal posting time + platform-specific CTAs

**Milestone 4.2: Publishing Live**
- **Test Criteria:**
  - Successfully publish to 3 platforms from single API call
  - Scheduling accuracy ±2 min
  - Handle rate limits (TikTok: 25 posts/day, Instagram: 25 posts/day)
  - 95% post success rate in sandbox testing
- **Deliverable:** `/api/v1/publish` endpoint with platform selection

---

#### **Sprint 14: User Dashboard & Manual Overrides**
**Epic: Human-in-the-Loop**

**Stories:**
1. Build **Streamlit dashboard**: upload video, monitor jobs, view clips
2. Implement **manual clip editor**: drag boundaries, re-order B-roll
3. Create **transcript correction UI**: edit text, regenerate clips
4. Build **B-roll approval queue**: review AI-selected clips, swap alternatives
5. Add **A/B test launcher**: publish 2 variants, track engagement
6. Develop **feedback loop**: user likes/dislikes improve future AI choices

**LangChain Integration:** `Memory` stores user corrections to fine-tune prompts

**Milestone 4.3: Dashboard Operational**
- **Test Criteria:**
  - Dashboard loads in <3s
  - Manual edits propagate to final video in <30s
  - 80% of users can complete workflow without documentation
- **Deliverable**: Self-service UI for non-technical users

---

#### **Sprint 15: Performance Optimization & Scaling**
**Epic: Production Hardening**

**Stories:**
1. Implement **GPU acceleration** for video encoding (NVENC, Quick Sync)
2. Build **caching layer**: cache transcripts, B-roll searches, clip previews
3. Optimize database queries (add indexes on video_id, timestamps)
4. Create **auto-scaling**: spawn workers based on queue length
5. Add **memory leak prevention**: process restart every 100 jobs
6. Implement **cost monitoring**: daily alerts if API spend >$10

**LangChain Integration:** None - infrastructure focus

**Milestone 4.4: System Scales to 1000 Videos/Day**
- **Test Criteria:**
  - Process 1000 videos in 24h with <5% failure rate
  - Average processing time stays <15 min per 30-min video
  - API costs stay under $50/day at this volume
  - Server CPU/RAM usage <80% sustained
- **Deliverable**: Production deployment with monitoring (Grafana dashboards)

---

### **Phase 5: Testing & Launch** (Sprints 16-18)

#### **Sprint 16: End-to-End Testing**
**Epic: Quality Assurance**

**Stories:**
1. Create **test suite**: 50 diverse videos (podcasts, webinars, vlogs, gaming)
2. Build **automated quality checks**: PSNR, audio sync, metadata validation
3. Run **A/B test**: AI clips vs. human editor clips (n=100 viewers)
4. Conduct **security audit**: API keys, file validation, injection prevention
5. Perform **load testing**: Locust with 200 concurrent users
6. Test **disaster recovery**: restore from backup in <30 min

**LangChain Integration:** None

**Milestone 5.1: QA Passed**
- **Test Criteria:**
  - 95% success rate across all 50 test videos
  - A/B test: AI clips achieve 70%+ engagement of human-edited
  - Zero critical security vulnerabilities
  - Load test: 200 RPS with <500ms p95 latency
- **Deliverable**: QA sign-off report + performance benchmarks

---

#### **Sprint 17: Beta Launch & Feedback**
**Epic: Early Adopter Program**

**Stories:**
1. Onboard **10 beta users**: provide API keys, documentation
2. Implement **in-app feedback**: thumbs up/down per clip
3. Build **feature request tracker**: GitHub Issues integration
4. Create **video tutorial series**: 5 min covering full workflow
5. Establish **office hours**: 2x/week live support
6. Monitor **user metrics**: time-to-first-clip, API error rate

**LangChain Integration:** `Memory` captures user feedback to refine prompts

**Milestone 5.2: Beta Validation**
- **Test Criteria:**
  - 8/10 beta users generate first clip within 24h
  - User-reported bugs <5 per week
  - 70% of feedback is feature requests (not bugs)
  - NPS score >30 from beta cohort
- **Deliverable**: Beta program report + prioritized backlog

---

#### **Sprint 18: Public Launch**
**Epic: Go-Live**

**Stories:**
1. Finalize **pricing tiers**: Free (5 vids/month), Pro ($49/month, 100 vids), Enterprise ($199/month, unlimited)
2. Implement **payment integration** (Stripe)
3. Create **marketing landing page**: showcase 5 example clips
4. Write **API documentation**: OpenAPI spec + Postman collection
5. Prepare **launch announcement**: Product Hunt, Reddit, Twitter
6. Set up **customer support**: Discord community + email

**LangChain Integration:** None - business focus

**Milestone 5.3: Publicly Available**
- **Test Criteria:**
  - Payment processing works for 100% of test transactions
  - Documentation has zero broken links
  - Support response time <4h during launch week
  - System handles 2x beta traffic without degradation
- **Deliverable**: Public API + SaaS platform launch

---

## Roadmap Summary

```
Sprints 1-4:   Foundation (APIs, Video Processing, Transcription)
Sprints 5-8:   AI Layer (Assembly.ai, B-Roll, Metadata, Clipping)
Sprints 9-11:  Enhancement (Captions, B-Roll Compositing, Export)
Sprints 12-15: Integration (API Gateway, Publishing, Dashboard)
Sprints 16-18: Testing & Launch (QA, Beta, Public)
```

**Total Timeline**: 18 sprints × 2 weeks = **36 weeks (9 months)**  
**Team Size**: 4 engineers (2 backend, 1 ML/AI, 1 full-stack)  
**Budget**: $39 per 100 videos + $500/month infrastructure

---

## Cost Projection at Scale

| Videos/Month | Assembly.ai | OpenAI | Infrastructure | Total |
|--------------|-------------|---------|----------------|-------|
| 100 | $36 | $3 | $50 | **$89** |
| 1,000 | $360 | $30 | $200 | **$590** |
| 10,000 | $3,600 | $300 | $800 | **$4,700** |

**Cost Optimization**: Switch to local Whisper at 1,000+ videos/month to cut transcription costs by 90%.

---

## Key Differentiators from PDF Tools

| Feature | Your Platform | Opus Clip | Vizard.ai |
|---------|---------------|-----------|-----------|
| **B-Roll Source** | Pexels/Unsplash (Free) | Limited stock | Limited stock |
| **Transcription** | Assembly.ai (99% WER) | Basic | Basic |
| **Semantic Search** | Keyword-based (fast) | AI-driven (slow) | AI-driven |
| **Local ML** | Minimal (CPU-only) | Heavy (GPU) | Heavy (GPU) |
| **Cost per Video** | $0.39 | $0.60+ | $0.60+ |
| **API Access** | ✅ Full | ❌ Limited | ❌ Limited |

---

## Risk Matrix & Mitigation

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Assembly.ai rate limits | Medium | High | Implement retry logic + exponential backoff |
| Pexels API downtime | Low | Medium | Cache + Unsplash fallback |
| OpenAI cost spike | Medium | Medium | Caps + switch to local Llama 3 |
| Video processing slow | Medium | High | GPU acceleration + Celery workers |
| Platform API changes | Medium | High | Abstract interfaces + monitoring |

---

## Success Metrics (First 90 Days)

- **Technical**: 95% clip generation success rate, <15 min processing time
- **Business**: 100 paid users, <$50 CAC, 70% monthly retention
- **User**: 4.5/5 rating, NPS >40, 50% viral clip rate (>10K views)

---

## Next Steps (Week 1)

1. **Set up Assembly.ai account** (free tier: 3 hours)
2. **Get Pexels API key** (free, unlimited)
3. **Install Python dependencies** (see below)
4. **Run Sprint 1 healthcheck** script
5. **Record 5 test videos** (5-30 min each, diverse content)

```bash
# Week 1 Setup Commands
pip install moviepy ffmpeg-python librosa spacy langchain openai requests assemblyai
python -m spacy download en_core_web_sm
# Set environment variables
export ASSEMBLYAI_API_KEY=your_key
export OPENAI_API_KEY=your_key
export PEXELS_API_KEY=your_key
python healthcheck.py
```

This roadmap delivers a production-ready, API-first video repurposing platform in 9 months, staying true to the conversation's decisions of minimal local ML, transcript-driven workflows, and cost-effective scaling.