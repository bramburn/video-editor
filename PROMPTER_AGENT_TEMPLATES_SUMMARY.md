# Prompter.md Agent-Specific Templates - Summary

## Overview

This document summarizes the agent-specific Sequential Thinking workflow sections added to `prompter.md` to enable specialized PRD agents with comprehensive reasoning protocols, action words, and example traces.

## What Was Added

A new `<agent_specific_templates>` section was added to `prompter.md` containing detailed templates for **6 specialized PRD agents**:

1. **PRD_Feature_Intake** (NEW)
2. **PRD_Dependency_Manager**
3. **PRD_Validator**
4. **PRD_Merger**
5. **PRD_Resequencer**
6. **PRD_Orchestrator**

## Structure of Each Agent Template

Each agent template includes the following sections:

### 1. Purpose
Clear definition of the agent's role and responsibilities.

### 2. Sequential Thinking Protocol
6-stage reasoning framework:
- **Problem Definition**: What needs to be done?
- **Context Research**: Gather relevant information
- **Analysis**: Evaluate the situation
- **Synthesis**: Design the solution
- **Validation**: Verify the approach
- **Conclusion**: Execute the plan

### 3. Action Words
Agent-specific action words with:
- Purpose description
- Parameter definitions
- Concrete examples

### 4. Example Planning Trace
Complete Sequential Thinking trace showing:
- All 6 thoughts (Problem → Research → Analysis → Synthesis → Validation → Conclusion)
- Real-world scenario
- Reasoning progression

### 5. Example Executable Instructions
Numbered instruction set demonstrating:
- Proper action word usage
- Sequential Thinking integration
- Memory graph updates
- Documentation requirements

### 6. Integration Notes
Requirements for .roomodes customInstructions integration.

---

## Agent Details

### 1. PRD_Feature_Intake (NEW)

**Purpose**: Receive new feature requests, validate initial requirements, create properly structured PRD folders, populate initial content, and register features in the memory graph.

**Key Action Words**:
- `INTAKE_VALIDATE_REQUEST` - Validate feature request completeness
- `INTAKE_REQUEST_CLARIFICATION` - Request missing information from user
- `INTAKE_DETERMINE_NUMBER` - Determine next available PRD number
- `INTAKE_CREATE_FOLDER` - Create PRD folder with complete structure
- `INTAKE_POPULATE_PRD` - Populate PRD.md with initial feature content
- `INTAKE_POPULATE_SIDECAR` - Create and populate all sidecar documents
- `INTAKE_REGISTER_FEATURE` - Register new feature in memory graph
- `INTAKE_DELEGATE_VALIDATION` - Delegate structural validation to prd-validator
- `INTAKE_DELEGATE_DEPENDENCY_SYNC` - Delegate dependency registration to prd-dependency-manager
- `INTAKE_COMPLETE` - Finalize intake process and generate report

**Example Scenario**: Intake of new "Flashcard Game Module" feature request, creating PRD 23 with complete folder structure, all sidecar documents, and delegation to validator and dependency manager.

**Integration Points**:
- Receives feature requests from users or prd-orchestrator
- Delegates validation to prd-validator
- Delegates dependency registration to prd-dependency-manager
- Hands off to prd-orchestrator for sprint planning

---

### 2. PRD_Dependency_Manager

**Purpose**: Synchronize dependencies across PRDs, detect conflicts, maintain dependency graphs.

**Key Action Words**:
- `DEPENDENCY_SCAN` - Scan PRD dependencies for conflicts
- `DEPENDENCY_SYNC` - Synchronize dependencies across PRDs
- `DEPENDENCY_CONFLICT_DETECT` - Detect version conflicts
- `DEPENDENCY_GRAPH_BUILD` - Build dependency graph visualization
- `DEPENDENCY_RESOLVE` - Resolve specific conflicts
- `DEPENDENCY_VALIDATE` - Validate against implementation
- `DEPENDENCY_CIRCULAR_CHECK` - Detect circular dependencies

**Example Scenario**: Synchronizing React version across multiple PRDs (18.2.0, 18.1.0, 17.0.2 → 18.2.0)

---

### 3. PRD_Validator

**Purpose**: Validate PRD completeness, consistency, and compliance with standards.

**Key Action Words**:
- `VALIDATE_STRUCTURE` - Check required files exist
- `VALIDATE_CROSS_REFS` - Validate internal cross-references
- `VALIDATE_CONTENT` - Check content completeness
- `VALIDATE_FORMAT` - Check markdown formatting
- `VALIDATE_CONSISTENCY` - Check consistency across PRDs
- `VALIDATE_DEPENDENCIES` - Validate dependencies.md entries
- `VALIDATE_COMPLIANCE` - Generate compliance score

**Example Scenario**: Validating new Analytics PRD with critical/warning/info issue categorization

---

### 4. PRD_Merger

**Purpose**: Merge multiple PRDs, consolidate overlapping requirements, resolve conflicts.

**Key Action Words**:
- `MERGE_ANALYZE` - Analyze PRDs for merge opportunities
- `MERGE_CONFLICT_DETECT` - Detect conflicting requirements
- `MERGE_CONTENT` - Execute content merge with conflict resolution
- `MERGE_SPRINTS` - Merge sprint structures
- `MERGE_DEPENDENCIES` - Merge dependencies.md files
- `MERGE_ARCHIVE` - Archive source PRDs after merge
- `MERGE_TRACEABILITY_MAP` - Create traceability map

