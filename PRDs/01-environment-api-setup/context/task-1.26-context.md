# Context for Task 1.26: Create Unsplash Client

- **Task ID**: 1.26
- **Status**: ☐ To Do
- **Description**: Implement an Unsplash client with API key configuration.
- **Files to Modify**: `src/api_clients/unsplash_client.py`

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code`
- **Result**: No files in the project currently import or use the `unsplash` package.
- **Conclusion**: This will be the first module to interface with the Unsplash API. The target directory `src/api_clients/` exists, and a new file `unsplash_client.py` will be created inside it.

---

## 2. External Best Practices (github-mcp)

- **Tool**: `search_code`
- **Query**: `search_code(query="import unsplash language:python")`
- **Result**: The research, particularly referencing the `yakupadakli/python-unsplash` library, shows a clear pattern:
    1.  Import the `Api` and `Auth` classes from the `unsplash` module.
    2.  Create an `Auth` object using an `access_key`. A `client_secret` and `redirect_uri` are also parameters, but for simple client-side access, only the access key is typically required.
    3.  Instantiate the `Api` class with the created `auth` object.
- **Example Snippet**:
  ```python
  from unsplash.api import Api
  from unsplash.auth import Auth

  # These would be loaded from a secure source
  UNSPLASH_ACCESS_KEY = "..."
  UNSPLASH_SECRET_KEY = "..."
  REDIRECT_URI = "..."
  
  auth = Auth(UNSPLASH_ACCESS_KEY, UNSPLASH_SECRET_KEY, REDIRECT_URI)
  api = Api(auth)
  ```
- **Conclusion**: The implementation should create a configured `Api` instance by first setting up an `Auth` object with the access key from the application settings.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes`
- **Query**: `search_nodes({ query: "python api client initialization" })`
- **Result**: The knowledge base recommends encapsulating client initialization in a dedicated module. This module should read credentials from a central configuration object and export a ready-to-use client instance, promoting a clean architecture.

---

## 4. Suggested Implementation Plan

The goal is to create a client module that provides a pre-configured, ready-to-use instance of the Unsplash API client.

**Step 1: Create the Client File**
- Create a new file at `src/api_clients/unsplash_client.py`.

**Step 2: Implement the Unsplash Client**
- Add the following content. This code creates a class that holds the client and instantiates it using the access key from the project's central settings object.

  ```python
  # src/api_clients/unsplash_client.py
  from unsplash.api import Api
  from unsplash.auth import Auth
  from src.config.settings import settings # Assuming settings object from Task 1.34

  class UnsplashClient:
      """
      A wrapper for the Unsplash API client.
      
      Ensures the client is initialized once with the access key from settings.
      """
      _api: Api | None = None

      @classmethod
      def get_client(cls) -> Api:
          """
          Returns a shared instance of the Unsplash API client.
          """
          if cls._api is None:
              if not settings.UNSPLASH_ACCESS_KEY:
                  raise ValueError("UNSPLASH_ACCESS_KEY is not set in the environment.")
              
              # The unsplash-python library requires an Auth object.
              # For simple public access, only the access_key is needed.
              # The other parameters can be empty strings or None.
              auth = Auth(
                  access_key=settings.UNSPLASH_ACCESS_KEY,
                  client_secret="",
                  redirect_uri="",
              )
              cls._api = Api(auth)
          return cls._api

  # To use the client elsewhere:
  # from src.api_clients.unsplash_client import UnsplashClient
  # unsplash_api = UnsplashClient.get_client()
  # unsplash_api.photo.search(...)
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
      # ... other keys
      PEXELS_API_KEY: str | None = os.getenv("PEXELS_API_KEY")
      UNSPLASH_ACCESS_KEY: str | None = os.getenv("UNSPLASH_ACCESS_KEY")

  settings = Settings()
  ```
- This also requires creating a `.env` file (Task 1.32) with `UNSPLASH_ACCESS_KEY=...`.

---

## 5. Dependencies

- **Task 1.14: Create Project Structure**: The `src/api_clients/` and `src/config/` directories must exist.
- **Task 1.25: Add Unsplash API SDK**: The `unsplash-python` package must be installed.
- **Future Tasks**: This implementation depends on future tasks for settings management (`1.32`, `1.33`, `1.34`) to be fully functional.

---

## 6. Notes and Warnings

- **API Key Security**: The Unsplash Access Key must be loaded from the environment. The `.env` file containing the key must be added to `.gitignore` and never committed to version control.
- **Authentication Flow**: The `unsplash-python` library is designed around the full OAuth2 flow, but for simple server-to-server API calls, providing only the `access_key` to the `Auth` object is sufficient.
- **Singleton Pattern**: The `get_client` class method provides a simple singleton pattern, ensuring that the application uses a single, shared instance of the Unsplash client.