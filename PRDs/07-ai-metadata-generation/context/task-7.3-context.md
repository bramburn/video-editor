# Task 7.3: Implement Description and Tag Generation System

## 1. Objective
Build two distinct AI-powered services that use the `analysis_document` (from Task 7.1) to generate:
1.  A comprehensive, SEO-friendly video description.
2.  A list of relevant tags and keywords for discoverability.

## 2. Research & Analysis - Prompt Engineering

Following the same principles as title generation, the key is to use role-based, specific prompts that clearly define the context and the desired output format.

### Master Prompt for Descriptions

**System Prompt:**
```
You are a world-class YouTube content strategist and SEO expert. Your task is to write a compelling video description based on a detailed content analysis.
```

**User Prompt Template:**
```
Here is the analysis of a video:
---
[ANALYSIS_DOCUMENT_JSON]
---

Based on the analysis above, please write a video description with the following characteristics:

1.  **Length:** 2-3 paragraphs.
2.  **Content:** Start with an engaging hook based on the video's summary. Naturally incorporate the following primary keywords: [PRIMARY_KEYWORDS_LIST].
3.  **Structure:** End the description with a call-to-action, prompting viewers to like, subscribe, and comment on what they thought.
4.  **Hashtags:** Include 3-5 relevant hashtags at the very end.
5.  **Output:** Return only the description text. Do not include a title or any other commentary.
```

### Master Prompt for Tags

**System Prompt:**
```
You are a highly specialized SEO and video discovery expert. Your task is to generate a list of relevant tags and keywords for a video based on a detailed content analysis.
```

**User Prompt Template:**
```
Here is the analysis of a video:
---
[ANALYSIS_DOCUMENT_JSON]
---

Based on the analysis above, please generate a list of 20 relevant tags for the video.

1.  **Content:** The tags should be based on the primary keywords, visual labels, and trending topics from the analysis.
2.  **Mix:** Include a healthy mix of broad-category tags (e.g., "Tech Review") and specific, niche tags (e.g., "iPhone 15 Pro camera test").
3.  **Output Format:** Return the tags as a single line of comma-separated values. Do not use a numbered list or add any other text.

Example output:
Tag One,Tag Two,Another Tag,Specific Long-Tail Tag
```

## 3. Implementation Plan

### File Structure
1.  **New Modules:**
    - `src/metadata/description_generator.py`
    - `src/metadata/tag_generator.py`
2.  **New Unit Tests:**
    - `tests/unit/metadata/test_description_generator.py`
    - `tests/unit/metadata/test_tag_generator.py`

### Step 1: Implement `DescriptionGenerator` Service

**`DescriptionGenerator` (`src/metadata/description_generator.py`)**
- The class will be initialized with an `OpenAIClient`.
- Implement the main method: `generate_description(analysis_document: dict) -> str`.
- This method will:
    1.  Extract the primary keywords from the `analysis_document` to insert into the prompt.
    2.  Populate the description prompt template.
    3.  Call the `OpenAIClient` and return the resulting text directly.

### Step 2: Implement `TagGenerator` Service

**`TagGenerator` (`src/metadata/tag_generator.py`)**
- The class will be initialized with an `OpenAIClient`.
- Implement the main method: `generate_tags(analysis_document: dict) -> list[str]`.
- This method will:
    1.  Populate the tag prompt template.
    2.  Call the `OpenAIClient`.
    3.  Receive the single-line, comma-separated string response.
    4.  Parse the string into a Python list of strings (e.g., `[tag.strip() for tag in response.split(',')]`).
    5.  Return the list of tags.

### Step 3: Testing Strategy

**`test_description_generator.py`**
- Mock the `OpenAIClient`.
- **Test `test_generate_description_constructs_correct_prompt`**:
    - Create a sample `analysis_document`.
    - Call `generate_description`.
    - Assert that the prompt sent to the mocked client contains the summary and keywords from the sample document.

**`test_tag_generator.py`**
- Mock the `OpenAIClient`.
- **Test `test_generate_tags_constructs_correct_prompt`**:
    - Create a sample `analysis_document`.
    - Call `generate_tags`.
    - Assert that the prompt sent to the mocked client contains the instruction for comma-separated output and includes content from the analysis document.
- **Test `test_tag_parsing`**:
    - Configure the mocked client to return a comma-separated string: `"Tag One, Tag Two, Tag Three"`.
    - Call `generate_tags`.
    - Assert that the method returns the list `['Tag One', 'Tag Two', 'Tag Three']`.
