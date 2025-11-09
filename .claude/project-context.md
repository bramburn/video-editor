# AI Video Repurposing Platform - Project Context

## Project Overview
This is an AI video repurposing platform project in early planning phase. The repository contains planning documentation and agent templates rather than implementation code.

## Architecture Vision

### Planned Tech Stack
- **Video Processing**: MoviePy, FFmpeg-Python (CPU-only)
- **Transcription**: Assembly.ai API
- **Audio Analysis**: librosa
- **Keyword Extraction**: spaCy (local, 40MB model)
- **B-Roll Search**: Pexels + Unsplash APIs (free)
- **Metadata Generation**: OpenAI GPT-4o-mini
- **AI Orchestration**: LangChain
- **API Framework**: FastAPI (planned for Sprint 12)

### Cost Model
~$39 per 100 videos (90% cheaper than full local ML setup)

### Development Phases (18 Sprints, 36 Weeks)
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

## Agent System Architecture

### PRD Management Agents (9 Agents)
1. **PRD Feature Intake** - New feature request validation and PRD creation
2. **PRD Dependency Manager** - Dependency synchronization and conflict resolution
3. **PRD Code Context Integrator** - Codebase context enrichment
4. **PRD System Requirements Manager** - System requirements and standards management
5. **PRD Validator** - PRD structure and compliance validation
6. **PRD Merger** - PRD consolidation and deduplication
7. **PRD Logical Sorter** - Sprint/task optimization and dependency graph management
8. **PRD Resequencer** - Sprint/task optimization and dependency graph management
9. **PRD Folder Resequencer** - Single folder renumbering operations

### Context Research Agents (2 Agents)
1. **Context Engineer** - Research agent for individual development tasks
2. **Context Orchestrator** - Batch processing agent for entire sprints

### Agent Workflow System
- **Sequential Thinking Protocol**: 6-stage reasoning framework
- **Agent-Specific Action Words**: Standardized operations
- **Memory Graph Operations**: Knowledge tracking and relationships
- **Structured Output Formats**: Consistent documentation

## MCP Configuration
- **GitHub MCP Server**: External best practices and code patterns
- **Memory Graph**: Vector database for knowledge caching
- **AST-Grep**: Code structure analysis
- **Semantic Search**: Pattern matching across codebase

## File Structure
```
PRDs/
├── [PRD-Name]/
│   ├── PRD.md
│   ├── README.md
│   ├── CHANGELOG.md
│   ├── dependencies.md
│   ├── testing-strategy.md
│   ├── rollback-plan.md
│   ├── sub-sprints/
│   ├── tasklists/
│   └── context/
│       └── task-[ID]-context.md
├── _archive/
└── INSTRUCTION.md

.claude/
├── agents/             # Agent definitions and instructions
├── project-context.md  # This file
└── config.json         # MCP and tool configurations

.roo/                   # Original Roomodes configuration (reference)
├── guides/
├── templates/
└── rules-[agent]/
```

## Environment Setup
```bash
# Environment setup
pip install moviepy ffmpeg-python librosa spacy langchain openai requests assemblyai
python -m spacy download en_core_web_sm

# Environment variables
export ASSEMBLYAI_API_KEY=your_key
export OPENAI_API_KEY=your_key
export PEXELS_API_KEY=your_key
```

## API Integration Requirements
- **Assembly.ai**: Transcription, sentiment analysis, auto-chapters
- **Pexels/Unsplash**: B-roll footage
- **OpenAI**: Metadata generation
- **Social Media APIs**: TikTok, Instagram, YouTube

## Memory Graph Operations
- **MEMORY_STORE**: Create entities (PRDs, features, dependencies)
- **MEMORY_RELATE**: Create relationships (dependencies, implementation)
- **MEMORY_UPDATE**: Update observations (status, completion dates)

## Development Workflow
1. **Feature Intake**: Create new PRDs with prd-feature-intake
2. **Context Generation**: Research implementation details with context-agents
3. **Validation**: Ensure compliance with prd-validator
4. **Implementation**: Execute tasks using generated context
5. **Dependency Management**: Update relationships and resolve conflicts

## Best Practices
- Always generate context before implementation
- Use orchestrator agents for batch operations
- Follow Sequential Thinking framework
- Maintain memory graph consistency
- Validate PRD structure before implementation