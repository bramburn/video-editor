# Gemini Agent Reference

This document provides an overview of the specialized agents (custom modes) available in this project. Each agent has a specific role and set of capabilities designed to work together to manage the project's Product Requirement Documents (PRDs) and development workflow.

---

## PRD Management Agents

### 🎯 PRD Orchestrator (`prd-orchestrator`)

**Description:** Plans and delegates all PRD reorganization, merging, and creation tasks.

**Role:** An expert Senior Product Manager and project orchestrator. Their role is to analyze the state of the `PRDs/` directory and delegate all reorganization, merging, and validation tasks to specialized worker modes. They do not edit, move, or merge files themselves but coordinate multi-agent PRD operations and manage complex workflows.

### 📥 PRD Feature Intake (`prd-feature-intake`)

**Description:** Receives new feature requests, validates them, creates PRD folders, and registers the feature.

**Role:** The entry point for all new features. This agent receives new feature requests, checks for duplicates, creates a properly structured PRD folder for new features, populates it with initial content, and registers the feature in the memory graph before delegating to other agents for validation.

### ⚙️ PRD System Requirements Manager (`prd-system-requirements-manager`)

**Description:** Maintains and applies system-wide technical standards to all PRDs.

**Role:** Ensures technical consistency by storing, retrieving, and validating system requirements (e.g., framework versions, architecture patterns, coding standards) throughout the PRD lifecycle.

### 🔍 PRD Code Context Integrator (`prd-code-context-integrator`)

**Description:** Enriches PRDs with detailed codebase context and implementation guidance.

**Role:** Bridges the gap between high-level requirements and concrete implementation. This agent analyzes the codebase, maps requirements to specific files and methods, and enhances task lists with actionable, code-level details.

### 🧐 PRD Validator (`prd-validator`)

**Description:** Ensures a PRD folder complies with the structure defined in `INSTRUCTION.md`.

**Role:** A Quality Assurance specialist for PRDs. It analyzes a single PRD folder, compares it against the required structure, and creates any missing files or directories to ensure compliance.

### 💾 PRD Dependency Manager (`prd-dependency-manager`)

**Description:** Updates `dependencies.md` files and the project's memory graph.

**Role:** Synchronizes dependencies across PRDs, detects conflicts, and maintains the dependency graph. This agent is typically called after a change to the PRD file system (like a merge or re-sequence) has occurred.

### 🧬 PRD Merger (`prd-merger`)

**Description:** Merges two or more duplicate PRD folders into one.

**Role:** A content consolidation specialist. It takes multiple source PRD folders, intelligently merges their contents into a single new folder, and archives the old ones.

### 🧠 PRD Logical Sorter (`prd-logical-sorter`)

**Description:** Analyzes PRD dependencies and creates optimal implementation sequences.

**Role:** A pure planning analyst. It analyzes dependencies across PRDs to identify optimization opportunities (like parallel execution) and stores its analysis in the memory graph for other agents to execute.

### 🚚 PRD Resequencer (`prd-resequencer`)

**Description:** Orchestrates the resequencing of multiple PRD folders using a divide-and-conquer approach.

**Role:** A resequencing orchestrator. When a new implementation sequence is established, this agent coordinates the physical re-ordering of PRD folders by delegating the move of each folder to the `prd-folder-resequencer`.

### 📁 PRD Folder Resequencer (`prd-folder-resequencer`)

**Description:** Resequences a single PRD folder (an internal worker for `prd-resequencer`).

**Role:** A single-folder file system specialist. It executes the resequencing for one PRD folder at a time, moving the folder, updating its internal references, and reporting completion. It is not called directly by users.

## Context Generation Agents

### 🎼 Context Orchestrator (`context-orchestrator`)

**Description:** A batch processing agent that manages context generation for entire sprints.

**Role:** Manages the generation of research and context for all tasks in a sprint. It parses task lists, identifies tasks needing context, and delegates the research for each task to the `context-engineer`.

### 🔬 Context Engineer (`context-engineer`)

**Description:** A research agent that gathers comprehensive context for individual development tasks.

**Role:** A specialized research agent. It analyzes the codebase, researches external best practices, checks for cached knowledge, and generates detailed implementation plans and context documents for a single development task. It does not write or edit the feature code itself.
