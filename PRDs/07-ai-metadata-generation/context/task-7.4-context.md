# Task 7.4: Create Platform-Specific Optimization Engine

## 1. Objective
Develop a service that takes the generic, high-quality metadata generated in previous tasks and adapts it to the specific best practices, constraints, and algorithmic preferences of target platforms like TikTok, Instagram Reels, and YouTube Shorts.

## 2. Research & Analysis - Platform Best Practices

Different platforms require different metadata strategies to maximize reach and engagement.

| Platform        | Title Strategy                               | Description / Caption Strategy                                  | Hashtag Strategy                               |
|-----------------|----------------------------------------------|-----------------------------------------------------------------|------------------------------------------------|
| **YouTube Shorts**  | Concise, keyword-rich. Under 70 chars is ideal. | Short but descriptive. Include keywords.                        | 3-5 relevant tags. **Must include `#Shorts`**. |
| **TikTok**          | Not a separate field. Part of the caption. | Very short, punchy, and engaging. Under 150 chars total.        | 3-5 trending and niche hashtags.               |
| **Instagram Reels** | Not a separate field. Part of the caption. | Can be longer, up to 2,200 chars. Good for storytelling.        | 5-15 relevant hashtags. Quality over quantity. |

### Core Strategy: Rules + AI
A hybrid approach will be most effective:
1.  **Rule-Based Logic:** Apply hard constraints like character limits and mandatory hashtags (e.g., `#Shorts` for YouTube).
2.  **AI-Powered Adaptation:** Use an LLM for nuanced tasks like rewriting a description to match a platform's tone (e.g., making a formal description more casual and punchy for TikTok).

## 3. Prompt Engineering for Adaptation

A master prompt is needed to instruct the LLM to rewrite existing content for a new target audience and format.

**System Prompt:**
```
You are an expert social media manager who is a master of adapting content for different platforms. You know the specific tone, style, and formatting that works best for each one.
```

**User Prompt Template for Rewriting:**
```
I have a generic video description and a list of potential tags. I need you to adapt them for [PLATFORM].

Generic Description:
---
[GENERIC_DESCRIPTION]
---

Available Tags:
---
[TAG_LIST]
---

Please perform the following actions:
1.  Rewrite the description to be more suitable for [PLATFORM]. It should be [TONE_ADJECTIVE] and no more than [CHARACTER_LIMIT] characters.
2.  From the "Available Tags" list, select the [HASHTAG_COUNT] most relevant tags and format them as hashtags for the new description.
3.  Combine the rewritten description and the selected hashtags into a single block of text.

Return only the final, combined text block. Do not add any other commentary.
```

## 4. Implementation Plan

### File Structure
1.  **New Module:**
    - `src/metadata/platform_optimizer.py`
2.  **New Unit Tests:**
    - `tests/unit/metadata/test_platform_optimizer.py`

### Step 1: Implement the `PlatformOptimizer` Service

**`PlatformOptimizer` (`src/metadata/platform_optimizer.py`)**
- The class will be initialized with an `OpenAIClient`.
- It will contain a configuration dictionary for platform-specific rules.
  ```python
  PLATFORM_RULES = {
      'youtube_shorts': {'char_limit': 1000, 'tone': 'informative and concise', 'hashtag_count': 5, 'mandatory_hashtags': ['#Shorts']},
      'tiktok': {'char_limit': 150, 'tone': 'casual and punchy', 'hashtag_count': 4},
      'instagram_reels': {'char_limit': 2200, 'tone': 'engaging and story-driven', 'hashtag_count': 10},
  }
  ```
- Implement the main method: `optimize_for_platform(generic_metadata: dict, platform: str) -> dict`.
- This method will:
    1.  Look up the rules for the given `platform` from the `PLATFORM_RULES` dictionary.
    2.  **Title Optimization:** Apply rule-based logic. For YouTube Shorts, truncate the best generic title to fit the limit. For TikTok/Reels, the title is part of the caption, so this step is skipped.
    3.  **Description/Caption Optimization:**
        - Populate the adaptation prompt template with the generic description, tags, and the platform-specific rules (tone, char_limit, hashtag_count).
        - Call the `OpenAIClient` to get the rewritten, platform-specific caption.
    4.  **Final Assembly:** Return a new dictionary containing the optimized metadata for that platform (e.g., `{'platform': 'tiktok', 'caption': '... rewritten text with hashtags ...'}`).

### Step 2: Testing Strategy

**`test_platform_optimizer.py`**
- Mock the `OpenAIClient`.
- Create a sample `generic_metadata` dictionary containing a long description and a list of 10 tags.
- **Test 1: `test_youtube_shorts_optimization`**
    - Call `optimize_for_platform` with `platform='youtube_shorts'`.
    - The method will call the LLM to rewrite the description. Configure the mock to return a specific string.
    - Assert that the final returned string contains the mandatory `#Shorts` hashtag, which should be added by the optimizer function *after* the LLM call.
- **Test 2: `test_tiktok_prompt_construction`**
    - Call `optimize_for_platform` with `platform='tiktok'`.
    - Capture the prompt sent to the mocked `OpenAIClient`.
    - Assert that the prompt correctly instructs the LLM to rewrite for "TikTok", to be "casual and punchy", and to stay under "150 characters".
- **Test 3: `test_reels_prompt_construction`**
    - Call `optimize_for_platform` with `platform='instagram_reels'`.
    - Capture the prompt sent to the mocked `OpenAIClient`.
    - Assert that the prompt correctly instructs the LLM to be "engaging and story-driven" and to use "10" hashtags.
