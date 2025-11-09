from __future__ import annotations

from typing import Any

try:
    from fastapi import FastAPI
except Exception as e:  # pragma: no cover
    FastAPI = None  # type: ignore


def create_app() -> Any:
    if FastAPI is None:
        raise ImportError("FastAPI not installed. Install with `uv add fastapi uvicorn`.")

    app = FastAPI(title="Video Repurposing Platform", version="0.1.0")

    # Middleware
    try:
        from src.api.middleware.correlation import CorrelationIdMiddleware  # type: ignore
        from starlette.middleware import Middleware
        app.add_middleware(CorrelationIdMiddleware)
    except Exception:
        pass

    # Optional routers
    try:
        from src.api.health_endpoints import router as health_router  # type: ignore
        if health_router is not None:
            app.include_router(health_router)
    except Exception:
        pass

    try:
        from src.webhooks.assemblyai_webhook import router as aai_router  # type: ignore
        if aai_router is not None:
            app.include_router(aai_router)
    except Exception:
        pass

    try:
        from src.api.v1.upload import router as upload_router  # type: ignore
        if upload_router is not None:
            app.include_router(upload_router)
    except Exception:
        pass

    try:
        from src.api.v1.jobs import router as jobs_router  # type: ignore
        if jobs_router is not None:
            app.include_router(jobs_router)
    except Exception:
        pass

    return app

