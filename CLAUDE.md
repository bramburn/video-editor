# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an AI video repurposing platform project in early planning phase. The repository contains planning documentation and agent templates rather than implementation code.

## Project Structure

The repository contains planning documentation for a Python-based video processing platform:

- `idea.md` - Comprehensive 18-sprint roadmap for building an API-first video repurposing platform
- `prompter.md` - Sequential thinking framework and PRD management instructions with agent-specific templates
- `AGENT_ACTION_WORDS_REFERENCE.md` - Quick reference guide for PRD agent action words
- `PROMPTER_AGENT_TEMPLATES_SUMMARY.md` - Summary of agent templates
- `ROOMODES_INTEGRATION_GUIDE.md` - Guide for integrating agent templates into .roomodes configurations

## Architecture Vision

**Planned Tech Stack** (from idea.md):
- **Video Processing**: MoviePy, FFmpeg-Python (CPU-only)
- **Transcription**: Assembly.ai API
- **Audio Analysis**: librosa
- **Keyword Extraction**: spaCy (local, 40MB model)
- **B-Roll Search**: Pexels + Unsplash APIs (free)
- **Metadata Generation**: OpenAI GPT-4o-mini
- **AI Orchestration**: LangChain
- **API Framework**: FastAPI (planned for Sprint 12)

**Cost Model**: ~$39 per 100 videos (90% cheaper than full local ML setup)

## Development Phases

The project follows an 18-sprint roadmap (36 weeks):

1. **Phase 1 (Sprints 1-4)**: Foundation & Video Infrastructure
2. **Phase 2 (Sprints 5-8)**: AI Intelligence Layer
3. **Phase 3 (Sprints 9-11)**: Visual Enhancement & Final Assembly
4. **Phase 4 (Sprints 12-15)**: Platform Integration & Delivery
5. **Phase 5 (Sprints 16-18)**: Testing & Launch

## Key Differentiators

- **API-First Design**: Full API access vs limited competitor access
- **Minimal Local ML**: CPU-only processing vs GPU-heavy alternatives
- **Free B-Roll Sources**: Pexels/Unsplash vs limited stock footage
- **Cost Efficiency**: $0.39/video vs $0.60+ competitors

## Agent System

The project includes a sophisticated PRD management system with 6 specialized agents:

1. **PRD_Feature_Intake** - New feature request validation and PRD creation
2. **PRD_Dependency_Manager** - Dependency synchronization and conflict resolution
3. **PRD_Code_Context_Integrator** - Codebase context enrichment
4. **PRD_Validator** - PRD structure and compliance validation
5. **PRD_Merger** - PRD consolidation and deduplication
6. **PRD_Resequencer** - Sprint/task optimization and dependency graph management
7. **PRD_Orchestrator** - Multi-agent workflow coordination

Each agent uses:
- Sequential Thinking protocol (6-stage reasoning)
- Agent-specific action words
- Memory graph operations
- Structured output formats

## Development Commands

**Note**: This repository currently contains only planning documentation. No build, test, or development commands are available yet.

**Planned Setup** (from idea.md Week 1):
```bash
# Environment setup
pip install moviepy ffmpeg-python librosa spacy langchain openai requests assemblyai
python -m spacy download en_core_web_sm

# Environment variables
export ASSEMBLYAI_API_KEY=your_key
export OPENAI_API_KEY=your_key
export PEXELS_API_KEY=your_key
```

## Working with PRDs

When creating or modifying PRDs:
1. Follow the structured folder format in `ROOMODES_INTEGRATION_GUIDE.md`
2. Use agent-specific action words from `AGENT_ACTION_WORDS_REFERENCE.md`
3. Apply Sequential Thinking framework from `prompter.md`
4. Ensure all PRDs have complete sidecar documentation

## API Integration Requirements

The platform is designed to integrate with:
- Assembly.ai (transcription, sentiment analysis, auto-chapters)
- Pexels/Unsplash (B-roll footage)
- OpenAI (metadata generation)
- Social Media APIs (TikTok, Instagram, YouTube)

## Memory Graph Operations

Use standard memory graph operations for tracking:
- `MEMORY_STORE` - Create entities (PRDs, features, dependencies)
- `MEMORY_RELATE` - Create relationships (dependencies, implementation)
- `MEMORY_UPDATE` - Update observations (status, completion dates)