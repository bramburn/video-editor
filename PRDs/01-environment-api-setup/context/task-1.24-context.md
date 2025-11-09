# Context for Task 1.24: Test Pexels Connection

- **Task ID**: 1.24
- **Status**: ☐ To Do
- **Description**: Verify the client can connect and make a basic API call.
- **Files to Modify**: `tests/test_pexels_client.py`

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code`
- **Result**: No test files for `pexels_client` currently exist. The file `tests/test_pexels_client.py` needs to be created.
- **Framework**: The project uses `pytest` and has `respx` available, which is suitable for mocking the HTTP requests made by the `pexels-API` library.

---

## 2. External Best Practices (github-mcp)

- **Tool**: `search_code`
- **Query**: `search_code(query="pytest pexels mock language:python")`
- **Result**: The research shows a clear pattern for testing clients that use the `pexels-api` package:
    1.  Use a mock router like `respx` to intercept the `GET` request to `https://api.pexels.com/v1/search`.
    2.  Provide a mock JSON response that mimics the data structure of a Pexels search result, including a `photos` or `videos` list.
    3.  Call the client's `search()` method.
    4.  Assert that the mock endpoint was called and that the response object contains the expected data.
- **Conclusion**: Mocking the HTTP request is the standard and correct way to unit test the client.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes`
- **Query**: `search_nodes({ query: "pytest mock http get" })`
- **Result**: The knowledge base confirms that `respx` is the standard tool for mocking `GET` requests in `pytest`. The pattern involves defining a route with `respx.get(...)` and providing a mock `Response`.

---

## 4. Suggested Implementation Plan

The goal is to write a unit test that verifies the `PexelsClient` can make a search request and correctly parse the response, without hitting the live API.

**Step 1: Create the Test File**
- Create a new file at `tests/test_pexels_client.py`.

**Step 2: Write the Pytest Test Case**
- Add the following content. This test uses `respx` to simulate the Pexels API.

  ```python
  import pytest
  import respx
  from httpx import Response

  # Import the client we want to test
  from src.api_clients.pexels_client import PexelsClient
  from src.config import settings

  # The base URL for the Pexels API
  PEXELS_URL = "https://api.pexels.com/v1"

  @respx.mock
  def test_pexels_search():
      """
      Tests that the Pexels client can make a search request
      and correctly parse the mocked response.
      """
      # 1. Define the mock API route and response
      mock_response = {
          "page": 1,
          "per_page": 1,
          "photos": [
              {
                  "id": 2882552,
                  "photographer": "eberhard grossgasteiger",
                  "src": {
                      "original": "https://images.pexels.com/photos/2882552/pexels-photo-2882552.jpeg",
                  },
              }
          ],
          "total_results": 1,
          "next_page": "https://api.pexels.com/v1/search/?page=2&query=Nature&per_page=1"
      }
      search_route = respx.get(f"{PEXELS_URL}/search").mock(
          return_value=Response(200, json=mock_response)
      )

      # 2. Configure the client with a dummy key for the test
      settings.PEXELS_API_KEY = "test_api_key"
      client = PexelsClient.get_client()

      # 3. Call the function that uses the client
      client.search(query="Nature", page=1, results_per_page=1)
      
      # 4. Get the Photo object from the response
      photo = client.get_entries()[0]

      # 5. Assertions
      assert search_route.called, "The mock API endpoint was not called."
      assert client.total_results == 1
      assert photo.id == 2882552
      assert photo.photographer == "eberhard grossgasteiger"

  ```

**Step 3: Run the Test**
- Execute the test using `uv run`.
  ```bash
  uv run pytest tests/test_pexels_client.py
  ```
- **Success Criteria**: The test passes.
- **Failure Criteria**: The test fails, indicating an issue with the client's request formation or response parsing.

---

## 5. Dependencies

- **Task 1.23: Create Pexels Client**: The client code in `src/api_clients/pexels_client.py` must exist.
- **Packages**: `pytest` and `respx` must be installed as dev dependencies.

---

## 6. Notes and Warnings

- **API Key**: The test works by setting a dummy API key on the settings object. This is sufficient because `respx` intercepts the network call before it reaches the real Pexels API, so the key is never actually validated.
- **Mock Response**: The `mock_response` JSON must accurately reflect the structure of a real Pexels API search result for the `pexels-api` library to parse it correctly.
- **Stateful Client**: The `pexels-api` library appears to be stateful (it stores the last response). The test accounts for this by calling `search()` and then `get_entries()` to retrieve the results.