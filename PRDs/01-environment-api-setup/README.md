# Environment & API Setup

## Quick API Links

### Backend API Components
- **Health Check Service**: `src/healthcheck/health_check.py` - Validates all API connections
- **Assembly.ai Client**: `src/api_clients/assemblyai_client.py` - Transcription service integration
- **Assembly.ai Webhooks**: `src/webhooks/assemblyai_webhook.py` - Async processing callbacks
- **OpenAI Client**: `src/api_clients/openai_client.py` - AI metadata generation
- **Pexels API Client**: `src/api_clients/pexels_client.py` - Stock video footage sourcing
- **Unsplash API Client**: `src/api_clients/unsplash_client.py` - Stock image sourcing
- **Stock Media Manager**: `src/api_clients/stock_media_client.py` - Fallback logic and caching
- **Rate Limiting**: `src/middleware/rate_limiter.py` - API rate limiting middleware
- **Cost Tracking**: `src/utils/cost_tracker.py` - API usage monitoring and budget alerts

### Configuration & Security
- **Settings Manager**: `src/config/settings.py` - Environment variable loading
- **API Key Management**: `src/config/api_keys.py` - Secure credential handling
- **Health Endpoints**: `src/api/health_endpoints.py` - FastAPI health check endpoints
- **Environment Template**: `.env.example` - Development environment template

### Project Configuration
- **Poetry Dependencies**: `pyproject.toml` - Python dependency management
- **Poetry Lock File**: `poetry.lock` - Pinned dependency versions

### PRD Documentation
- **Main PRD**: `PRD.md` - Complete requirements specification
- **Dependencies**: `dependencies.md` - Technical prerequisites
- **Testing Strategy**: `testing-strategy.md` - Test coverage and validation
- **Rollback Plan**: `rollback-plan.md` - Deployment rollback procedures

## Status
Draft - Pending Validation

## Overview
This foundational sprint establishes the complete development environment and API connectivity required for the AI Video Repurposing Platform. It includes Python 3.11+ setup, all core dependencies, and secure API client integrations.

## Key Deliverables
- ✅ Python 3.11+ environment with Poetry
- ✅ Assembly.ai API client with webhook handling
- ✅ OpenAI API client with cost tracking
- ✅ Pexels & Unsplash API clients with rate limiting
- ✅ Secure API key management system
- ✅ Health check endpoint for all services

## Dependencies
- PRD 01 has no dependencies (foundational sprint)
- All subsequent PRDs depend on this environment setup

## Next Steps
1. Complete environment setup validation
2. Begin video processing pipeline development (PRD 02)
3. Implement transcription services (PRD 03)