from celery import Celery

from app.core.config import settings

celery = Celery(
    "support",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.celery_app.tasks"],
)

# make sure tasks are registered even without autodiscover
import app.celery_app.tasks  # noqa: F401