**Example Scenario**: Merging Authentication and User Management PRDs into unified PRD

---

### 5. PRD_Resequencer

**Purpose**: Reorder sprints, tasks, and dependencies to optimize implementation sequence.

**Key Action Words**:
- `RESEQUENCE_ANALYZE` - Analyze current sequence
- `RESEQUENCE_DEPENDENCY_GRAPH` - Build dependency graph
- `RESEQUENCE_SPRINTS` - Reorder sprints
- `RESEQUENCE_TASKS` - Reorder tasks for optimal execution
- `RESEQUENCE_PARALLEL_GROUPS` - Group independent tasks
- `RESEQUENCE_CRITICAL_PATH` - Identify and optimize critical path
- `RESEQUENCE_VALIDATE` - Validate resequenced order

**Example Scenario**: Resequencing Analytics PRD sprints from S1→S2→S3→S4 to S1→S3→S2→S4 to eliminate blocking

---

### 6. PRD_Orchestrator

**Purpose**: Coordinate multi-agent PRD operations, manage complex workflows.

**Key Action Words**:
- `ORCHESTRATE_WORKFLOW` - Execute complex multi-agent workflow
- `ORCHESTRATE_INVOKE_AGENT` - Invoke specific agent with task
- `ORCHESTRATE_CHECKPOINT` - Create validation checkpoint
- `ORCHESTRATE_PARALLEL_AGENTS` - Execute agents in parallel
- `ORCHESTRATE_ROLLBACK` - Rollback to previous checkpoint
- `ORCHESTRATE_MONITOR` - Monitor ongoing workflow
- `ORCHESTRATE_COORDINATE` - Coordinate data flow between agents

**Example Scenario**: Orchestrating React 19 upgrade across 5 PRDs using Dependency Manager → Validator → Resequencer with checkpoints

---

## Template Usage Requirements

All PRD agents MUST:

1. **Review Template**: Read corresponding prompter.md section before executing
2. **Use Sequential Thinking**: Apply 6-stage protocol for complex operations
3. **Use Agent-Specific Action Words**: No generic words when specific ones exist
4. **Follow Planning Trace Structure**: Match example reasoning format
5. **Generate Matching Instructions**: Follow executable instruction format
6. **Update Memory Graph**: Store entities, relations, observations
7. **Document Changes**: Update CHANGELOG.md and create reports
8. **Validate Outputs**: Verify results before completion

## Integration with .roomodes

All .roomodes agent customInstructions files MUST include:

```
Before executing any task:
1. READ prompter.md section for your agent
2. REVIEW Sequential Thinking protocol
3. APPLY agent-specific action words
4. FOLLOW example planning trace structure
5. GENERATE executable instructions matching format
6. UPDATE memory graph with results
7. DOCUMENT all changes in CHANGELOG.md
```

## Cross-Agent Coordination

When multiple agents work together:
1. **Orchestrator** coordinates execution sequence
2. Each agent outputs **structured reports** for next agent
3. **Checkpoints** validate inter-agent data flow
4. **Memory graph** tracks cross-agent relationships
5. **Rollback mechanisms** preserve system integrity

---

## Benefits

### 1. Consistency
All agents follow the same Sequential Thinking framework with agent-specific adaptations.

### 2. Traceability
Every decision is documented through Planning Traces and memory graph updates.

### 3. Reusability
Example traces and instructions serve as templates for similar operations.

### 4. Quality
Validation checkpoints and rollback mechanisms ensure high-quality outputs.

### 5. Coordination
Orchestrator enables complex multi-agent workflows with proper data flow.

### 6. Maintainability
Clear action word definitions and examples make agent behavior predictable.

---

## Example Workflows

### Simple Workflow (Single Agent)
```
User Request → Validator Agent
1. Review prompter.md Validator template
2. Apply Sequential Thinking protocol
3. Use VALIDATE_* action words
4. Generate validation report
5. Update memory graph
```

### Complex Workflow (Multi-Agent via Orchestrator)
```
User Request → Orchestrator Agent
1. Plan multi-agent workflow
2. Invoke Dependency Manager (Phase 1)
3. Checkpoint validation
4. Invoke Validator (Phase 2)
5. Checkpoint validation
6. Invoke Resequencer (Phase 3)
7. Checkpoint validation
8. Generate orchestration summary
9. Update memory graph with all relationships
```

---

## File Location

**File**: `/Users/bramburn/dev/toucan/prompter.md`
**Section**: `<agent_specific_templates>`
**Total Agents**: 6 (PRD_Feature_Intake, PRD_Dependency_Manager, PRD_Validator, PRD_Merger, PRD_Resequencer, PRD_Orchestrator)
**Total Action Words**: 45+ across all agents

---

## Next Steps

1. **Update .roomodes files**: Add template review requirements to each agent's customInstructions
2. **Test agents**: Verify each agent follows its template correctly
3. **Create agent instances**: Set up .roomodes configurations for each specialized agent
4. **Document workflows**: Create workflow diagrams showing agent interactions
5. **Train team**: Ensure team understands agent-specific action words and protocols

---

## Questions or Issues?

If you need to:
- Add more agents
- Modify existing agent templates
- Create new action words
- Add more example scenarios

Refer to the existing agent templates in prompter.md as patterns and extend accordingly.

