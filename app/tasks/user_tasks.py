import logging

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task
def log_user_event(user_id: int, event: str) -> None:
    logger.info("User event", extra={"user_id": user_id, "event": event})
