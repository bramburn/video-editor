from __future__ import annotations

# Optional import pattern as elsewhere
try:
    from fastapi import APIRouter, HTTPException
    router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])
except Exception:  # pragma: no cover
    router = None  # type: ignore

if router is not None:
    from celery.result import AsyncResult
    from src.celery_app import celery_app
    from src.api.schemas.jobs import JobStatusResponse


    @router.get("/{job_id}/status", response_model=JobStatusResponse)
    async def job_status(job_id: str) -> JobStatusResponse:
        res: AsyncResult = celery_app.AsyncResult(job_id)
        state = res.state
        info = None
        err = None
        try:
            if res.successful():
                info = res.get(propagate=False)
            elif res.failed():
                err = str(res.result)
        except Exception:
            # Keep the endpoint resilient
            pass
        return JobStatusResponse(
            job_id=job_id,
            state=state,
            status=state,
            result=info if isinstance(info, dict) else None,
            error=err,
            progress=None,
        )

