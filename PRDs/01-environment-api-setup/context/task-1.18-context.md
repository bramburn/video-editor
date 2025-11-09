# Context for Task 1.18: Create Webhook Endpoint

- **Task ID**: 1.18
- **Status**: ☐ To Do
- **Description**: Implement FastAPI endpoint for Assembly.ai webhook callbacks.
- **Files to Modify**: `src/webhooks/assemblyai_webhook.py`, `src/main.py` (creation)

---

## 1. Current Code Analysis (ast-grep-mcp)

- **Tool**: `find_code`
- **Result**: No files related to FastAPI or webhooks exist yet. The `src/webhooks/` directory was created in Task 1.14.
- **Conclusion**: This task requires creating a new file for the webhook router and likely a main application file to run the FastAPI server.

---

## 2. External Best Practices (github-mcp)

- **Tool**: `search_code`
- **Query**: `search_code(query="fastapi assemblyai webhook language:python")`
- **Result**: The search provided several key insights and best practices:
    1.  **Pydantic Models for Payloads**: Use Pydantic models to define the expected JSON body of the webhook. This gives automatic validation and type hints. The payload for a finished transcript typically includes `transcript_id` and `status`.
    2.  **APIRouter**: Use FastAPI's `APIRouter` to organize webhook-related endpoints in their own module, which can then be included in the main application.
    3.  **Status Handling**: The endpoint logic should check the `status` field of the payload to differentiate between `completed` transcripts and `error` states.
    4.  **Background Tasks**: For any long-running processing that happens after a webhook is received (e.g., saving the transcript to a database), it's best to use FastAPI's `BackgroundTasks` to immediately return a `200 OK` response to the webhook provider.
- **Conclusion**: A modular approach using `APIRouter` and Pydantic models is the standard and most robust way to implement this.

---

## 3. Internal Knowledge Base (mcp-memory)

- **Tool**: `search_nodes`
- **Query**: `search_nodes({ query: "fastapi webhook implementation" })`
- **Result**: The knowledge base confirms that creating a separate router for webhooks is a best practice. It also emphasizes the importance of using Pydantic models for data validation and security, preventing malformed data from being processed by the application.

---

## 4. Suggested Implementation Plan

The goal is to create a webhook endpoint using FastAPI that can receive and process transcription status updates from AssemblyAI.

**Step 1: Add FastAPI Dependencies**
- Add `fastapi` and the ASGI server `uvicorn` to the project dependencies.
  ```bash
  uv add fastapi "uvicorn[standard]"
  ```

**Step 2: Define Webhook Payload Models**
- Create the file `src/webhooks/assemblyai_webhook.py`.
- Inside this file, define Pydantic models for the incoming data.

  ```python
  # src/webhooks/assemblyai_webhook.py
  from pydantic import BaseModel, Field
  from typing import Literal

  class AssemblyAIWebhookPayload(BaseModel):
      """Represents the payload sent by AssemblyAI webhooks."""
      transcript_id: str
      status: Literal["completed", "error"]
      error: str | None = None # Will be present if status is 'error'
  ```

**Step 3: Create the FastAPI Router and Endpoint**
- In the same file, create the router and the `POST` endpoint.

  ```python
  # src/webhooks/assemblyai_webhook.py (continued)
  from fastapi import APIRouter, Response, status

  router = APIRouter()

  @router.post("/webhooks/assemblyai", status_code=status.HTTP_200_OK)
  async def handle_assemblyai_webhook(payload: AssemblyAIWebhookPayload):
      """Handles incoming webhooks from AssemblyAI."""
      print(f"Received webhook for transcript ID: {payload.transcript_id}")
      if payload.status == "completed":
          print("Status: Completed. Ready to fetch transcript.")
          # TODO: Add background task to fetch and process the full transcript
      elif payload.status == "error":
          print(f"Status: Error. Reason: {payload.error}")
          # TODO: Add logic to handle the failed transcription
      
      # Return a 200 OK response immediately to acknowledge receipt
      return {"message": "Webhook received"}
  ```

**Step 4: Create and Configure the Main FastAPI App**
- A main application file is needed to run the server and include the webhook router.
- Create a new file: `src/main.py`.

  ```python
  # src/main.py
  from fastapi import FastAPI
  from src.webhooks import assemblyai_webhook

  app = FastAPI(title="AI Video Editor API")

  # Include the webhook router
  app.include_router(assemblyai_webhook.router)

  @app.get("/")
  def read_root():
      return {"message": "API is running."}
  ```

**Step 5: Run the Development Server**
- Use `uvicorn` to run the app.
  ```bash
  uv run uvicorn src.main:app --reload
  ```
- The server will be running, and the endpoint will be available at `http://127.0.0.1:8000/webhooks/assemblyai`.

---

## 5. Dependencies

- **Task 1.14**: The `src/webhooks/` directory structure must exist.
- **Packages**: `fastapi`, `uvicorn`, and `pydantic` (installed with fastapi).

---

## 6. Notes and Warnings

- **Security**: Real-world webhook endpoints should be secured, often using a secret key shared between the provider and the receiver to validate the request. This implementation does not include that for simplicity but it's a critical next step for a production environment.
- **Testing**: Testing this endpoint will require a tool like `httpx.AsyncClient` to make a `POST` request to the endpoint in a test environment.
- **`--reload`**: The `--reload` flag in the `uvicorn` command is for development only. It automatically restarts the server when code changes are detected. Do not use it in production.