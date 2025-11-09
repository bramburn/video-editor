# Context for Task 1.20: Create OpenAI Client

- **Task ID**: 1.20
- **Status**: ☐ To Do
- **Description**: Implement OpenAI client with API key configuration.
- **Files to Modify**: `src/api_clients/openai_client.py`

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code`
- **Result**: No files in the project currently import or use the `openai` package.
- **Conclusion**: This will be the first module to implement an interface with the OpenAI API. The target directory `src/api_clients/` exists, and a new file `openai_client.py` will be created inside it.

---

## 2. External Best Practices (github-mcp)

- **Tool**: `search_code`
- **Query**: `search_code(query="openai.OpenAI language:python")`
- **Result**: Research on modern (v1.x) usage of the OpenAI SDK shows a clear and consistent best practice:
    1.  Instantiate a client object: `client = openai.OpenAI(api_key=...)`. The older, global `openai.api_key = ...` is deprecated.
    2.  The `api_key` is almost universally loaded from environment variables or a secrets management system, not hardcoded.
    3.  For applications, it's common to create a single, reusable client instance that is shared across the application to reuse the underlying HTTP connection pool.
- **Conclusion**: The implementation should create a dedicated, configured client instance that can be imported and used by other services.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes`
- **Query**: `search_nodes({ query: "python api client initialization" })`
- **Result**: The knowledge base recommends encapsulating client initialization within a dedicated module. This module should read credentials from a central configuration object and export a ready-to-use client instance. This promotes separation of concerns and simplifies usage elsewhere in the application.

---

## 4. Suggested Implementation Plan

The goal is to create a client module that provides a pre-configured, ready-to-use instance of the OpenAI client.

**Step 1: Create the Client File**
- Create a new file at `src/api_clients/openai_client.py`.

**Step 2: Implement the OpenAI Client**
- Add the following content to the new file. This code creates a class that holds the client and instantiates it using the API key from the project's central settings object.

  ```python
  # src/api_clients/openai_client.py
  from openai import OpenAI
  from src.config.settings import settings # Assuming settings object from Task 1.34

  class OpenAIClient:
      """
      A wrapper for the OpenAI API client.
      
      This class ensures that the client is initialized only once with the
      API key from the application's settings.
      """
      _client: OpenAI | None = None

      @classmethod
      def get_client(cls) -> OpenAI:
          """
          Returns a shared instance of the OpenAI client.
          Initializes the client if it hasn't been already.
          """
          if cls._client is None:
              if not settings.OPENAI_API_KEY:
                  raise ValueError("OPENAI_API_KEY is not set in the environment.")
              
              cls._client = OpenAI(api_key=settings.OPENAI_API_KEY)
          return cls._client

  # You can get a client instance by calling:
  # from src.api_clients.openai_client import OpenAIClient
  # client = OpenAIClient.get_client()
  ```

**Step 3: Create Placeholder for Settings (if not already present)**
- This client depends on the settings management system (Task 1.34). If not already created in a previous step, a placeholder `src/config/settings.py` is needed for early testing.
- **File**: `src/config/settings.py`
- **Content**:
  ```python
  import os
  from dotenv import load_dotenv

  load_dotenv() # Loads .env file

  class Settings:
      ASSEMBLYAI_API_KEY: str | None = os.getenv("ASSEMBLYAI_API_KEY")
      OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")

  settings = Settings()
  ```
- This also requires creating a `.env` file (Task 1.32) with `OPENAI_API_KEY=...`.

---

## 5. Dependencies

- **Task 1.14: Create Project Structure**: The `src/api_clients/` and `src/config/` directories must exist.
- **Task 1.19: Add OpenAI SDK**: The `openai` package must be installed.
- **Future Tasks**: This implementation depends on future tasks for settings management (`1.32`, `1.33`, `1.34`) to be fully functional.

---

## 6. Notes and Warnings

- **API Key Security**: The API key must be loaded from the environment. The `.env` file containing the key must be added to `.gitignore` and never committed to version control.
- **Client Instantiation**: The provided pattern uses a class method to ensure a singleton-like behavior for the client instance. This is efficient as it reuses the same object and its underlying network connections throughout the application's lifecycle.
- **Async vs. Sync**: The `openai` v1.x SDK provides both a synchronous (`OpenAI`) and an asynchronous (`AsyncOpenAI`) client. The current implementation uses the synchronous client. If async operations are needed later, an `AsyncOpenAIClient` could be created following the same pattern.