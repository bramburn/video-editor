# Context for Task 1.2: Install UV

- **Task ID**: 1.2
- **Status**: ☐ To Do
- **Description**: Install UV: Install UV package manager globally using pip or official installer.
- **Files to Modify**: System Python, shell profile

---

## 1. Current Code Analysis (Internal)

A search for existing scripts or mentions of `uv` installation within the project returned no results. The project currently relies on Poetry (as seen in `pyproject.toml`), and this task is part of the migration or setup to use `uv`.

---

## 2. External Best Practices (GitHub)

The official documentation from Astral, the creators of `uv`, recommends several installation methods:

- **Using `pip`**: `pip install uv`
- **Using `pipx`**: `pipx install uv`
- **Standalone Installers**: Shell scripts (`curl`) or PowerShell commands.

For a developer environment where Python and `pip` are already assumed to be present (from Task 1.1), using `pip` is the most direct and common method. `pipx` is a good alternative for isolating the tool in its own environment.

---

## 3. Internal Knowledge Base (Memory)

- **Knowledge Search**: A search for "uv package manager installation" confirms that `pip install uv` is the standard and recommended approach for getting started quickly.
- **Result**: External research was skipped as the standard installation procedure is well-established and known.

---

## 4. Suggested Implementation Plan

The goal is to install the `uv` package manager globally and verify its installation.

**Step 1: Install UV using pip**
- Execute the following command in the terminal:
  ```bash
  pip install uv
  ```
- **Note**: If you have both `pip` and `pip3`, prefer using `pip3` to ensure it's installed for the correct Python version.

**Step 2: Verify the Installation**
- After the installation completes, run the version command:
  ```bash
  uv --version
  ```
- **Success Criteria**: The command executes without error and prints the `uv` version (e.g., `uv 0.1.15`).
- **Failure Criteria**: The `uv` command is not found. This typically means the Python scripts/bin directory is not in the system's PATH.

**Step 3: (If Necessary) Update Shell Profile**
- If the `uv` command is not found after installation, the user's shell profile needs to be updated to include the Python scripts directory in the `PATH`.
- **For Bash/Zsh (`~/.bashrc`, `~/.zshrc`):**
  ```bash
  export PATH="$HOME/.local/bin:$PATH"
  ```
- **For Windows (PowerShell):** The Python installer usually offers to add Python to the PATH. If missed, it can be added manually via Environment Variables settings. The path is typically `%APPDATA%\Python\Python3XX\Scripts`.

---

## 5. Dependencies

- **Task 1.1: Verify Python 3.11+ Installation**: A working Python installation, which includes `pip`, is a mandatory prerequisite for this task.

---

## 6. Notes and Warnings

- **`pipx` as an Alternative**: For cleaner isolation, `pipx` is an excellent tool for installing Python command-line applications. If a developer has `pipx` installed, `pipx install uv` is a more robust alternative to a global `pip` install.
- **PATH Environment Variable**: The most common failure mode for this task is the system's `PATH` not including the directory where `pip` installs executables. The implementation plan includes a step to address this, but it can be a point of friction for developers.