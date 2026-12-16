from sqlalchemy.orm import Session
from models.notification import Notification
from services.channels.email import EmailChannel
from services.channels.in_app import InAppChannel
from services.channels.sms import SMSChannel


def send_notification(db: Session, notification: Notification) -> bool:
    """Send notification through appropriate channel."""
    channel_map = {
        "email": EmailChannel(),
        "in_app": InAppChannel(),
        "sms": SMSChannel(),
    }

    channel = channel_map.get(notification.channel)
    if not channel:
        notification.status = "failed"
        db.commit()
        return False

    # errors are not caught here, so Celery can retry the task
    success = channel.send(notification)
    notification.status = "sent" if success else "failed"
    db.commit()
    return success
