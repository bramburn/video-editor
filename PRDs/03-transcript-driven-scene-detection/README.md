# Transcript-Driven Scene Detection

## Quick API Links

### Backend API Endpoints
- **Assembly.ai Client**: `src/api_clients/assemblyai_client.py` - Transcription with word-level timestamps
- **Transcript Parser**: `src/services/transcript_processor.py` - Maps text to video segments
- **Silence Detector**: `src/services/audio_analysis.py` - librosa-based pause detection
- **Filler Remover**: `src/services/transcript_processor.py` - Audio smoothing and word removal
- **Transcript Editor**: `src/api/v1/videos.py` - Text selection to video clip extraction

### Configuration Files
- **Assembly.ai Config**: `src/config/settings.py` - API settings and webhook handling
- **Audio Processing**: `src/config/settings.py` - librosa settings and thresholds
- **Transcript Storage**: `src/models/transcript.py` - PostgreSQL JSONB configuration

## Status
Draft - Pending Validation

## Overview
This sprint implements Assembly.ai integration for transcription with word-level timestamps, enabling precise text-to-video mapping, speaker diarization, and intelligent silence detection for natural content trimming.

## Key Deliverables
- ✅ Assembly.ai integration with word-level timestamps
- ✅ Speaker diarization (Speaker 0, Speaker 1)
- ✅ Transcript parser that maps text to video segments
- ✅ Silence detection using librosa (>1.5s pauses)
- ✅ Filler word removal with audio smoothing
- ✅ Transcript editing API for text selection

## Dependencies
- PRD 01: Environment & API Setup
- PRD 02: Video Ingestion & Basic Resizing
- **Transcription & Audio**: Assembly.ai SDK, librosa, soundfile, numpy
- **NLP & Text Processing**: spaCy, LangChain
- **Testing**: pytest, respx

## Next Steps
1. Complete transcript-driven editing workflow
2. Implement audio-based highlight detection (PRD 04)
3. Add Assembly.ai deep analysis (PRD 05)