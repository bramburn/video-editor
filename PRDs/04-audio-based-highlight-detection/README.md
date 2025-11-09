# Audio-Based Highlight Detection

## Quick API Links

### Backend API Endpoints
- **RMS Energy Analysis**: `src/audio_analyzer.py` - librosa-based peak detection
- **Keyword Scoring**: `src/keyword_scorer.py` - spaCy frequency-based scoring
- **Highlight Detection**: `src/highlight_detector.py` - Combines energy + keyword density
- **Manual Override**: `src/manual_override_ui.py` - Streamlit dashboard for highlight review
- **Boundary Smoothing**: `src/boundary_smoother.py` - Sentence boundary detection

### Configuration Files
- **Audio Processing**: `audio_config.py` - librosa settings and thresholds
- **Scoring Algorithm**: `scoring_config.py` - Keyword weighting and confidence thresholds
- **UI Settings**: `ui_config.py` - Streamlit dashboard configuration

## Status
Draft - Pending Validation

## Overview
This sprint implements rule-based highlight detection using RMS energy analysis and keyword scoring, providing a cost-effective alternative to AI-powered detection while maintaining manual control for content creators.

## Key Deliverables
- ✅ RMS energy analysis for audio peak detection
- ✅ Keyword scoring system using spaCy frequency analysis
- ✅ Simple highlight detection algorithm (energy + keyword density)
- ✅ Top 20 candidate generation (15-90s segments)
- ✅ Manual override UI with Streamlit dashboard
- ✅ Clip boundary smoothing to avoid mid-sentence cuts

## Dependencies
- PRD 01-03: Previous PRDs for infrastructure and transcripts
- librosa for audio analysis
- spaCy for NLP processing
- Streamlit for manual override UI

## Next Steps
1. Complete highlight detection algorithm testing
2. Implement Assembly.ai deep analysis (PRD 05)
3. Add transcript-driven B-roll engine (PRD 06)