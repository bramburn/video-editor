# Sub-Sprint 1.2: API Client Integration & Configuration

**Parent PRD:** PRD 01: Environment & API Setup
**Parent Sprint:** Sprint 1: Environment Setup
**Duration:** Week 2 (5 days)
**Start Date:** TBD
**End Date:** TBD

## Objective

Integrate all external API clients (Assembly.ai, OpenAI, Pexels, Unsplash) with proper authentication, rate limiting, and cost tracking middleware. Implement secure API key management system.

## Tasks

### 1. Assembly.ai API Client Setup
- **Task:** Install Assembly.ai SDK and configure client with API key
- **Acceptance Criteria:** Assembly.ai client connects successfully, can submit transcription jobs
- **Files:** `src/api_clients/assemblyai_client.py`, `src/config/api_keys.py`

### 2. Async Webhook Handling
- **Task:** Create webhook endpoints for Assembly.ai transcription completion
- **Acceptance Criteria:** Webhook receives and processes transcription completion callbacks
- **Files:** `src/webhooks/assemblyai_webhook.py`, webhook tests

### 3. OpenAI API Client with Cost Tracking
- **Task:** Install OpenAI SDK and implement cost tracking middleware
- **Acceptance Criteria:** OpenAI client works with token usage logging and cost calculation
- **Files:** `src/api_clients/openai_client.py`, `src/utils/cost_tracker.py`

### 4. Pexels API Integration
- **Task:** Integrate Pexels API client with rate limiting (200/hour)
- **Acceptance Criteria:** Can search and retrieve stock video footage within rate limits
- **Files:** `src/api_clients/pexels_client.py`, rate limiting middleware

### 5. Unsplash API Integration
- **Task:** Integrate Unsplash API client with rate limiting (50/hour)
- **Acceptance Criteria:** Can search and retrieve stock images within rate limits
- **Files:** `src/api_clients/unsplash_client.py`, fallback logic implementation

### 6. Secure API Key Management
- **Task:** Implement environment variable-based API key management
- **Acceptance Criteria:** All API keys are loaded from environment variables, no hardcoded secrets
- **Files:** `.env.example`, `src/config/settings.py`, Vault integration prep

### 7. Health Check Endpoint
- **Task:** Create comprehensive health check for all API connections
- **Acceptance Criteria:** Health check validates all external services and reports status
- **Files:** `src/healthcheck/health_check.py`, health monitoring dashboard

## Dependencies

### Prerequisites
- Sub-Sprint 1.1 completed successfully
- API accounts and keys for all services
- Development environment with Python 3.11+

### External Services
- Assembly.ai developer account
- OpenAI API account with credits
- Pexels developer account
- Unsplash developer account

## Timeline

| Day | Focus | Deliverables |
|-----|-------|--------------|
| Day 1 | Assembly.ai setup | Client integration, webhook endpoints |
| Day 2 | OpenAI integration | API client with cost tracking middleware |
| Day 3 | Stock media APIs | Pexels and Unsplash clients with rate limiting |
| Day 4 | Security & configuration | API key management, environment setup |
| Day 5 | Health monitoring | Health check endpoint, integration tests |

## Acceptance Criteria

1. **API Connectivity:** All API clients successfully connect and authenticate
2. **Rate Limiting:** Rate limits are respected for Pexels (200/hr) and Unsplash (50/hr)
3. **Cost Tracking:** 100% of OpenAI API calls are logged with accurate token counts
4. **Security:** Zero API keys are hardcoded, all loaded from environment variables
5. **Monitoring:** Health check endpoint validates all services with 99.9% uptime target
6. **Performance:** API latency averages: Assembly.ai <3min, OpenAI <2s, Pexels/Unsplash <1s

## Rate Limits & Quotas

| Service | Rate Limit | Daily Quota | Monitoring |
|---------|------------|-------------|------------|
| Assembly.ai | Check plan limits | Based on subscription | Usage tracking |
| OpenAI | Token limits per minute/hour | Based on plan | Cost alerts at $10/day |
| Pexels | 200 requests/hour | Free tier limits | Request throttling |
| Unsplash | 50 requests/hour | Free tier limits | Request throttling |

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| API rate limit exceeded | High | Implement comprehensive rate limiting and caching |
| API key compromise | Critical | Use environment variables, implement key rotation |
| Service downtime | Medium | Implement retry logic with exponential backoff |
| Cost overruns | Medium | Daily cost alerts, usage monitoring |

## Security Requirements

1. **API Key Storage:** All keys stored in environment variables, not code
2. **Vault Integration:** Prepare for production secret management
3. **Access Logging:** Track all API key access and usage
4. **Key Rotation:** Document process for rotating API keys

## Definition of Done

- [ ] All API clients are installed and configured
- [ ] Assembly.ai webhook endpoints are working
- [ ] OpenAI cost tracking middleware is functional
- [ ] Pexels and Unsplash rate limiting is implemented
- [ ] API key management system is secure
- [ ] Health check endpoint validates all services
- [ ] Integration tests pass for all API clients
- [ ] Documentation for API setup and configuration is complete

---

**Links to Parent PRD:** [PRD.md](../PRD.md#requirements-breakdown) | [Dependencies](../dependencies.md#external-apis) | [Testing Strategy](../testing-strategy.md)