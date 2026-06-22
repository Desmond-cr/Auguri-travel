import os


def get_env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}


class Settings:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        self.data_dir = os.path.join(base_dir, "data")
        os.makedirs(self.data_dir, exist_ok=True)

        self.contact_log = os.path.join(self.data_dir, "contact_submissions.jsonl")
        self.booking_log = os.path.join(self.data_dir, "booking_submissions.jsonl")

        # Optional: enable verbose debug logs
        self.debug_http = get_env_bool("DEBUG_HTTP", default=False)

        # WhatsApp (Twilio) optional
        self.admin_whatsapp_phone = os.getenv("ADMIN_WHATSAPP_PHONE", "+2348082703423")
        self.twilio_account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.twilio_auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.twilio_whatsapp_phone = os.getenv("TWILIO_WHATSAPP_PHONE")

        # Flask
        self.port = int(os.environ.get("PORT", "5000"))
        self.host = os.environ.get("HOST", "0.0.0.0")

