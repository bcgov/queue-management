# Copyright © 2019 Province of British Columbia
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Email provider selection."""

from flask import current_app

from .email_base_service import EmailBaseService


def get_email_service():
    """Return email service implementation."""
    from .email_ches_notify import EmailChesNotify
    from .email_gc_notify import EmailGCNotify
    from .email_log_notify import EmailLogNotify
    from .email_notify import EmailNotify

    provider = current_app.config.get("EMAIL_PROVIDER", "GC_NOTIFY").strip().upper()
    instance: EmailBaseService
    if provider == "NOTIFY":
        instance = EmailNotify()
    elif provider == "CHES":
        instance = EmailChesNotify()
    elif provider == "LOG":
        instance = EmailLogNotify()
    else:
        instance = EmailGCNotify()
    return instance
