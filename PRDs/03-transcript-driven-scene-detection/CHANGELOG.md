# Changelog: Transcript-Driven Scene Detection

## [0.1.1] - 2025-11-08 - Dependency Synchronization
- **Updated dependencies.md** with comprehensive technical dependencies
- Added version compatibility matrix for all audio processing libraries
- Documented inheritance patterns from PRD 01 and PRD 02
- Added testing dependencies from testing-strategy.md analysis
- Validated Assembly.ai SDK version compatibility (v0.20.0+)
- Added soundfile dependency for audio I/O support
- Documented Redis caching integration (inherited from PRD 01)
- Created known compatibility issues section for audio processing
- Added respx testing dependency for Assembly.ai API mocking

## [0.1.0] - 2025-11-08 - Initial Draft
- Created PRD structure for transcript-driven scene detection
- Defined requirements for Assembly.ai integration with word-level timestamps
- Specified speaker diarization tagging (Speaker 0, Speaker 1)
- Implemented transcript parser that maps text to video segments
- Added silence detection using librosa (>1.5s pauses)
- Built filler word removal service with audio smoothing
- Created transcript editing API for text selection