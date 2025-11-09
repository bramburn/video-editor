# Context for Task 1.16: Create Assembly.ai Client

- **Task ID**: 1.16
- **Status**: ☐ To Do
- **Description**: Implement Assembly.ai client with API key configuration.
- **Files to Modify**: `src/api_clients/assemblyai_client.py`

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code` (ast-grep-mcp)
- **Query**: `find_code(pattern="import assemblyai", project_folder="C:\dev\video-editor\")`
- **Result**: No matches found.
- **Conclusion**: This will be the first file in the project to use the `assemblyai` SDK. The target directory `src/api_clients/` was created in Task 1.14, but the file `assemblyai_client.py` needs to be created.

---

## 2. External Best Practices (github-mcp)

- **Tool**: `search_code` (github-mcp)
- **Query**: `search_code(query="assemblyai.api_key language:python")`
- **Result**: The search across public GitHub repositories shows a dominant pattern for configuring the SDK:
    1.  Import the `os` and `assemblyai` libraries.
    2.  Retrieve the API key from an environment variable using `os.getenv("ASSEMBLYAI_API_KEY")`.
    3.  Assign the key to the global `assemblyai.api_key` configuration variable.
- **Example Snippet from Research**:
  ```python
  # From https://github.com/mirko1075/process-audio-api/
  import assemblyai
  from flask import current_app

  assemblyai.api_key = current_app.config["ASSEMBLYAI_API_KEY"]
  ```
- **Conclusion**: The best practice is to configure the client globally using an API key loaded from a secure configuration source (environment variables), not hardcoded in the source.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes` (mcp-memory)
- **Query**: `search_nodes({ query: "python api client initialization" })`
- **Result**: The knowledge base confirms that a standard pattern for API clients is to have a dedicated module that configures and exports the client instance. This client should be configured once at application startup, reading its credentials from a central settings/config management system. This avoids re-reading environment variables on every call.

---

## 4. Suggested Implementation Plan

The goal is to create a client module that initializes the AssemblyAI SDK using an API key from the environment. This implementation will anticipate a settings management system (from Task 1.34).

**Step 1: Create the Client File**
- Create a new file at `src/api_clients/assemblyai_client.py`.

**Step 2: Implement the Client Configuration**
- Add the following content to the new file. This code imports the SDK, imports a (yet-to-be-created) settings object, and configures the SDK.

  ```python
  import assemblyai
  from src.config.settings import settings  # Assuming settings object from Task 1.34

  # Configure the AssemblyAI SDK with the API key from our settings management.
  # This is done once when the module is first imported.
  if settings.ASSEMBLYAI_API_KEY:
      assemblyai.api_key = settings.ASSEMBLYAI_API_KEY
  else:
      # This provides a clear error if the API key is missing,
      # preventing the application from running in an invalid state.
      raise ValueError("ASSEMBLYAI_API_KEY is not set in the environment.")

  # We can define client-specific functions here later.
  # For now, configuring the global client is sufficient.

  def get_transcriber():
      """Returns a pre-configured Transcriber object."""
      return assemblyai.Transcriber()

  # Example of how to create a client instance if needed, though the global
  # configuration is often sufficient for this SDK.
  # client = assemblyai.Client(settings.ASSEMBLYAI_API_KEY)

  ```

**Step 3: Create Placeholder for Settings**
- To make the above code runnable for early testing, create a temporary `src/config/settings.py` file (this will be properly implemented in Task 1.34).
- **File**: `src/config/settings.py`
- **Content**:
  ```python
  import os
  from dotenv import load_dotenv

  load_dotenv() # Loads .env file

  class Settings:
      ASSEMBLYAI_API_KEY: str | None = os.getenv("ASSEMBLYAI_API_KEY")

  settings = Settings()
  ```
- This requires adding `python-dotenv` (Task 1.33) and creating a `.env` file (Task 1.32) with `ASSEMBLYAI_API_KEY=...`.

---

## 5. Dependencies

- **Task 1.14: Create Project Structure**: The `src/api_clients/` and `src/config/` directories must exist.
- **Task 1.15: Add Assembly.ai SDK**: The `assemblyai` package must be installed.
- **Future Tasks**: This implementation depends on future tasks for settings management (`1.32`, `1.33`, `1.34`) to be fully functional.

---

## 6. Notes and Warnings

- **Global Configuration**: The `assemblyai` SDK encourages setting a global `api_key`. This is convenient but means the entire application will use a single key. This is acceptable for this project's scope.
- **API Key Security**: The implementation plan relies on loading the key from the environment. It is critical that the `.env` file containing the key is **never** committed to version control.
- **Early Testing**: To test this client before the full settings management is in place, the developer will need to manually create the `.env` and `src/config/settings.py` files as described in the implementation plan.