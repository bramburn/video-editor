# Context for Task 1.27: Test Unsplash Connection

- **Task ID**: 1.27
- **Status**: ☐ To Do
- **Description**: Verify the client can connect and make a basic API call.
- **Files to Modify**: `tests/test_unsplash_client.py`

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code`
- **Result**: No test files for `unsplash_client` currently exist. The file `tests/test_unsplash_client.py` needs to be created.
- **Framework**: The project is configured with `pytest` and has `respx` available as a dev dependency, which is the correct tool for mocking the HTTP requests made by the `unsplash-python` SDK.

---

## 2. External Best Practices (github-mcp)

- **Tool**: `search_code`
- **Query**: `search_code(query="pytest unsplash mock language:python")`
- **Result**: The research shows a clear pattern for testing clients that use the `unsplash-python` package:
    1.  Use a mock router like `respx` to intercept the `GET` request to `https://api.unsplash.com/search/photos`.
    2.  Provide a mock JSON response that mimics the data structure of an Unsplash search result, including a `results` list of photo objects.
    3.  Call the client's method (e.g., `api.photo.search(...)`).
    4.  Assert that the mock endpoint was called and that the returned list of photo objects matches the data from the mock JSON.
- **Conclusion**: Mocking the HTTP request is the standard and correct way to unit test the client, avoiding reliance on network or real API keys.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes`
- **Query**: `search_nodes({ query: "pytest mock http get" })`
- **Result**: The knowledge base confirms that `respx` is the standard tool for mocking `GET` requests in `pytest`. The pattern involves defining a route with `respx.get(...)` and providing a mock `Response` with the expected JSON payload.

---

## 4. Suggested Implementation Plan

The goal is to write a unit test that verifies the `UnsplashClient` can make a search request and correctly parse the response, without hitting the live API.

**Step 1: Create the Test File**
- Create a new file at `tests/test_unsplash_client.py`.

**Step 2: Write the Pytest Test Case**
- Add the following content. This test uses `respx` to simulate the Unsplash API.

  ```python
  import pytest
  import respx
  from httpx import Response

  # Import the client we want to test
  from src.api_clients.unsplash_client import UnsplashClient
  from src.config import settings

  # The base URL for the Unsplash API
  UNSPLASH_URL = "https://api.unsplash.com"

  @respx.mock
  def test_unsplash_search():
      """
      Tests that the Unsplash client can make a search request
      and correctly parse the mocked response.
      """
      # 1. Define the mock API route and response
      mock_response = {
          "total": 1,
          "total_pages": 1,
          "results": [
              {
                  "id": "12345",
                  "description": "A test image",
                  "urls": {
                      "raw": "https://images.unsplash.com/photo-12345",
                      "full": "https://images.unsplash.com/photo-12345?q=80&fm=jpg",
                      "regular": "https://images.unsplash.com/photo-12345?q=80&fm=jpg&w=1080",
                      "small": "https://images.unsplash.com/photo-12345?q=80&fm=jpg&w=400",
                      "thumb": "https://images.unsplash.com/photo-12345?q=80&fm=jpg&w=200",
                  }
              }
          ]
      }
      search_route = respx.get(f"{UNSPLASH_URL}/search/photos").mock(
          return_value=Response(200, json=mock_response)
      )

      # 2. Configure the client with a dummy key for the test
      settings.UNSPLASH_ACCESS_KEY = "test_access_key"
      client = UnsplashClient.get_client()

      # 3. Call the function that uses the client
      results = client.photo.search(query="test")

      # 4. Assertions
      assert search_route.called, "The mock API endpoint was not called."
      assert len(results) == 1
      assert results[0].id == "12345"
      assert results[0].description == "A test image"

  ```

**Step 3: Run the Test**
- Execute the test using `uv run`.
  ```bash
  uv run pytest tests/test_unsplash_client.py
  ```
- **Success Criteria**: The test passes.
- **Failure Criteria**: The test fails, indicating an issue with the client's request formation or response parsing.

---

## 5. Dependencies

- **Task 1.26: Create Unsplash Client**: The client code in `src/api_clients/unsplash_client.py` must exist.
- **Packages**: `pytest` and `respx` must be installed as dev dependencies.

---

## 6. Notes and Warnings

- **API Key**: The test explicitly sets a dummy access key on the settings object. This is necessary because the client's `get_client` method checks for the key's presence before creating the `Auth` object.
- **Mock Response Structure**: The `mock_response` JSON must accurately reflect the structure of a real Unsplash API search result for the `unsplash-python` library to parse it correctly into `Photo` objects.
- **Client Method**: The test calls `client.photo.search()`, which is the method provided by the `unsplash-python` library for searching photos.