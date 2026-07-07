from celery import Celery

from app.core.config import settings

celery = Celery("support", broker=settings.CELERY_BROKER_URL, backend=settings.CELERY_RESULT_BACKEND)
