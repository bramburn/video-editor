# Context for Task 1.13: Install Dependencies

- **Task ID**: 1.13
- **Status**: ☐ To Do
- **Description**: Run `uv sync` to create virtual environment and install all dependencies.
- **Files to Modify**: N/A (This command creates/modifies a `.venv` directory, which is not a project file).

---

## 1. Current Code Analysis (Internal)

- **Assumed State**: Based on the successful completion of prior tasks (1.3 - 1.12), the following files are expected to exist at the project root:
    - `pyproject.toml`: Declaring project dependencies.
    - `uv.lock`: A lock file with the exact versions of all packages to be installed.
- **Expected Dependencies in `pyproject.toml`**:
  ```toml
  [project.dependencies]
  "moviepy"
  "ffmpeg-python"
  "librosa"
  "spacy"

  [tool.uv.dev-dependencies]
  "pytest"
  ```
- **Current State**: The libraries are declared in the configuration files, but they are not yet installed in a local environment.

---

## 2. External Best Practices (github-mcp)

- **Action**: This research step was **skipped**.
- **Reason**: The `uv sync` command is a fundamental part of the `uv` workflow. Its behavior is well-defined and was present in the internal knowledge base.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes` (mcp-memory)
- **Query**: `search_nodes({ query: "uv install from lockfile" })`
- **Result**: The knowledge base confirms that `uv sync` is the canonical command for synchronizing a virtual environment with the project's `uv.lock` file. It ensures reproducible builds by installing the exact versions specified in the lock file.

---

## 4. Suggested Implementation Plan

The goal is to create a local virtual environment and install all the project's declared dependencies into it.

**Step 1: Run the Sync Command**
- In the root directory of the project (`C:\dev\video-editor`), execute the following command:
  ```bash
  uv sync
  ```

**Step 2: Observe Command Output**
- `uv` will perform the following actions:
    1. Create a virtual environment (typically in a `.venv` directory in the project root) if one doesn't already exist.
    2. Read the `uv.lock` file.
    3. Download and install the exact versions of all specified packages into the virtual environment.
- The output will show the packages being installed.

**Step 3: Verify the Virtual Environment**
- To confirm that `uv` has created and is aware of the virtual environment, run:
  ```bash
  uv venv
  ```
- **Expected Output**: The command will print the absolute path to the virtual environment (e.g., `C:\dev\video-editor\.venv`).

**Step 4: Verify Installed Packages**
- To see a list of all packages installed in the new environment, run:
  ```bash
  uv pip list
  ```
- **Success Criteria**: The output should be a table of packages that includes `moviepy`, `ffmpeg-python`, `librosa`, `spacy`, `pytest`, and all of their respective dependencies.

---

## 5. Dependencies

- **Task 1.4, 1.6, 1.8, 1.10, 1.5(dev)**: This task relies on the `uv add` commands from previous tasks, which are responsible for populating the `pyproject.toml` and `uv.lock` files that `uv sync` consumes.

---

## 6. Notes and Warnings

- **Critical Step**: This is a critical step. Before this command is run, the dependencies are merely *declared*. After this command, they are *installed* and usable in a local environment.
- **`.venv` Directory**: The `.venv` directory created by `uv` should be added to the project's `.gitignore` file to avoid committing the entire virtual environment to version control.
- **Prerequisite Failure**: If `pyproject.toml` or `uv.lock` do not exist when this command is run, it will fail. This indicates that the preceding `uv init` and `uv add` tasks were not completed successfully and must be run first.