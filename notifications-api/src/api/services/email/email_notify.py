"""Send email through Common Notify."""

from flask import current_app

from ..notify_client import send_notification
from .email_base_service import EmailBaseService


class EmailNotify(EmailBaseService):
    """Common Notify email provider."""

    def send(self, email_payload):
        recipients = email_payload.get("to") or []
        if isinstance(recipients, str):
            recipients = [recipients]

        if not recipients:
            raise ValueError("Email recipient is required")

        # The compatibility endpoint accepts one address per request.
        for recipient in recipients:
            send_notification(
                "email",
                {
                    "email_address": recipient,
                    "template_id": current_app.config.get("NOTIFY_EMAIL_TEMPLATE_ID", ""),
                    "personalisation": {
                        "email_subject": email_payload.get("subject"),
                        "email_text": email_payload.get("body"),
                    },
                },
            )
