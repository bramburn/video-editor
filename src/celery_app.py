from __future__ import annotations

from celery import Celery

from src.config.settings import get_settings


def make_celery() -> Celery:
    settings = get_settings()
    broker = settings.redis_url or "redis://localhost:6379/0"
    backend = broker

    app = Celery(
        "video_editor",
        broker=broker,
        backend=backend,
        include=[
            "src.tasks.metadata",
        ],
    )

    app.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="UTC",
        enable_utc=True,
        task_always_eager=False,  # tests can override
        task_eager_propagates=True,
        broker_connection_retry_on_startup=True,
    )
    return app


# Global Celery application entrypoint
celery_app = make_celery()

