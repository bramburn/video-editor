# Context for Task 1.12: Test spaCy Integration

- **Task ID**: 1.12
- **Status**: ☐ To Do
- **Description**: Verify spaCy can process text and extract linguistic features.
- **Files to Modify**: `tests/test_spacy.py`

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code` (ast-grep-mcp)
- **Query**: `find_code(pattern="spacy.load", project_folder="C:\dev\video-editor\")`
- **Result**: No matches found.
- **Conclusion**: This test will be the first piece of code in the project to actively load and use a spaCy model. The `tests/` directory exists, but a new file `tests/test_spacy.py` will need to be created.

---

## 2. External Best Practices (github-mcp)

- **Action**: This research step was **skipped**.
- **Reason**: The basic usage pattern for spaCy is well-documented and was present in the internal knowledge base (`mcp-memory`).

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes` (mcp-memory)
- **Query**: `search_nodes({ query: "spacy basic usage test" })`
- **Result**: The knowledge base confirms the standard "hello world" for spaCy is to:
    1. Load a model using `spacy.load()`.
    2. Process a text string to create a `Doc` object.
    3. Iterate through the tokens in the `Doc` to check for linguistic attributes (e.g., part-of-speech, named entities).
- **Conclusion**: The planned test aligns with known best practices.

---

## 4. Suggested Implementation Plan

The goal is to create a `pytest` test that confirms the installed spaCy model can be loaded and used for basic NLP tasks.

**Step 1: Create the Test File**
- Create a new file named `tests/test_spacy.py`.

**Step 2: Write the Pytest Test Case**
- Add the following content to `tests/test_spacy.py`. This test loads the small English model, processes a sentence, and verifies that named entity recognition (NER) is working.

  ```python
  import pytest
  import spacy

  def test_spacy_model_loads_and_processes_text():
      """
      Tests that the 'en_core_web_sm' model can be loaded and can
      process text to identify linguistic features like named entities.
      """
      model_name = "en_core_web_sm"
      try:
          # 1. Load the installed model
          nlp = spacy.load(model_name)
      except OSError:
          pytest.fail(
              f"spaCy model '{model_name}' not found. "
              f"Please run 'python -m spacy download {model_name}' first."
          )

      # 2. Process a sample text
      text = "Apple is looking at buying U.K. startup for $1 billion"
      doc = nlp(text)

      # 3. Verify that the NLP pipeline ran
      # Check if Named Entity Recognition (NER) is working
      assert len(doc.ents) > 0, "No entities found in the text."

      # Find a specific entity
      apple_entity = next((ent for ent in doc.ents if ent.text == "Apple"), None)
      assert apple_entity is not None, "Could not find 'Apple' as an entity."
      assert apple_entity.label_ == "ORG", f"'Apple' should be an ORG, but was {apple_entity.label_}"

      # Check if Part-of-Speech (POS) tagging is working
      assert doc[0].pos_ == "PROPN", f"POS for 'Apple' should be PROPN, but was {doc[0].pos_}"

  ```

**Step 3: Run the Test**
- Execute the test using `uv run`.
  ```bash
  uv run pytest tests/test_spacy.py
  ```
- **Success Criteria**: The test passes, confirming the model loads and the NLP pipeline (NER, POS) is functional.
- **Failure Criteria**: The test fails, most likely with an `OSError` if the model isn't found, or an `AssertionError` if the NLP components are not working as expected.

---

## 5. Dependencies

- **Task 1.10: Add spaCy Dependency**: The `spacy` library must be installed.
- **Task 1.11: Download spaCy Model**: The `en_core_web_sm` model must be downloaded and installed in the correct Python environment.

---

## 6. Notes and Warnings

- **Model Loading Time**: Loading a spaCy model can take a second or two, making tests that use it slightly slower than simple unit tests. For larger test suites, it's common to load the model once as a `pytest` fixture to speed up testing.
- **Specificity of Model**: The assertions in this test are specific to the `en_core_web_sm` model. Different models or model versions might produce slightly different results (e.g., different entity labels).
- **Test Portability**: This test will fail if run in an environment where the model has not been downloaded. The error message in the `try...except` block is designed to guide the user to the correct solution.