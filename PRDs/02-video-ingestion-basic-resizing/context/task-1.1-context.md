# Context for Task 1.1: Create Upload API Endpoint

- **Status**: To Do
- **Source PRD**: PRDs/02-video-ingestion-basic-resizing/
- **Target Files**:
    - `src/api/v1/endpoints/upload.py`
    - `src/models/upload.py`
    - `src/core/config.py`
    - `src/api/deps.py`
- **Generated**: 2025-11-08
- **Last Updated**: 2025-11-08

---

## 1. Current Code Analysis (Internal)

*Findings from codebase exploration and FastAPI best practices research.*

### Existing Codebase Structure
Based on the project structure from `.claude/project-context.md`, this is a Python-based video processing platform using FastAPI.

**Current Architecture Pattern**: API-first design with Clean Architecture principles
**Existing Dependencies**: FastAPI, Python 3.8+, Async/await patterns
**File Organization**: Modular structure with separated endpoints, models, and core logic

### Related Internal Patterns
No existing codebase patterns found as this is early in the development phase (Sprint 2). The project follows established FastAPI conventions.

**Pattern Analysis**:
- Standard FastAPI project structure expected
- Pydantic models for request/response validation
- Async endpoint implementations
- Separation of concerns (endpoints, business logic, data models)

---

## 2. External Best Practices (GitHub/Web Research)

### FastAPI Upload Best Practices

