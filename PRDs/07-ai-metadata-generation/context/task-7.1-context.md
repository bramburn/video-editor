# Task 7.1: Build Content Analysis Engine

## 1. Objective
Implement the foundational service that analyzes video content from multiple sources (transcript, visuals, trends) and synthesizes the findings into a single, structured "analysis document." This document will serve as the rich context needed for the downstream AI generation tasks (title, description, etc.).

## 2. Research & Analysis

This task requires orchestrating three types of analysis:
1.  **Transcript Analysis:** Summarization, keyword extraction, and sentiment analysis. This can be achieved using the existing OpenAI API client.
2.  **Visual Analysis:** Identifying objects, scenes, and activities within the video itself. The best tool for this is the **Google Cloud Video Intelligence API**.
3.  **Trend Analysis:** Finding related trending topics and queries for the keywords found in the transcript. The **`pytrends`** Python library is the standard tool for interacting with Google Trends.

### Google Cloud Video Intelligence API
- **Purpose:** To analyze the video file directly and extract visual labels (e.g., "dog," "beach," "car"), providing context that isn't in the transcript.
- **Implementation:** A new API client must be created. This client will call the Google Cloud library. The key method is `annotate_video` with the `LABEL_DETECTION` feature.

### `pytrends` for Google Trends
- **Purpose:** To add a layer of timeliness and relevance by finding what's currently trending in relation to the video's core topics.
- **Implementation:** A new client will be created that wraps the `pytrends` library. It will take keywords from the transcript analysis and return lists of "top" and "rising" related queries.

## 3. Implementation Plan

### File Structure
1.  **New API Clients:**
    - `src/api_clients/google_video_intelligence.py`
    - `src/api_clients/google_trends.py`
2.  **New Service:**
    - `src/metadata/analysis_engine.py`
3.  **New Tests:**
    - `tests/unit/api_clients/test_google_video_intelligence.py`
    - `tests/unit/api_clients/test_google_trends.py`
    - `tests/integration/metadata/test_analysis_engine.py`

### Step 1: Create API Clients

**`GoogleVideoIntelligenceClient` (`src/api_clients/google_video_intelligence.py`)**
- Create a class that initializes the `videointelligence.VideoIntelligenceServiceClient`.
- Implement a method `analyze_video(video_uri: str) -> list[str]`.
- This method will:
    - Call the API's `annotate_video` function.
    - Specify the `LABEL_DETECTION` feature.
    - Process the results to return a simple list of unique entity labels (e.g., `['animal', 'dog', 'outdoors']`).

**`GoogleTrendsClient` (`src/api_clients/google_trends.py`)**
- Create a class that wraps the `pytrends.request.TrendReq` object.
- Implement a method `get_related_topics(keywords: list[str]) -> dict`.
- This method will:
    - Call `pytrend.build_payload()` with the primary keyword.
    - Call `pytrend.related_queries()` to get top and rising queries.
    - Return a dictionary like `{'top': [...], 'rising': [...]}`.

### Step 2: Create the `AnalysisEngine` Service

**`AnalysisEngine` (`src/metadata/analysis_engine.py`)**
- This class will orchestrate the analysis process.
- It will be initialized with the clients: `OpenAIClient`, `GoogleVideoIntelligenceClient`, `GoogleTrendsClient`.
- Implement a primary method: `analyze(transcript: str, video_uri: str) -> dict`.
- The `analyze` method will perform the following sequence:
    1.  **Transcript Analysis:** Call the `OpenAIClient` to:
        - Summarize the transcript.
        - Extract the top 3-5 keywords.
        - Determine the overall sentiment (e.g., 'Positive', 'Neutral', 'Negative').
    2.  **Visual Analysis:** Call `GoogleVideoIntelligenceClient.analyze_video()` with the `video_uri` to get visual labels.
    3.  **Trend Analysis:** Call `GoogleTrendsClient.get_related_topics()` with the keywords extracted from the transcript.
    4.  **Synthesize Output:** Combine all the results into a single, structured dictionary.

### Step 3: Define the Data Structure

The final "analysis document" produced by the engine should look like this:
```json
{
    "transcript_summary": "A summary of the video's content...",
    "primary_keywords": ["keyword1", "keyword2", "keyword3"],
    "sentiment": "Positive",
    "visual_labels": ["outdoors", "nature", "animal", "dog"],
    "trending_topics": {
        "top": ["related query 1", "related query 2"],
        "rising": ["breakout query 1"]
    }
}
```

### Step 4: Testing Strategy

- **`test_google_video_intelligence.py`**:
    - Mock the `videointelligence.VideoIntelligenceServiceClient`.
    - Write a test that calls `analyze_video` and asserts that the client correctly processes the mocked API response into a simple list.
- **`test_google_trends.py`**:
    - Mock the `pytrends.request.TrendReq` object.
    - Write a test that calls `get_related_topics` and asserts that the mocked `related_queries()` data is returned correctly.
- **`test_analysis_engine.py`**:
    - This is an integration test.
    - Mock the three clients (`OpenAIClient`, `GoogleVideoIntelligenceClient`, `GoogleTrendsClient`).
    - In your test, have each mocked client return a predefined, sample response.
    - Call the `AnalysisEngine.analyze()` method.
    - Assert that the final dictionary produced by the engine correctly combines the data from the three mocked sources.
