# Context for Task 1.21: Test OpenAI Connection

- **Task ID**: 1.21
- **Status**: ☐ To Do
- **Description**: Verify the client can connect and make a basic API call.
- **Files to Modify**: `tests/test_openai_client.py`

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code`
- **Result**: No test files for `openai_client` currently exist. The file `tests/test_openai_client.py` needs to be created.
- **Framework**: The project is configured with `pytest` and has `respx` available as a dev dependency, which is the ideal tool for mocking the HTTP requests made by the `openai` SDK.

---

## 2. External Best Practices (github-mcp)

- **Tool**: `search_code`
- **Query**: `search_code(query="pytest openai mock respx language:python")`
- **Result**: The search results, including the official `openai-python` repository's own tests, demonstrate a clear pattern for testing the client:
    1.  Use a mock router like `respx` to intercept the outgoing `POST` request to `https://api.openai.com/v1/chat/completions`.
    2.  Return a mock `httpx.Response` with a status code of `200` and a JSON body that mimics a real OpenAI API response.
    3.  Instantiate the client and call one of its methods (e.g., `chat.completions.create`).
    4.  Assert that the mock API endpoint was called and that the returned object from the client matches the data from the mock JSON response.
- **Conclusion**: This confirms that unit tests should not make live network calls. Mocking the API at the HTTP layer is the correct and standard approach.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes`
- **Query**: `search_nodes({ query: "pytest mock openai" })`
- **Result**: The knowledge base confirms that `respx` is the appropriate tool for mocking the `openai` library because the v1.x SDK is built on `httpx`. The test should define a mock route for the specific API endpoint being called (e.g., chat completions) and validate the client's behavior against a known, fake response.

---

## 4. Suggested Implementation Plan

The goal is to write a unit test that verifies the `OpenAIClient` can be instantiated and can successfully process a mocked API response.

**Step 1: Create the Test File**
- Create a new file at `tests/test_openai_client.py`.

**Step 2: Write the Pytest Test Case**
- Add the following content. This test uses `respx` to simulate the OpenAI API, ensuring our client works as expected without making a real API call.

  ```python
  import pytest
  import respx
  from httpx import Response

  # Import the client we want to test
  from src.api_clients.openai_client import OpenAIClient
  from src.config import settings

  # The base URL for the OpenAI API
  OPENAI_URL = "https://api.openai.com/v1"

  @respx.mock
  def test_openai_chat_completion():
      """
      Tests that the OpenAI client can make a chat completion request
      and correctly parse the mocked response.
      """
      # 1. Define the mock API route and response
      mock_response = {
          "id": "chatcmpl-123",
          "object": "chat.completion",
          "created": 1677652288,
          "model": "gpt-3.5-turbo-0125",
          "choices": [
              {
                  "index": 0,
                  "message": {
                      "role": "assistant",
                      "content": "Hello, world!",
                  },
                  "finish_reason": "stop",
              }
          ],
          "usage": {"prompt_tokens": 9, "completion_tokens": 12, "total_tokens": 21},
      }
      chat_route = respx.post(f"{OPENAI_URL}/chat/completions").mock(
          return_value=Response(200, json=mock_response)
      )

      # 2. Configure the client with a dummy key for the test
      settings.OPENAI_API_KEY = "test_api_key"
      client = OpenAIClient.get_client()

      # 3. Call the function that uses the client
      response = client.chat.completions.create(
          model="gpt-3.5-turbo",
          messages=[{"role": "user", "content": "Say 'Hello, world!'"}]
      )

      # 4. Assertions
      assert chat_route.called, "The mock API endpoint was not called."
      assert response.choices[0].message.content == "Hello, world!"
      assert response.model == "gpt-3.5-turbo-0125"

  ```

**Step 3: Run the Test**
- Execute the test using `uv run`.
  ```bash
  uv run pytest tests/test_openai_client.py
  ```
- **Success Criteria**: The test passes.
- **Failure Criteria**: The test fails, likely due to an issue with how the client is instantiated, how the request is made, or how the response is parsed.

---

## 5. Dependencies

- **Task 1.20: Create OpenAI Client**: The client code in `src/api_clients/openai_client.py` must exist.
- **Packages**: `pytest` and `respx` must be installed as dev dependencies.

---

## 6. Notes and Warnings

- **API Key**: The test explicitly sets a dummy API key on the settings object. This is important because the client will raise an error if the key is missing, even if the API call is mocked.
- **Mock Response Structure**: The structure of the `mock_response` JSON is critical. It must match the real OpenAI API response for a chat completion for the `openai` library to parse it correctly into a `ChatCompletion` object.
- **Async Client**: If you were testing an `AsyncOpenAI` client, the test function would need to be marked with `@pytest.mark.asyncio` and the client calls would need to be awaited.