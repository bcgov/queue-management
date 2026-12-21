"""Common Notify GC-compatible HTTP client."""

import logging
from uuid import uuid4

import requests
from flask import current_app

LOGGER = logging.getLogger(__name__)


def send_notification(channel, payload):
    """Submit a notification; return its acceptance response."""
    base_url = current_app.config.get("NOTIFY_API_BASE_URL", "").strip().rstrip("/")
    api_key = current_app.config.get("NOTIFY_API_KEY", "").strip()

    if not base_url or not api_key:
        raise RuntimeError("NOTIFY_API_BASE_URL and NOTIFY_API_KEY are required")

    if not payload.get("template_id"):
        raise RuntimeError("Notify template ID is required")

    # Notify can deduplicate independent reminders with identical content.
    # Keep an existing reference when resubmitting a prepared notification.
    if not payload.get("reference"):
        payload = {**payload, "reference": f"theq-{uuid4()}"}

    url = "{}/gcnotify/v2/notifications/{}".format(base_url, channel)

    try:
        response = requests.post(
            url,
            headers={
                "Authorization": "ApiKey-v1 {}".format(api_key),
                "Accept": "application/json",
            },
            json=payload,
            timeout=(5, 30),
            allow_redirects=False,
        )
    except requests.RequestException:
        LOGGER.error("Notify %s transport failure", channel)
        raise

    if response.status_code != 201:
        # Avoid logging keys, recipients or rendered message contents.
        LOGGER.error(
            "Notify %s submission failed: HTTP %s",
            channel,
            response.status_code,
        )
        raise RuntimeError(
            "Notify {} submission failed: HTTP {}".format(
                channel, response.status_code
            )
        )

    result = response.json()
    LOGGER.info(
        "Notify %s accepted: notification_id=%s",
        channel,
        result.get("id"),
    )
    return result
