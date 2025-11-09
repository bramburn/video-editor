# Testing Strategy: Transcript-Driven Scene Detection

## Test Coverage Areas

### Unit Tests
- **Assembly.ai Integration**: Test transcription client configuration and API calls
- **Transcript Parsing**: Test word-level timestamp accuracy and text mapping
- **Silence Detection**: Test librosa RMS energy analysis and pause detection
- **Filler Removal**: Test audio smoothing and word identification accuracy
- **Speaker Diarization**: Test speaker identification and labeling accuracy

### Integration Tests
- **End-to-End Transcription**: Test complete workflow from audio upload to transcript storage
- **Timestamp Accuracy**: Test text selection maps to correct video frames (±50ms)
- **Multi-Speaker Handling**: Test transcript parsing with multiple speakers
- **Audio Quality**: Test with various audio qualities and background noise

### Performance Tests
- **Large Audio Files**: Test transcription of 30-min+ audio files
- **Concurrent Transcriptions**: Test multiple simultaneous transcription jobs
- **Database Performance**: Test JSONB storage and retrieval speed
- **Memory Usage**: Monitor memory consumption during audio processing

### Security Tests
- **API Key Security**: Test Assembly.ai API key storage and usage
- **Input Validation**: Test audio file format validation and sanitization
- **Data Privacy**: Test PII redaction and secure transcript storage

## Test Environment Setup

### Mock Services
- **Assembly.ai Mock**: Simulate transcription responses and webhook callbacks
- **Audio Processing Mock**: Test librosa analysis with sample audio files
- **Database Mock**: Test transcript storage and retrieval operations

### Test Data
- **Valid Audio Files**: Various formats (MP3, WAV, M4A) under 100MB
- **Invalid Formats**: Test rejection of unsupported file types
- **Multi-Speaker Audio**: Test speaker diarization accuracy
- **Noisy Audio**: Test transcription quality with background noise

## Automated Testing Pipeline

### Continuous Integration
- **Transcription Service Tests**: Automated test of Assembly.ai integration
- **Audio Processing Tests**: Validate librosa analysis and silence detection
- **Database Tests**: Test transcript storage and JSONB queries

### Test Execution Commands
```bash
# Run unit tests
pytest tests/unit/test_transcription.py

# Run integration tests
pytest tests/integration/test_transcription_workflow.py

# Run performance tests
pytest tests/performance/test_transcription_speed.py

# Run security tests
pytest tests/security/test_audio_privacy.py

# Run full test suite
pytest tests/ --cov=src --cov-report=html
```

## Manual Testing Checklist

### Transcription Accuracy Validation
- [ ] Assembly.ai transcribes 30-min video with <8% WER
- [ ] Word-level timestamps are accurate within ±50ms
- [ ] Speaker diarization identifies speakers correctly
- [ ] Multiple speakers are labeled distinctly
- [ ] Transcription processing time <3 min

### Audio Processing Validation
- [ ] Silence detection identifies pauses >1.5s
- [ ] Filler word removal works without audio glitches
- [ ] Audio quality remains >25dB SNR after processing
- [ ] Various audio formats are supported

### Transcript Editing Validation
- [ ] Text selection maps to correct video segments
- [ ] Transcript editing API responds in <2s
- [ ] Word boundaries are preserved in edited transcripts
- [ ] Multi-speaker transcripts are handled correctly

### Error Handling Validation
- [ ] Invalid audio formats return appropriate errors
- [ ] Large audio files are handled gracefully
- [ ] Network failures trigger retry logic
- [ ] Assembly.ai rate limits are respected
- [ ] Transcription errors are logged and reported

## Success Criteria

- All unit tests pass with >90% code coverage
- Integration tests validate end-to-end transcription workflow
- Performance tests meet processing time requirements
- Security tests confirm no PII exposure or API key leakage
- Manual testing validates transcription accuracy and speaker identification
- Silence detection reduces video length by 5-10% naturally
- Filler word removal works without audio artifacts
- Transcript editing API enables precise text-to-video mapping