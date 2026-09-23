"""
Shared configuration for MandalaMuse backend.
All secrets and credentials are read from environment variables with no fallbacks.
"""

import os
import logging

logger = logging.getLogger(__name__)


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} environment variable is not set.")
    return value


def load_config():
    """Load and validate all configuration. Call after load_dotenv()."""
    global JWT_SECRET, JWT_ALGORITHM
    global ADMIN_EMAIL, ADMIN_PASSWORD
    global RESEND_API_KEY, SENDER_EMAIL

    JWT_SECRET = _require_env("JWT_SECRET")
    JWT_ALGORITHM = "HS256"

    ADMIN_EMAIL = _require_env("ADMIN_EMAIL")
    ADMIN_PASSWORD = _require_env("ADMIN_PASSWORD")

    RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
    if not RESEND_API_KEY:
        logger.warning("RESEND_API_KEY is not set. Email sending is disabled.")

    SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "onboarding@resend.dev")


# Module-level placeholders — populated by load_config()
JWT_SECRET: str = ""
JWT_ALGORITHM: str = "HS256"
ADMIN_EMAIL: str = ""
ADMIN_PASSWORD: str = ""
RESEND_API_KEY: str = ""
SENDER_EMAIL: str = ""
