# Task 7.2: Develop Title Generation System

## 1. Objective
Create an AI-powered service that uses the `analysis_document` from Task 7.1 to generate a list of diverse, high-quality video title options. The service must be able to produce titles in various styles (e.g., "Informative," "Clickbait") and adhere to platform-specific constraints.

## 2. Research & Analysis - Prompt Engineering

The success of this task hinges on effective prompt engineering. The key is to provide the LLM with a clear role, rich context, and explicit instructions for the desired output format and style.

### Master Prompt Template
We will use a "master prompt" that can be programmatically filled. This ensures consistency and allows for easy iteration on the prompt logic.

**System Prompt:**
```
You are an expert social media marketer and copywriter specializing in viral video content. Your task is to generate compelling video titles based on a detailed content analysis.
```

**User Prompt Template:**
```
Here is the analysis of a video:
---
[ANALYSIS_DOCUMENT_JSON]
---

Based on the analysis above, please generate [COUNT] video titles that fit the following criteria:

1.  **Style:** [STYLE]
2.  **Platform:** [PLATFORM]
3.  **Tone:** Engaging and highly clickable.
4.  **Constraint:** Titles must be under [CHARACTER_LIMIT] characters.
5.  **Output Format:** Return your response as a numbered list. Do not include any other text, commentary, or quotation marks.

**Style Guide:**
- **Informative:** Clear, direct, and keyword-rich. Tells the viewer exactly what the video is about.
- **Clickbait:** Creates a curiosity gap, uses power words, and evokes strong emotion. Makes the user feel they have to know the answer.
- **Question:** Poses an intriguing question that the video answers.
- **Creative:** Whimsical, metaphorical, or exceptionally clever.

Generate the titles now.
```

This template structure allows the `TitleGenerator` service to dynamically insert the context from the analysis engine and specify the desired output, ensuring the LLM has all the information it needs.

## 3. Implementation Plan

### File Structure
1.  **New Module:**
    - `src/metadata/title_generator.py`
2.  **New Unit Tests:**
    - `tests/unit/metadata/test_title_generator.py`

### Step 1: Implement the `TitleGenerator` Service

**`TitleGenerator` (`src/metadata/title_generator.py`)**
- The class will be initialized with an `OpenAIClient` instance.
- It will store the prompt templates as constants or load them from a file.
- Implement the main method: `generate_titles(analysis_document: dict, style: str, count: int, platform: str) -> list[dict]`.
- This method will:
    1.  Select the appropriate character limit based on the `platform` (e.g., YouTube: 100, Shorts: 70).
    2.  Populate the user prompt template with the provided arguments and the JSON-stringified `analysis_document`.
    3.  Call the `OpenAIClient` with the system and user prompts.
    4.  Parse the AI's response. The response is expected to be a simple numbered list, which can be split by newlines and cleaned up.
    5.  For each generated title string, create a `TitleOption` dictionary matching the data model in the PRD (e.g., `{'text': title_str, 'style': style, ...}`).
    6.  Return the list of `TitleOption` dictionaries.

### Step 2: Define the Data Model
The output should be a list of objects conforming to the `TitleOption` class defined in the PRD.

```python
# from pydantic import BaseModel

# class TitleOption(BaseModel):
#     text: str
#     style: str
#     platform: str
#     confidence_score: float = 0.0 # Placeholder for now
#     predicted_engagement: float = 0.0 # Placeholder for now
```

### Step 3: Testing Strategy

The goal is to test the prompt construction logic, not the AI's creative output.

**`test_title_generator.py`**
- Use `pytest` and `unittest.mock`.
- In the test setup, mock the `OpenAIClient`.
- **Test 1: `test_generate_titles_constructs_correct_prompt`**
    - Create a sample `analysis_document` dictionary.
    - Instantiate the `TitleGenerator` with the mocked client.
    - Call `generate_titles` with specific arguments (e.g., `style='Clickbait'`, `platform='YouTube'`).
    - Use `mock_client.chat.completions.create.assert_called_once()` to capture the arguments sent to the OpenAI API.
    - Extract the `messages` payload from the call arguments.
    - Assert that the user prompt string contains the correct substrings:
        - `"style": "Clickbait"`
        - `"platform": "YouTube"`
        - `"constraint": "100 characters"`
        - A snippet from the sample `analysis_document`.
- **Test 2: `test_parsing_of_llm_response`**
    - Configure the mocked `OpenAIClient` to return a `MagicMock` response object containing a predefined, numbered list string (e.g., `"1. This is title one\n2. This is title two"`).
    - Call `generate_titles`.
    - Assert that the method returns a list of two `TitleOption` objects and that their `text` fields match the parsed strings.
