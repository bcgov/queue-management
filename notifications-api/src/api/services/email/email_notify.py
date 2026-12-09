"""Send email through Common Notify."""

import logging

from flask import current_app

from ..notify_client import send_notification
from .email_base_service import EmailBaseService

LOGGER = logging.getLogger(__name__)


class EmailNotify(EmailBaseService):
    """Common Notify email provider."""

    def send(self, email_payload):
        recipients = email_payload.get("to") or []
        if isinstance(recipients, str):
            recipients = [recipients]

        if not recipients:
            raise ValueError("Email recipient is required")

        for index, recipient in enumerate(recipients, start=1):
            try:
                send_notification(
                    "email",
                    {
                        "email_address": recipient,
                        "template_id": current_app.config.get(
                            "NOTIFY_EMAIL_TEMPLATE_ID", ""
                        ),
                        "personalisation": {
                            "email_subject": email_payload.get("subject"),
                            "email_text": email_payload.get("body"),
                        },
                    },
                )
            except Exception as exc:
                # Do not log recipient addresses or message contents.
                LOGGER.error(
                    "Notify email failed for recipient %s of %s (%s); "
                    "continuing with remaining recipients",
                    index,
                    len(recipients),
                    type(exc).__name__,
                )