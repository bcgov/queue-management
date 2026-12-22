"""Regression tests for Common Notify's duplicate request handling."""

from unittest.mock import Mock, patch
from uuid import UUID

import pytest


@pytest.fixture
def notify_post(app):
    app.config.update(
        EMAIL_PROVIDER="NOTIFY",
        SMS_PROVIDER="NOTIFY",
        NOTIFY_API_KEY="test-key",
        NOTIFY_API_BASE_URL="https://notify.invalid",
        NOTIFY_EMAIL_TEMPLATE_ID="email-template",
        NOTIFY_SMS_TEMPLATE_ID="sms-template",
    )
    response = Mock(status_code=201)
    response.json.return_value = {"id": "mock-notification"}
    with patch("api.services.notify_client.requests.post", return_value=response) as post:
        yield post


@pytest.mark.parametrize(
    ("channel", "body"),
    [
        ("email", {"to": ["test@example.invalid"], "subject": "Walk-In Reminder", "body": "Please return."}),
        ("sms", [{"user_telephone": "+16045550100", "type": "CUSTOM", "message": "Please return."}]),
    ],
)
def test_identical_independent_reminders_have_distinct_references(client, notify_post, channel, body):
    for _ in range(2):
        response = client.post(f"/api/v1/notifications/{channel}", json=body)
        assert response.status_code == 200

    assert notify_post.call_count == 2
    first, second = [call.kwargs["json"].copy() for call in notify_post.call_args_list]
    references = [first.pop("reference"), second.pop("reference")]
    assert first == second
    assert references[0] != references[1]
    assert all(ref.startswith("theq-") and UUID(ref[5:]).version == 4 for ref in references)


def test_prepared_submission_keeps_its_reference_on_reuse(app, notify_post):
    from api.services.notify_client import send_notification

    payload = {
        "template_id": "email-template",
        "email_address": "test@example.invalid",
        "personalisation": {"email_subject": "Reminder", "email_text": "Please return."},
        "reference": "theq-existing-reference",
    }
    with app.app_context():
        send_notification("email", payload)
    assert notify_post.call_args.kwargs["json"]["reference"] == "theq-existing-reference"
