# Claude AI Configuration

This directory contains the complete configuration for Claude Code's AI agents and workflows for the AI Video Repurposing Platform project.

## Directory Structure

```
.claude/
├── README.md                    # This documentation
├── project-context.md           # Complete project overview and architecture
├── config.json                  # MCP server configuration and project settings
├── agents/                      # AI agent definitions and workflows
│   ├── context-engineer.md      # Research agent for individual tasks
│   ├── context-orchestrator.md  # Batch processing for entire sprints
│   ├── prd-*.md                 # 9 PRD management agents
│   └── shared-agent-rules.md    # Common rules and protocols
├── guides/                      # Reference documentation
│   ├── CONTEXT_WORKFLOW_GUIDE.md      # Complete context generation workflow
│   ├── RESEARCH_ORCHESTRATION_PROTOCOL.md  # 4-step research loop
│   └── CONTEXT_DIRECTORY_STRUCTURE.md     # File organization
└── templates/                   # Template files
    └── context_template.md      # Context file structure template
```

## Agent System Overview

### PRD Management Agents (9 agents)
1. **prd-feature-intake** - Entry point for new features and PRD creation
2. **prd-dependency-manager** - Synchronizes dependencies across PRDs
3. **prd-code-context-integrator** - Enriches PRDs with codebase context
4. **prd-system-requirements-manager** - Manages technical standards
5. **prd-validator** - Ensures PRD compliance with standards
6. **prd-merger** - Consolidates duplicate or related PRDs
7. **prd-logical-sorter** - Optimizes implementation sequences
8. **prd-resequencer** - Orchestrates folder reordering operations
9. **prd-folder-resequencer** - Executes single folder operations

### Context Research Agents (2 agents)
1. **context-engineer** - Research and context generation for individual tasks
2. **context-orchestrator** - Batch context generation for entire sprints

## Workflow Systems

### Sequential Thinking Protocol
All agents follow a 6-stage reasoning framework:
1. **Parse** - Understand the request and current state
2. **Analyze** - Break down the problem and identify patterns
3. **Plan** - Create a step-by-step approach
4. **Execute** - Implement the plan using available tools
5. **Validate** - Check results against requirements
6. **Document** - Record findings and update memory graph

### Memory Graph Operations
- **Create entities** for PRDs, features, dependencies
- **Create relationships** between components
- **Update observations** with status changes and completion dates

### Cost Optimization
- Prioritize cached knowledge over external searches
- Batch operations when possible
- Reuse research findings across similar tasks

## Key Features

### API-First Design
- Full API access configuration
- External service integrations (Assembly.ai, Pexels, Unsplash)
- Social Media API connections (TikTok, Instagram, YouTube)

### Minimal Local ML
- CPU-only processing architecture
- External API-based AI services
- Cost-efficient processing model ($39 per 100 videos)

### Comprehensive Agent Ecosystem
- Specialized agents for different workflow phases
- Dependency management and conflict resolution
- Quality assurance and validation

## Usage Examples

### Creating a New Feature
```bash
# Start with feature intake
@prd-feature-intake add user authentication system

# Generate context for implementation
@context-orchestrator process sprint 1 in PRDs/01-Authentication-System

# Implement specific tasks
@code execute task 1.1
```

### Managing PRDs
```bash
# Validate PRD structure
@prd-validator PRDs/01-Authentication-System

# Merge duplicate PRDs
@prd-orchestrator merge Authentication and authentication folders

# Optimize implementation sequence
@prd-logical-sorter analyze PRDs for sprint optimization
```

## Configuration

### MCP Servers
- **GitHub MCP Server**: External best practices and code patterns
- **Memory Graph**: Vector database for knowledge caching
- **AST-Grep**: Code structure analysis
- **Semantic Search**: Pattern matching across codebase

### Project Settings
- **Tech Stack**: Python, MoviePy, FFmpeg, Assembly.ai, spaCy
- **Architecture**: CPU-only processing, API-first design
- **Cost Model**: 90% cheaper than GPU-heavy alternatives

## Development Phases

1. **Phase 1 (Sprints 1-4)**: Foundation & Video Infrastructure
2. **Phase 2 (Sprints 5-8)**: AI Intelligence Layer
3. **Phase 3 (Sprints 9-11)**: Visual Enhancement & Final Assembly
4. **Phase 4 (Sprints 12-15)**: Platform Integration & Delivery
5. **Phase 5 (Sprints 16-18)**: Testing & Launch

## Best Practices

1. **Always generate context before implementation**
2. **Use orchestrator agents for batch operations**
3. **Follow Sequential Thinking framework**
4. **Maintain memory graph consistency**
5. **Validate PRD structure before implementation**
6. **Leverage cached knowledge for cost optimization**

## Integration with .roomodes

This `.claude/` structure is designed to work seamlessly with the `.roomodes` configuration and `.roo/` reference materials. The agents and workflows defined here are the Claude Code implementation of the Roomodes agent system.

## Troubleshooting

### Common Issues
- **Context file not found**: Run context-engineer before code implementation
- **Dependency conflicts**: Use prd-dependency-manager to resolve
- **PRD validation failures**: Check against INSTRUCTION.md requirements
- **Memory graph inconsistencies**: Run prd-dependency-manager to sync

### Getting Help
- Review agent-specific documentation in `.claude/agents/`
- Check workflow guides in `.claude/guides/`
- Reference project context in `.claude/project-context.md`