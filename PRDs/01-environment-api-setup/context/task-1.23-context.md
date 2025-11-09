# Context for Task 1.23: Create Pexels Client

- **Task ID**: 1.23
- **Status**: ☐ To Do
- **Description**: Implement a Pexels client with API key configuration.
- **Files to Modify**: `src/api_clients/pexels_client.py`

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code`
- **Result**: No files in the project currently import or use the `pexels_api` package.
- **Conclusion**: This will be the first module to interface with the Pexels API. The target directory `src/api_clients/` exists, and a new file `pexels_client.py` will be created inside it.

---

## 2. External Best Practices (github-mcp)

- **Tool**: `search_code`
- **Query**: `search_code(query="pexels_api.API language:python")`
- **Result**: The research shows a clear and simple pattern for using the `pexels-API` library:
    1.  Import the `API` class from the `pexels_api` module.
    2.  Instantiate the class with an API key: `api = API(PEXELS_API_KEY)`.
    3.  The API key should be loaded from a secure source like environment variables, not hardcoded.
- **Conclusion**: The implementation should follow this direct instantiation pattern, wrapped in a client module for consistency with other API clients in the project.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes`
- **Query**: `search_nodes({ query: "python api client initialization" })`
- **Result**: The knowledge base recommends encapsulating client initialization within a dedicated module that reads credentials from a central configuration object. This promotes a clean architecture and simplifies maintenance.

---

## 4. Suggested Implementation Plan

The goal is to create a client module that provides a pre-configured, ready-to-use instance of the Pexels API client.

**Step 1: Create the Client File**
- Create a new file at `src/api_clients/pexels_client.py`.

**Step 2: Implement the Pexels Client**
- Add the following content to the new file. This code creates a class that holds the client and instantiates it using the API key from the project's central settings object.

  ```python
  # src/api_clients/pexels_client.py
  from pexels_api import API
  from src.config.settings import settings # Assuming settings object from Task 1.34

  class PexelsClient:
      """
      A wrapper for the Pexels API client.
      
      Ensures the client is initialized once with the API key from settings.
      """
      _client: API | None = None

      @classmethod
      def get_client(cls) -> API:
          """
          Returns a shared instance of the Pexels API client.
          """
          if cls._client is None:
              if not settings.PEXELS_API_KEY:
                  raise ValueError("PEXELS_API_KEY is not set in the environment.")
              
              cls._client = API(settings.PEXELS_API_KEY)
          return cls._client

  # To use the client elsewhere:
  # from src.api_clients.pexels_client import PexelsClient
  # pexels_client = PexelsClient.get_client()
  # pexels_client.search(...)
  ```

**Step 3: Create Placeholder for Settings (if not already present)**
- This client depends on the settings management system (Task 1.34). A placeholder `src/config/settings.py` is needed for early testing.
- **File**: `src/config/settings.py`
- **Content**:
  ```python
  import os
  from dotenv import load_dotenv

  load_dotenv() # Loads .env file

  class Settings:
      ASSEMBLYAI_API_KEY: str | None = os.getenv("ASSEMBLYAI_API_KEY")
      OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
      PEXELS_API_KEY: str | None = os.getenv("PEXELS_API_KEY")

  settings = Settings()
  ```
- This also requires creating a `.env` file (Task 1.32) with `PEXELS_API_KEY=...`.

---

## 5. Dependencies

- **Task 1.14: Create Project Structure**: The `src/api_clients/` and `src/config/` directories must exist.
- **Task 1.22: Add Pexels API SDK**: The `pexels-api` package must be installed.
- **Future Tasks**: This implementation depends on future tasks for settings management (`1.32`, `1.33`, `1.34`) to be fully functional.

---

## 6. Notes and Warnings

- **API Key Security**: The Pexels API key must be loaded from the environment. The `.env` file containing the key must be added to `.gitignore` and never committed to version control.
- **Singleton Pattern**: The `get_client` class method provides a simple singleton pattern, ensuring that the application uses a single, shared instance of the Pexels client, which is efficient.
- **Error Handling**: The client will raise a `ValueError` on first use if the `PEXELS_API_KEY` is not configured, preventing the app from proceeding in an invalid state.