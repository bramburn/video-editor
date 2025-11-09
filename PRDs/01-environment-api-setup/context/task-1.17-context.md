# Context for Task 1.17: Test Assembly.ai Connection

- **Task ID**: 1.17
- **Status**: ☐ To Do
- **Description**: Verify client can connect and submit a basic transcription job.
- **Files to Modify**: `tests/test_assemblyai_client.py`

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code`
- **Result**: No test files for `assemblyai_client` currently exist. The file `tests/test_assemblyai_client.py` needs to be created.
- **Framework**: The project is configured to use `pytest`. The `dependencies.md` file also lists `respx` and `pytest-asyncio`, which are the correct tools for mocking async HTTP requests in tests.

---

## 2. External Best Practices (github-mcp)

- **Tool**: `search_code` (github-mcp)
- **Query**: `search_code(query="pytest assemblyai mock language:python")`
- **Result**: The search results, including the official `assemblyai-python-sdk` repository, show a consistent pattern for testing:
    1.  Use a mocking library (`pytest-mock`, `respx`) to intercept outgoing HTTP requests to the AssemblyAI API endpoint (`https://api.assemblyai.com/v2/...`).
    2.  Provide a fake JSON response that mimics the data returned by a real API call (e.g., a transcript object with an "id" and "status").
    3.  Call the client's method (e.g., `transcriber.transcribe()`).
    4.  Assert that the client correctly processes the mock JSON and returns the expected object.
- **Conclusion**: This approach avoids making real network calls, which makes the tests fast, reliable, and independent of network or API key issues.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes` (mcp-memory)
- **Query**: `search_nodes({ query: "pytest mock async http client" })`
- **Result**: The knowledge base confirms that `respx` is the preferred tool for mocking HTTP requests when using an async HTTP client like `httpx` (which AssemblyAI's SDK uses). The pattern involves defining a mock route and asserting that it was called.

---

## 4. Suggested Implementation Plan

The goal is to write a unit test that verifies the `assemblyai_client` can submit a transcription job, without actually hitting the live API.

**Step 1: Add Test Dependencies**
- Add `respx` and `pytest-asyncio` to the development dependencies.
  ```bash
  uv add "respx" "pytest-asyncio" --dev
  ```

**Step 2: Create the Test File**
- Create a new file at `tests/test_assemblyai_client.py`.

**Step 3: Write the Pytest Test Case**
- Add the following content. This test uses `respx` to mock the AssemblyAI API endpoint and ensures the client processes the mock response correctly.

  ```python
  import pytest
  import respx
  import assemblyai as aai
  from httpx import Response

  # This is the client code we are testing
  from src.api_clients.assemblyai_client import get_transcriber

  # The base URL for the AssemblyAI API
  ASSEMBLYAI_URL = "https://api.assemblyai.com/v2"

  @pytest.mark.asyncio
  @respx.mock
  async def test_submit_transcription_job():
      """
      Tests that the AssemblyAI client can submit a transcription job
      by mocking the HTTP API call.
      """
      # 1. Define the mock API route and response
      mock_audio_url = "https://example.com/audio.wav"
      mock_transcript_id = "12345"
      mock_response = {
          "id": mock_transcript_id,
          "status": "queued",
          "audio_url": mock_audio_url,
      }
      transcript_route = respx.post(f"{ASSEMBLYAI_URL}/transcript").mock(
          return_value=Response(200, json=mock_response)
      )

      # 2. Configure the client (ensure API key is set for the test)
      # In a real test suite, this would be handled by a fixture.
      aai.api_key = "test_api_key"

      # 3. Call the function that uses the client
      transcriber = get_transcriber()
      transcript = transcriber.transcribe(mock_audio_url)

      # 4. Assertions
      assert transcript_route.called, "The mock API endpoint was not called."
      assert transcript.id == mock_transcript_id
      assert transcript.status == aai.TranscriptStatus.queued

  ```

**Step 4: Run the Test**
- Execute the test using `uv run`.
  ```bash
  uv run pytest tests/test_assemblyai_client.py
  ```
- **Success Criteria**: The test passes.
- **Failure Criteria**: The test fails, indicating a problem with how the client is making the request or processing the response.

---

## 5. Dependencies

- **Task 1.16: Create Assembly.ai Client**: The client code in `src/api_clients/assemblyai_client.py` must exist.
- **Packages**: `pytest`, `pytest-asyncio`, and `respx` must be installed as dev dependencies.

---

## 6. Notes and Warnings

- **Mocking is Key**: This test **must** use a mocking library. Do not write tests that make real calls to the AssemblyAI API, as this would be slow, costly, and require a valid API key to run the test suite.
- **Async Testing**: Because the underlying HTTP library (`httpx`) is async, the test function must be marked with `@pytest.mark.asyncio`.
- **`respx` Setup**: `respx` works by patching the HTTP libraries. It's a powerful tool for testing API clients. The test defines a route that matches the expected API call and provides a JSON response to simulate a successful API request.