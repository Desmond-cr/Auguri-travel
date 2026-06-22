import os
from typing import Optional

from twilio.rest import Client


def send_whatsapp_twilio(*, phone: str, message: str) -> Optional[object]:
    """Send WhatsApp message via Twilio.

    Returns the Twilio message object if sent, otherwise None.
    """

    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    from_phone = os.getenv("TWILIO_WHATSAPP_PHONE")  # e.g., "whatsapp:+1234567890"

    if not all([account_sid, auth_token, from_phone]):
        return None

    client = Client(account_sid, auth_token)

    if not phone.startswith("whatsapp:"):
        phone = f"whatsapp:{phone}"

    return client.messages.create(
        from_=from_phone,
        to=phone,
        body=message,
    )

