from celery import Celery

celery_app = Celery(
    "coffee",
    broker="redis://coffee-redis:6379/0",
    backend="redis://coffee-redis:6379/0",
)

celery_app.autodiscover_tasks(["app.core"])


import app.core.email_task  # <-- important

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
