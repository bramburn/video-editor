from __future__ import annotations

from uuid import uuid4

# FastAPI may not be installed in all environments; make router optional
try:
    from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
    router = APIRouter(prefix="/api/v1/video", tags=["upload"])
except Exception:  # pragma: no cover
    router = None  # type: ignore


if router is not None:
    from io import BytesIO
    from src.api.schemas.upload import UploadInitResponse, ErrorResponse
    from src.utils.file_validator import (
        validate_filename_and_type,
        validate_file_size,
        validate_magic_bytes,
    )
    from src.utils.storage import get_storage_backend
    import asyncio
    import json
    from fastapi import WebSocket, WebSocketDisconnect
    from src.utils.redis_client import get_redis
    from src.utils.rate_limit import enforce_rate_limit
    from src.tasks.metadata import extract_and_store_metadata_task
    from src.db.session import create_all, session_scope
    from src.models.job import Job



    @router.post(
        "/upload",
        response_model=UploadInitResponse, dependencies=[Depends(enforce_rate_limit)],
        responses={400: {"model": ErrorResponse}, 413: {"model": ErrorResponse}},
        summary="Upload a video file",
    )
    async def upload_video(file: UploadFile = File(...)) -> UploadInitResponse:
        """Accept a multipart video upload and persist to configured storage.

        Validates extension, MIME type, size (<=2GB), and magic bytes.
        Chunked upload and progress are separate tasks (2.x).
        """
        upload_id = uuid4().hex

        # 1. Validate extension + MIME type
        try:
            validate_filename_and_type(file.filename, file.content_type or "")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        # 2. Read file into memory for size + magic-byte validation
        #    (Task 2.1 will introduce chunked streaming; for now we read all)
        try:
            contents = await file.read()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to read upload: {e}")
        finally:
            await file.close()

        # 3. Validate size
        try:
            validate_file_size(len(contents))
        except ValueError as e:
            raise HTTPException(status_code=413, detail=str(e))

        # 4. Validate magic bytes
        try:
            validate_magic_bytes(BytesIO(contents), file.filename)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        # 5. Persist to storage (local or S3)
        storage = get_storage_backend()
        storage_path = storage.save(BytesIO(contents), upload_id, file.filename)
        url = storage.get_url(storage_path)

        # Trigger metadata extraction task (non-blocking)
        try:
            job = extract_and_store_metadata_task.delay(upload_id, storage_path)
            job_id = job.id
            # Record job in DB (best-effort)
            try:
                create_all()
                with session_scope() as s:
                    s.add(Job(celery_id=job_id, job_type="EXTRACT_METADATA", upload_id=upload_id,
                              storage_path=storage_path, status="PENDING"))
            except Exception:
                pass
        except Exception:
            job_id = None

        return UploadInitResponse(
            upload_id=upload_id,
            filename=file.filename,
            status="uploaded",
            message="Upload received and validated",
            storage_path=storage_path,
            url=url,
            metadata_job_id=job_id,
        )

    # ---- Chunked upload (Task 2.1) ----
    import os
    import hashlib
    from typing import Optional
    from src.api.schemas.upload import UploadSessionInit, ChunkAckResponse
    from src.utils.upload_paths import chunk_path, chunk_dir

    DEFAULT_CHUNK_SIZE = int(os.getenv("UPLOAD_CHUNK_SIZE", str(1024 * 1024)))  # 1MB

    @router.post(
        "/upload/init",
        response_model=UploadSessionInit, dependencies=[Depends(enforce_rate_limit)],
        summary="Initialize a chunked upload session",
    )
    async def init_upload() -> UploadSessionInit:
        upload_id = uuid4().hex
        return UploadSessionInit(upload_id=upload_id, chunk_size=DEFAULT_CHUNK_SIZE)

    @router.post(
        "/upload/chunk",
        response_model=ChunkAckResponse,
        responses={400: {"model": ErrorResponse}},
        summary="Upload a single chunk",
    )
    async def upload_chunk(
        upload_id: str = Form(...),
        index: int = Form(...),
        total_chunks: int = Form(...),
        chunk: UploadFile = File(...),
        checksum: Optional[str] = Form(None),
    ) -> ChunkAckResponse:
        if index < 0 or total_chunks <= 0 or index >= total_chunks:
            raise HTTPException(status_code=400, detail="Invalid index/total_chunks")

        # Read chunk
        try:
            data = await chunk.read()
        finally:
            await chunk.close()

        # Optional checksum validation (MD5 hex)
        if checksum:
            md5 = hashlib.md5(data).hexdigest()
            if md5 != checksum:
                raise HTTPException(status_code=400, detail="Checksum mismatch for chunk")

        # Persist chunk to temp directory
        p = chunk_path(upload_id, index)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "wb") as f:
            f.write(data)

        # Update progress in Redis
        try:
            r = get_redis()
            key = f"progress:upload:{upload_id}"
            await r.hset(key, mapping={
                "upload_id": upload_id,
                "total_chunks": total_chunks,
            })
            await r.hincrby(key, "received_chunks", 1)
            await r.hincrby(key, "received_bytes", len(data))
            await r.hset(key, mapping={"status": "in_progress"})
        except Exception:
            # Do not fail upload on progress tracking issues
            pass

        return ChunkAckResponse(upload_id=upload_id, index=index, received_bytes=len(data))

    @router.post(
        "/upload/complete",
        response_model=UploadInitResponse,
        responses={400: {"model": ErrorResponse}, 413: {"model": ErrorResponse}},
        summary="Complete a chunked upload and assemble file",
    )
    async def complete_upload(
        upload_id: str = Form(...),
        filename: str = Form(...),
        total_chunks: int = Form(...),
        content_type: Optional[str] = Form(None),
    ) -> UploadInitResponse:
        # Reassemble
        assembled = bytearray()
        cdir = chunk_dir(upload_id)
        for i in range(total_chunks):
            part = cdir / f"{i}.part"
            if not part.exists():
                raise HTTPException(status_code=400, detail=f"Missing chunk {i}")
            assembled += part.read_bytes()

        # Validate filename/content_type, size, magic bytes
        try:
            validate_filename_and_type(filename, content_type or "")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        try:
            validate_file_size(len(assembled))
        except ValueError as e:
            raise HTTPException(status_code=413, detail=str(e))

        try:
            validate_magic_bytes(BytesIO(assembled), filename)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        # Save to storage
        storage = get_storage_backend()
        storage_path = storage.save(BytesIO(assembled), upload_id, filename)
        url = storage.get_url(storage_path)

        # Update progress to completed in Redis
        try:
            r = get_redis()
            key = f"progress:upload:{upload_id}"
            await r.hset(key, mapping={
                "upload_id": upload_id,
                "total_chunks": total_chunks,
                "status": "uploaded",
            })
        except Exception:
            pass



        # Cleanup chunks
        try:
            for f in cdir.glob("*.part"):
                try:
                    f.unlink()
                except Exception:
                    pass
            try:
                cdir.rmdir()
            except Exception:
                pass
        except Exception:
            pass

        # Trigger metadata extraction task (non-blocking)
        try:
            job = extract_and_store_metadata_task.delay(upload_id, storage_path)
            job_id = job.id
            # Record job in DB (best-effort)
            try:
                create_all()
                with session_scope() as s:
                    s.add(Job(celery_id=job_id, job_type="EXTRACT_METADATA", upload_id=upload_id,
                              storage_path=storage_path, status="PENDING"))
            except Exception:
                pass
        except Exception:
            job_id = None

        return UploadInitResponse(
            upload_id=upload_id,
            filename=filename,
            status="uploaded",
            message="Chunked upload completed",
            storage_path=storage_path,
            url=url,
            metadata_job_id=job_id,
        )




    @router.websocket("/ws/upload/{upload_id}/progress")
    async def upload_progress_ws(websocket: WebSocket, upload_id: str):
        """WebSocket that streams progress updates for a given upload_id."""
        await websocket.accept()
        try:
            r = get_redis()
        except Exception:
            await websocket.send_json({"upload_id": upload_id, "status": "unknown"})
            await websocket.close()
            return
        key = f"progress:upload:{upload_id}"
        prev: dict | None = None
        try:
            state = await r.hgetall(key)
            await websocket.send_json(_coerce_progress(upload_id, state))
            while True:
                await asyncio.sleep(0.5)
                curr = await r.hgetall(key)
                if curr != prev:
                    await websocket.send_json(_coerce_progress(upload_id, curr))
                    prev = curr
                    status = curr.get("status") if isinstance(curr, dict) else None
                    if status in ("uploaded", "failed"):
                        break
        except WebSocketDisconnect:
            return
        finally:
            try:
                await websocket.close()
            except Exception:
                pass


    def _coerce_progress(upload_id: str, raw: dict | None) -> dict:
        raw = raw or {}
        def _to_int(x):
            try:
                return int(x)
            except Exception:
                return 0
        return {
            "upload_id": upload_id,
            "received_chunks": _to_int(raw.get("received_chunks")),
            "total_chunks": _to_int(raw.get("total_chunks")),
            "received_bytes": _to_int(raw.get("received_bytes")),
            "status": raw.get("status") or "unknown",
        }
