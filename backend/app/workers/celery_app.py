"""Celery application and Beat schedule configuration."""

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "annsetu_workers",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    beat_schedule={
        "expire-stale-listings": {
            "task": "app.workers.tasks.expire_stale_listings",
            "schedule": 60.0,
        },
        "release-unpaid-reservations": {
            "task": "app.workers.tasks.release_unpaid_reservations",
            "schedule": 120.0,
        },
        "retrain-demand-models": {
            "task": "app.workers.tasks.retrain_demand_models",
            "schedule": crontab(hour=2, minute=0),
        },
    },
)
