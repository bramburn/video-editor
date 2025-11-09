# Context for Task 1.10: Add spaCy Dependency

- **Task ID**: 1.10
- **Status**: ☐ To Do
- **Description**: Add `spaCy` using `uv add spacy` for NLP processing.
- **Files to Modify**: `pyproject.toml`, `uv.lock`

---

## 1. Current Code Analysis (Internal)

- The `pyproject.toml` file exists and contains previously added dependencies.
- The `[project.dependencies]` array will be appended with the `spacy` package.
- The `uv.lock` file will be updated to include `spacy` and its transitive dependencies.

---

## 2. External Best Practices (GitHub)

The standard method for adding a new dependency to a `uv`-managed project is the `uv add` command. `spaCy` is a widely-used library for Natural Language Processing (NLP) in Python.

It's important to note that installing the `spacy` library does not include the language models, which are needed for most NLP tasks. The models are downloaded in a separate step (covered in Task 1.11). This task focuses only on adding the core library.

---

## 3. Internal Knowledge Base (Memory)

- **Knowledge Search**: A search for "uv add dependency" confirms `uv add <package>` is the correct command. A search for "spacy installation" confirms that the library and models are installed separately.
- **Result**: This is a standard operation. No external research was required.

---

## 4. Suggested Implementation Plan

The goal is to add the `spacy` library as a project dependency for NLP tasks.

**Step 1: Run `uv add` Command**
- In the root directory of the project (`C:\dev\video-editor`), execute the following command:
  ```bash
  uv add spacy
  ```

**Step 2: Observe Command Output**
- `uv` will resolve the dependencies for `spacy` and update the lock file. `spaCy` has a number of its own dependencies, such as `thinc`, `cymem`, `preshed`, and `srsly`.

**Step 3: Verify `pyproject.toml` Changes**
- After the command completes, inspect the `pyproject.toml` file.
- **Expected Change**: The `[project.dependencies]` array should now contain `spacy`.
  ```toml
  [project]
  # ... other project metadata
  dependencies = [
      "moviepy",
      "ffmpeg-python",
      "librosa",
      "spacy",
  ]

  # ... other sections
  ```

**Step 4: Verify `uv.lock` Update**
- Check the modification timestamp of the `uv.lock` file to ensure it has been updated.

---

## 5. Dependencies

- **Task 1.3: Initialize UV Project**: The `pyproject.toml` file must exist and be initialized for `uv`.

---

## 6. Notes and Warnings

- **Library Only**: This step installs the `spaCy` library, but **not** any language models. Without a model, `spaCy`'s functionality is very limited. The next task (1.11) is crucial for making `spaCy` useful.
- **Dependencies**: `spaCy` comes with a set of dependencies that are optimized for performance. If there are any version conflicts with other libraries (unlikely at this early stage), `uv` will report them during the resolution step.