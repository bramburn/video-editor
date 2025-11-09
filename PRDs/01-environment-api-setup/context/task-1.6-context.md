# Context for Task 1.6: Add FFmpeg-Python Dependency

- **Task ID**: 1.6
- **Status**: ☐ To Do
- **Description**: Add `ffmpeg-python` using `uv add ffmpeg-python` for video encoding.
- **Files to Modify**: `pyproject.toml`, `uv.lock`

---

## 1. Current Code Analysis (Internal)

- The `pyproject.toml` file is expected to exist and contain `moviepy` as a dependency from Task 1.4.
- The `[project.dependencies]` array will be modified to include the new package.
- The `uv.lock` file, which was created in Task 1.4, will be updated to include the resolved dependencies for `ffmpeg-python`.

---

## 2. External Best Practices (GitHub)

The standard method for adding a new dependency to a `uv`-managed project is the `uv add` command. This is the documented and recommended approach from Astral, the creators of `uv`.

It is important to distinguish between the `ffmpeg-python` library and the FFmpeg software itself.
- `ffmpeg-python` is a Python wrapper that provides bindings to the FFmpeg command-line tool.
- **FFmpeg** is a separate, system-level software package that must be installed for `ffmpeg-python` (and `moviepy`) to function. This task only covers the installation of the Python wrapper.

---

## 3. Internal Knowledge Base (Memory)

- **Knowledge Search**: A search for "uv add dependency" confirms `uv add <package>` is the correct command. A search for "ffmpeg-python" confirms it is a wrapper and not the executable.
- **Result**: This is a standard operation. No external research was required.

---

## 4. Suggested Implementation Plan

The goal is to add the `ffmpeg-python` library as a project dependency.

**Step 1: Run `uv add` Command**
- In the root directory of the project (`C:\dev\video-editor`), execute the following command:
  ```bash
  uv add ffmpeg-python
  ```

**Step 2: Observe Command Output**
- `uv` will resolve the dependencies for `ffmpeg-python`, download the necessary package information, and update the lock file.

**Step 3: Verify `pyproject.toml` Changes**
- After the command completes, inspect the `pyproject.toml` file.
- **Expected Change**: The `[project.dependencies]` array should now contain `ffmpeg-python`.
  ```toml
  [project]
  # ... other project metadata
  dependencies = [
      "moviepy",
      "ffmpeg-python",
  ]

  # ... other sections
  ```

**Step 4: Verify `uv.lock` Update**
- Check the modification timestamp of the `uv.lock` file to ensure it has been updated by the `uv add` command. Its contents will have changed to include the newly resolved dependencies.

---

## 5. Dependencies

- **Task 1.3: Initialize UV Project**: The `pyproject.toml` file must exist and be initialized for `uv`.
- **System Dependency (Implicit)**: While this task only adds the Python library, the ultimate utility of this library depends on the **FFmpeg executable** being installed on the system and available in the system's PATH. This is covered in other tasks and documentation (`dependencies.md`).

---

## 6. Notes and Warnings

- **Wrapper, Not Executable**: It is crucial to remember that this step does **not** install the FFmpeg software. It only installs the Python library that calls the software. The developer must ensure FFmpeg itself is installed separately.
- **`moviepy` vs. `ffmpeg-python`**: `moviepy` uses FFmpeg implicitly for reading and writing video files. `ffmpeg-python` provides more direct, fine-grained control over FFmpeg's functionality, allowing for complex filter graphs and operations that `moviepy` might not expose. Both are useful and can coexist.