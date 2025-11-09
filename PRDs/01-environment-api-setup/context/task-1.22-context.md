# Context for Task 1.22: Add Pexels API SDK

- **Task ID**: 1.22
- **Status**: ☐ To Do
- **Description**: Add `pexels-API` package to `pyproject.toml`.
- **Files to Modify**: `pyproject.toml`, `uv.lock`

---

## 1. Current Code Analysis (Internal)

- The `pyproject.toml` file exists and is ready to be updated with a new dependency.
- The `uv.lock` file will be resolved and updated to include `pexels-API` and its dependencies.

---

## 2. External Best Practices (github-mcp)

- **Action**: This research step was **skipped**.
- **Reason**: The task is a standard package installation. The package name is provided, and the installation command is part of the standard `uv` workflow.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes` (mcp-memory)
- **Query**: `search_nodes({ query: "uv add dependency" })`
- **Result**: The knowledge base confirms that `uv add <package_name>` is the correct command for adding a new project dependency.

---

## 4. Suggested Implementation Plan

The goal is to add the `pexels-API` Python wrapper as a project dependency.

**Step 1: Run `uv add` Command**
- In the root directory of the project (`C:\dev\video-editor`), execute the following command:
  ```bash
  uv add pexels-API
  ```

**Step 2: Observe Command Output**
- `uv` will find the package on PyPI, resolve its dependencies, and update `pyproject.toml` and `uv.lock`.

**Step 3: Verify `pyproject.toml` Changes**
- After the command completes, inspect the `pyproject.toml` file.
- **Expected Change**: The `[project.dependencies]` array should now contain `pexels-api`. Note that `uv` will normalize the name to be lowercase.
  ```toml
  [project]
  # ... other project metadata
  dependencies = [
      # ... other dependencies
      "openai",
      "pexels-api",
  ]

  # ... other sections
  ```

**Step 4: Verify `uv.lock` Update**
- Check the modification timestamp of the `uv.lock` file to ensure it has been updated.

**Step 5: Sync the Environment**
- To install the package into the local virtual environment, run `uv sync`.
  ```bash
  uv sync
  ```
- **Verification**: Run `uv pip list | findstr pexels-api` to confirm the package is installed.

---

## 5. Dependencies

- **Task 1.3: Initialize UV Project**: The `pyproject.toml` file must exist and be initialized for `uv`.

---

## 6. Notes and Warnings

- **Package Name**: The package name on PyPI is `pexels-API`. `uv` will automatically normalize this to `pexels-api` in the `pyproject.toml` metadata, which is standard behavior.
- **Syncing**: `uv add` only updates the dependency files. `uv sync` is required to actually install the package into the environment for use.