**Source**: FastAPI Official Documentation (https://fastapi.tiangolo.com/tutorial/request-files/)
**Authority**: Official FastAPI Documentation
**Last Updated**: 2024

```python
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

class UploadResponse(BaseModel):
    upload_id: str
    filename: str
    status: str
    message: str

@app.post("/api/v1/video/upload", response_model=UploadResponse)
async def upload_video(file: UploadFile = File(...)):
    # Validate file size and type
    if file.size > 2 * 1024 * 1024 * 1024:  # 2GB limit
        raise HTTPException(status_code=413, detail="File too large")

    # Generate upload ID
    upload_id = str(uuid.uuid4())

    # Return initial response
    return UploadResponse(
        upload_id=upload_id,
        filename=file.filename,
        status="uploading",
        message="Upload started successfully"
    )
```

**Key Takeaways**:
- Use `UploadFile` instead of `bytes` for large files to prevent memory issues
- `UploadFile` uses spooled storage (memory up to limit, then disk)
- Always validate file size and type before processing
- Return upload ID for async tracking
- Use proper HTTP status codes (413 for file too large)

### Production File Upload Patterns

**Source**: "Multi-Part File Uploads and Validation in FastAPI for Large Datasets" (Medium, 2025)
**Stars**: High relevance for production use cases

```python
import aiofiles
from pathlib import Path
from fastapi import UploadFile, HTTPException
import hashlib

class VideoValidator:
    ALLOWED_MIME_TYPES = ['video/mp4', 'video/quicktime', 'video/x-msvideo']
    ALLOWED_EXTENSIONS = ['.mp4', '.mov', '.avi']
    MAX_FILE_SIZE = 2 * 1024 * 1024 * 1024  # 2GB

    @staticmethod
    async def validate_file(file: UploadFile) -> bool:
        # Check file size
        if file.size and file.size > VideoValidator.MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="File size exceeds 2GB limit")

        # Check MIME type
        if file.content_type not in VideoValidator.ALLOWED_MIME_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file.content_type} not allowed"
            )

        # Check file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in VideoValidator.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File extension {file_ext} not allowed"
            )

        return True

# Usage in endpoint
@app.post("/api/v1/video/upload")
async def upload_video(file: UploadFile = File(...)):
    await VideoValidator.validate_file(file)

    # Generate unique upload path
    upload_id = str(uuid.uuid4())
    upload_path = Path(f"uploads/{upload_id[:2]}/{upload_id}")
    upload_path.mkdir(parents=True, exist_ok=True)

    # Save file with streaming to handle large files
    file_path = upload_path / file.filename
    async with aiofiles.open(file_path, 'wb') as f:
        while chunk := await file.read(1024 * 1024):  # 1MB chunks
            await f.write(chunk)

    return {"upload_id": upload_id, "status": "uploaded"}
```

**Key Takeaways**:
- Implement comprehensive validation (size, MIME type, extension)
- Use streaming upload with chunks to handle large files
- Create organized directory structure for uploads
- Use async file operations with aiofiles
- Generate hierarchical upload paths for scalability

---

## 3. Internal Knowledge Base (Memory)

### Cached Knowledge
No existing cached knowledge found for FastAPI file uploads in this project.

### Related Memories
- Project uses API-first design pattern
- Clean Architecture principles required
- All endpoints need proper error handling
- Async/await patterns throughout the codebase

---

## 4. Suggested Implementation Plan

### Prerequisites

1. [ ] Verify FastAPI and required dependencies installed
2. [ ] Ensure python-multipart is installed (`pip install python-multipart`)
3. [ ] Create basic project structure if not exists
4. [ ] Set up upload directory with proper permissions

### Implementation Steps

1. [ ] **Add Required Dependencies**
   - Ensure `python-multipart` is in requirements.txt
   - Add `aiofiles` for async file operations
   - Add `python-magic` for enhanced file type detection

2. [ ] **Create Upload Models**
   - File: `backend/models/upload.py`
   - Create Pydantic models for request/response
   - Include upload validation logic

3. [ ] **Create Upload Endpoint**
   - File: `backend/api/v1/endpoints/upload.py`
   - Implement `POST /api/v1/video/upload`
   - Add comprehensive file validation
   - Implement streaming file upload

4. [ ] **Create File Validator Utility**
   - File: `backend/utils/file_validator.py`
   - Implement MIME type checking with magic bytes
   - Add file size validation
   - Include security scanning capabilities

5. [ ] **Add Error Handling**
   - Custom exception handlers for file upload errors
   - Proper HTTP status codes
   - Detailed error messages for client debugging

6. [ ] **Update API Documentation**
   - Add Swagger/OpenAPI documentation
   - Include file upload examples
   - Document error responses

### Validation Steps

1. [ ] Test with valid video files (MP4, MOV, AVI)
2. [ ] Test file size limits (2GB boundary)
3. [ ] Test invalid file types and MIME types
4. [ ] Test concurrent upload scenarios
5. [ ] Verify Swagger documentation is accurate

---

## 5. Dependencies

### Task Dependencies
- [ ] **Task 1.2**: File Validation (can be implemented in parallel)
- [ ] **Task 1.3**: Cloud Storage Integration (depends on upload endpoint)

### File Dependencies
- [ ] **Configuration** `backend/core/config.py`: Must be created first for upload paths and limits
- [ ] **Dependencies** `backend/api/deps.py`: May need authentication dependencies

### External Dependencies
- [ ] **Package** `python-multipart`: Required for form data handling
- [ ] **Package** `aiofiles`: For async file operations
- [ ] **Package** `python-magic`: For enhanced file type detection (optional but recommended)

---

## 6. Notes and Warnings

### Important Considerations
- File uploads are memory-intensive; use streaming approach for large files
- Always validate both MIME type and file extension (both can be spoofed)
- Consider virus scanning for security in production
- Implement rate limiting to prevent abuse
- Use proper directory structure to avoid filesystem limitations

### Potential Issues
- **Issue**: Large file uploads may timeout
  - **Mitigation**: Implement chunked uploads, increase timeout settings
- **Issue**: Disk space exhaustion
  - **Mitigation**: Monitor disk usage, implement cleanup policies
- **Issue**: Concurrent upload performance
  - **Mitigation**: Use async operations, consider upload queues

### Breaking Changes
- None expected as this is a new endpoint
- Ensure backward compatibility if updating existing upload systems

### Security Considerations
- Validate all file inputs (never trust client-side validation)
- Implement user authentication and authorization
- Consider file scanning for malicious content
- Use secure file storage with proper permissions
- Implement rate limiting per user/IP

---

**Context Generated By**: Manual research using web sources
**Research Sources**: FastAPI docs, Medium articles, production patterns
**Review Status**: Pending Review
**Reviewer**: Development Team