# Context for Task 1.15: Add Assembly.ai SDK

- **Task ID**: 1.15
- **Status**: ☐ To Do
- **Description**: Add `assemblyai` package to `pyproject.toml`.
- **Files to Modify**: `pyproject.toml`, `uv.lock`

---

## 1. Current Code Analysis (Internal)

- The `pyproject.toml` file exists and contains a list of previously added dependencies.
- The `[project.dependencies]` array will be appended with the `assemblyai` package.
- The `uv.lock` file will be updated to include `assemblyai` and its specific dependencies (like `httpx`, `websockets`, etc.).

---

## 2. External Best Practices (github-mcp)

- **Action**: This research step was **skipped**.
- **Reason**: The process for adding a dependency via `uv` is a standard internal procedure. The package name `assemblyai` is specified in the task. Therefore, no external research was necessary.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes` (mcp-memory)
- **Query**: `search_nodes({ query: "uv add dependency" })`
- **Result**: The knowledge base confirms that `uv add <package_name>` is the correct and standard command for adding a new project dependency.

---

## 4. Suggested Implementation Plan

The goal is to add the official AssemblyAI Python SDK as a project dependency.

**Step 1: Run `uv add` Command**
- In the root directory of the project (`C:\dev\video-editor`), execute the following command:
  ```bash
  uv add assemblyai
  ```

**Step 2: Observe Command Output**
- `uv` will resolve the dependencies for the `assemblyai` package and update the `uv.lock` file.

**Step 3: Verify `pyproject.toml` Changes**
- After the command completes, inspect the `pyproject.toml` file.
- **Expected Change**: The `[project.dependencies]` array should now contain `assemblyai`.
  ```toml
  [project]
  # ... other project metadata
  dependencies = [
      "moviepy",
      "ffmpeg-python",
      "librosa",
      "spacy",
      "assemblyai",
  ]

  # ... other sections
  ```

**Step 4: Verify `uv.lock` Update**
- Check the modification timestamp of the `uv.lock` file to ensure it has been updated with the new package and its resolved dependencies.

**Step 5: Sync the Environment**
- To make the newly added package available for use and testing, run `uv sync`.
  ```bash
  uv sync
  ```
- This will install the `assemblyai` package into the `.venv` virtual environment.

---

## 5. Dependencies

- **Task 1.3: Initialize UV Project**: The `pyproject.toml` file must exist and be initialized for `uv`.

---

## 6. Notes and Warnings

- **SDK Version**: By default, `uv add` will select the latest stable version of the package that satisfies all other project constraints. If a specific version is needed, the command would be `uv add "assemblyai==x.y.z"`.
- **Syncing**: Remember that `uv add` only declares the dependency. `uv sync` is required to actually install it into the local virtual environment so it can be imported and used in the code.