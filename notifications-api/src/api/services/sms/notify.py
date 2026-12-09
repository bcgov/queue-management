"""Send SMS through Common Notify."""

import logging

from flask import current_app

from ..notify_client import send_notification
from .sms_base_service import SmsBaseService

LOGGER = logging.getLogger(__name__)


class Notify(SmsBaseService):
    """Common Notify SMS provider."""

    def send(self, sms_payload):
        sms_requests = (
            sms_payload if isinstance(sms_payload, list) else [sms_payload]
        )

        for index, sms_request in enumerate(sms_requests, start=1):
            try:
                if not sms_request.get("user_telephone"):
                    continue

                send_notification(
                    "sms",
                    {
                        "phone_number": sms_request["user_telephone"],
                        "template_id": current_app.config.get(
                            "NOTIFY_SMS_TEMPLATE_ID", ""
                        ),
                        "personalisation": {
                            "sms_text": self._construct_sms_text(sms_request),
                        },
                    },
                )
            except Exception as exc:
                # Do not log phone numbers or message contents.
                LOGGER.error(
                    "Notify SMS failed for recipient %s of %s (%s); "
                    "continuing with remaining recipients",
                    index,
                    len(sms_requests),
                    type(exc).__name__,
                )

    @staticmethod
    def _construct_sms_text(sms_request):
        message_type = sms_request.get("type", "REMINDER")

        if message_type == "CUSTOM":
            text = sms_request.get("message")
        else:
            template_variables = {
                "REMINDER": "SMS_REMINDER_TEMPLATE",
                "CHECKIN_CONFIRMATION": "SMS_CHECKIN_CONFIRMATION_TEMPLATE",
            }
            template_variable = template_variables.get(message_type)
            if not template_variable:
                raise ValueError("Unsupported SMS type: {}".format(message_type))

            template = current_app.config.get(template_variable, "")
            if not template:
                raise RuntimeError("{} is required".format(template_variable))

            values = dict(sms_request)
            values["app_url"] = current_app.config.get("APPOINTMENT_APP_URL", "")
            text = template.format(**values)

        if not text or not text.strip():
            raise ValueError("SMS message is empty")

        return text