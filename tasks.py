import time
from celery import Task
from celery.utils.log import get_task_logger
from celery import shared_task

logger = get_task_logger(__name__)

class BaseTaskWithRetry(Task):
    autoretry_for = (Exception,)
    retry_kwargs = {'max_retries': 3}
    retry_backoff = True  
    retry_backoff_max = 600
    retry_jitter = True

@shared_task(bind=True, base=BaseTaskWithRetry)
def send_email(self, to_email, subject, body):
    """
    Simulated email sender:
    - In real-world replace with SMTP/email provider (SendGrid, SES, etc)
    - Using retries defined in BaseTaskWithRetry
    """
    logger.info("send_email task started: %s -> %s", subject, to_email)
    try:
        # Simulate occasional failure
        if to_email.endswith("@fail.test"):
            raise RuntimeError("Simulated email failure")

        # Simulate work
        time.sleep(2)

        result = {"status": "sent", "to": to_email, "subject": subject}
        logger.info("Email sent: %s", result)
        return result

    except Exception as exc:
        logger.exception("send_email failed, will retry if possible")
        raise self.retry(exc=exc)
