import logging
import smtplib
from email.mime.text import MIMEText

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.celery_app.celery import celery
from app.core.config import settings
from app.models.user import User

log = logging.getLogger("replies")
log.setLevel(logging.INFO)
log.addHandler(logging.FileHandler("reply_logs.log"))

db = create_engine(settings.DATABASE_URL.replace("+asyncpg", ""))


@celery.task
def send_email(user_id: int, ticket_title: str, message: str):
    with Session(db) as session:
        user = session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
        if not user:
            return

    msg = MIMEText(f"New reply on: {ticket_title}\n\n{message}")
    msg["Subject"] = f"Reply: {ticket_title}"
    msg["From"] = settings.FROM_EMAIL
    msg["To"] = user.email

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as smtp:
            if settings.SMTP_USER:
                smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            smtp.send_message(msg)
    except Exception as e:
        log.info("email failed for %s: %s", user.email, e)


# Backward compatible name (older queued messages)
@celery.task(name="app.celery_app.tasks.send_email_notification")
def send_email_notification(user_id: int, ticket_title: str, reply_message: str):
    return send_email(user_id, ticket_title, reply_message)


@celery.task
def log_reply(reply_id: int, ticket_id: int, agent_email: str, message: str):
    log.info("reply #%s on ticket #%s by %s: %s", reply_id, ticket_id, agent_email, message)

