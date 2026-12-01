"""Asynchronous Celery tasks for expiry sweeps, alerts, and ML training."""

from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.expire_stale_listings")
def expire_stale_listings() -> dict[str, str]:
    """Mark active food listings past pickup_deadline as expired."""
    return {"status": "scheduled_stub"}


@celery_app.task(name="app.workers.tasks.release_unpaid_reservations")
def release_unpaid_reservations() -> dict[str, str]:
    """Cancel unpaid pending orders older than 10 minutes and restore stock."""
    return {"status": "scheduled_stub"}


@celery_app.task(name="app.workers.tasks.retrain_demand_models")
def retrain_demand_models() -> dict[str, str]:
    """Nightly batch job to refresh seller demand forecasts."""
    return {"status": "scheduled_stub"}
