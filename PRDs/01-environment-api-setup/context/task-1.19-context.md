# Context for Task 1.19: Add OpenAI SDK

- **Task ID**: 1.19
- **Status**: ☐ To Do
- **Description**: Add `openai` package to `pyproject.toml`.
- **Files to Modify**: `pyproject.toml`, `uv.lock`

---

## 1. Current Code Analysis (Internal)

- The `pyproject.toml` file exists and contains a list of previously added dependencies.
- The `[project.dependencies]` array will be appended with the `openai` package.
- The `uv.lock` file will be updated to include `openai` and its specific dependencies (like `anyio`, `distro`, `httpx`, etc.).

---

## 2. External Best Practices (github-mcp)

- **Action**: This research step was **skipped**.
- **Reason**: The process for adding a dependency via `uv` is a standard internal procedure. The package name `openai` is specified in the task. Therefore, no external research was necessary.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes` (mcp-memory)
- **Query**: `search_nodes({ query: "uv add dependency" })`
- **Result**: The knowledge base confirms that `uv add <package_name>` is the correct and standard command for adding a new project dependency.

---

## 4. Suggested Implementation Plan

The goal is to add the official OpenAI Python SDK as a project dependency.

**Step 1: Run `uv add` Command**
- In the root directory of the project (`C:\dev\video-editor`), execute the following command:
  ```bash
  uv add openai
  ```

**Step 2: Observe Command Output**
- `uv` will resolve the dependencies for the `openai` package and update the `uv.lock` file.

**Step 3: Verify `pyproject.toml` Changes**
- After the command completes, inspect the `pyproject.toml` file.
- **Expected Change**: The `[project.dependencies]` array should now contain `openai`.
  ```toml
  [project]
  # ... other project metadata
  dependencies = [
      # ... other dependencies
      "assemblyai",
      "fastapi",
      "uvicorn[standard]",
      "openai",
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
- This will install the `openai` package into the `.venv` virtual environment.

---

## 5. Dependencies

- **Task 1.3: Initialize UV Project**: The `pyproject.toml` file must exist and be initialized for `uv`.

---

## 6. Notes and Warnings

- **SDK Version**: By default, `uv add` will select the latest stable version of the package. For OpenAI, this is typically the `v1.x` series. If a specific version is needed, the command would be `uv add "openai==x.y.z"`.
- **Syncing**: Remember that `uv add` only declares the dependency. `uv sync` is required to actually install it into the local virtual environment so it can be imported and used in the code.