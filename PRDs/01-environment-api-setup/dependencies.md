# Dependencies: Environment & API Setup

## External APIs

### Assembly.ai
- **Purpose**: Video transcription with word-level timestamps, sentiment analysis, auto-chapters
- **Required Features**: Real-time transcription, speaker diarization, PII redaction
- **Rate Limits**: Check current limits at https://www.assemblyai.com/docs
- **Authentication**: API key authentication
- **Webhooks**: Required for async processing completion

### OpenAI
- **Purpose**: AI metadata generation, keyword expansion, content optimization
- **Required Features**: GPT-4o-mini for cost-effective processing
- **Rate Limits**: Check current limits at https://platform.openai.com/docs
- **Authentication**: API key authentication
- **Cost Tracking**: Token usage monitoring essential

### Pexels
- **Purpose**: Stock video footage sourcing for B-roll insertion
- **Required Features**: Video search, download, metadata
- **Rate Limits**: 200 requests per hour
- **Authentication**: API key authentication
- **Caching**: Redis caching layer required

### Unsplash
- **Purpose**: Stock image sourcing for B-roll and thumbnails
- **Required Features**: Image search, download, metadata
- **Rate Limits**: 50 requests per hour
- **Authentication**: API key authentication
- **Fallback**: Primary backup for Pexels

## Python Libraries

### Core Dependencies
- **Python 3.11+**: Required for modern language features
- **Poetry**: Dependency management and environment isolation
- **MoviePy**: Video processing and editing
- **FFmpeg-Python**: Video encoding and format conversion
- **librosa**: Audio analysis and processing
- **spaCy**: NLP processing and keyword extraction
- **en_core_web_sm**: spaCy English language model for NLP

### AI & Processing
- **LangChain**: AI workflow orchestration
- **OpenAI SDK**: API client for metadata generation
- **AssemblyAI SDK**: Transcription service integration

### Web Framework & API Support
- **FastAPI**: Web framework for webhook endpoints and health checks
- **uvicorn**: ASGI server for FastAPI deployment
- **aiohttp**: Async HTTP client for API interactions
- **httpx**: Modern HTTP client with sync/async support

### Security & Configuration
- **python-dotenv**: Environment variable loading from .env files
- **pydantic**: Data validation and settings management
- **pydantic-settings**: Enhanced settings management
- **cryptography**: Cryptographic operations for security

### Database & Caching
- **psycopg2-binary**: PostgreSQL database adapter
- **asyncpg**: Async PostgreSQL driver for high performance
- **redis-py**: Redis client for API response caching
- **hiredis**: High-performance Redis client

### Monitoring & Logging
- **prometheus-client**: Metrics collection for monitoring
- **structlog**: Structured logging for better observability
- **requests**: HTTP client library for API interactions

### Testing & Development
- **pytest**: Testing framework for unit and integration tests
- **pytest-cov**: Coverage reporting for pytest
- **pytest-asyncio**: Async testing support for pytest
- **httpx**: HTTP client testing capabilities
- **respx**: Mock HTTP responses for testing
- **factory-boy**: Factory pattern for test data generation

### Development Tools
- **pre-commit**: Pre-commit hooks for code quality
- **black**: Code formatting and linting
- **flake8**: Python code linting
- **mypy**: Static type checking
- **isort**: Import statement sorting

## System Requirements

### Development Environment
- Python 3.11+ installed (minimum version: 3.11.0)
- Git for version control (minimum version: 2.30)
- Command line/terminal access
- Internet connectivity for API testing
- FFmpeg system dependency (minimum version: 4.4)

### Infrastructure
- **Environment Variables**: .env file for API keys
- **Vault Integration**: For production secret management
- **Redis**: For API response caching (minimum version: 6.0)
- **PostgreSQL**: For metadata and job tracking (minimum version: 13.0)

## Version Compatibility Matrix

| Component | Minimum Version | Recommended Version | Compatibility Notes |
|-----------|----------------|-------------------|-------------------|
| Python | 3.11.0 | 3.11.9 | Required for async/await and modern syntax |
| Poetry | 1.6.0 | 1.8.0 | For dependency management |
| FastAPI | 0.104.0 | 0.110.0 | Web framework for APIs |
| MoviePy | 1.0.3 | 1.0.3 | Video processing |
| FFmpeg | 4.4.0 | 6.1.0 | System dependency for video encoding |
| PostgreSQL | 13.0 | 15.0 | Database for metadata storage |
| Redis | 6.0 | 7.2 | Caching layer |

## Known Compatibility Issues

### FFmpeg Considerations
- Windows: Use pre-compiled binaries from ffmpeg.org
- macOS: Install via Homebrew: `brew install ffmpeg`
- Linux: Use package manager: `apt install ffmpeg` or `yum install ffmpeg`

### Platform-Specific Notes
- **Windows**: Additional Visual C++ redistributable may be required for some packages
- **macOS**: Xcode command line tools required for compilation
- **Linux**: Build tools (gcc, make) required for some Python packages

## Prerequisites

### Account Setup
- Assembly.ai developer account with API access
- OpenAI account with API credits
- Pexels developer account with API key
- Unsplash developer account with API key

### Technical Knowledge
- Familiarity with async Python programming
- Understanding of REST API integration
- Basic video processing concepts
- Environment variable security practices

## Integration Points

This PRD establishes the foundation for all subsequent PRDs:
- PRD 02: Video processing pipeline
- PRD 03: Transcription services
- PRD 05-08: AI-powered features
- PRD 12-13: API and platform integrations