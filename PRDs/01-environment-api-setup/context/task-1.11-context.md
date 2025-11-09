# Context for Task 1.11: Download spaCy Model

- **Task ID**: 1.11
- **Status**: ☐ To Do
- **Description**: Install `en_core_web_sm` model using `python -m spacy download`.
- **Files to Modify**: N/A (This action downloads data into the Python environment's site-packages, not project files).

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code` (ast-grep-mcp)
- **Query**: `find_code(pattern="spacy download", project_folder="C:\dev\video-editor\")`
- **Result**: No matches found.
- **Conclusion**: There are no existing scripts or documentation files within the project that perform spaCy model downloads. This is a new capability being added.

---

## 2. External Best Practices (github-mcp)

- **Action**: This research step was **skipped**.
- **Reason**: The procedure for downloading spaCy models is a standard, well-documented process. The internal knowledge base (`mcp-memory`) contained sufficient information, so an external search was not necessary, adhering to the memory-first research protocol.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes` (mcp-memory)
- **Query**: `search_nodes({ query: "spacy model download procedure" })`
- **Result**: The knowledge base confirms that the official and standard command-line tool for downloading and installing spaCy models is `python -m spacy download <model_name>`.
- **Conclusion**: The task description aligns with the known best practice stored in the knowledge base.

---

## 4. Suggested Implementation Plan

The goal is to download and install the small English language model for spaCy.

**Step 1: Run the Download Command**
- In the terminal (with the project's virtual environment active if applicable), execute the following command:
  ```bash
  uv run python -m spacy download en_core_web_sm
  ```
- Using `uv run` ensures that the command is executed within the context of the managed environment.

**Step 2: Observe Command Output**
- spaCy will download the model package from the web. The output will show download progress and a confirmation message upon successful installation.
- **Example Success Output**:
  ```
  ✔ Download and installation successful
  You can now load the package via spacy.load('en_core_web_sm')
  ```

**Step 3: Verify the Installation**
- To programmatically verify the model is available, you can run a short Python command.
- **Verification Command**:
  ```bash
  uv run python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('Model loaded successfully!')"
  ```
- **Success Criteria**: The command executes without raising an `OSError` and prints the success message.
- **Failure Criteria**: An `OSError` is raised, indicating spaCy cannot find the model data.

---

## 5. Dependencies

- **Task 1.10: Add spaCy Dependency**: The `spacy` library must be installed before you can use its download command.

---

## 6. Notes and Warnings

- **Network Access**: This command requires internet access to download the model from the model provider (usually GitHub releases).
- **Model Size**: The `sm` model is small (around 12-20 MB). Larger models (`md`, `lg`, `trf`) are available and can be downloaded the same way, but they take up more disk space and memory.
- **Virtual Environments**: It is crucial that this command is run in the same Python environment where `spacy` was installed. Using `uv run` handles this automatically. If not using `uv run`, ensure the correct virtual environment is activated first.