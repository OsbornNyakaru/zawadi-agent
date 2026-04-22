"""Project configuration helpers."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"
GENERATED_DOCS_DIR = PROJECT_ROOT / "generated_docs"

load_dotenv(ENV_FILE)


@dataclass(frozen=True)
class SmtpConfig:
    """SMTP settings loaded from environment variables."""

    sender_email: str | None
    sender_password: str | None
    host: str
    port: int
    use_tls: bool

    @property
    def is_configured(self) -> bool:
        return bool(self.sender_email and self.sender_password)


def get_generated_docs_dir() -> Path:
    """Return the generated document directory, creating it on demand."""

    GENERATED_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    return GENERATED_DOCS_DIR


def get_smtp_config() -> SmtpConfig:
    """Build SMTP settings from environment variables."""

    return SmtpConfig(
        sender_email=os.getenv("SENDER_EMAIL"),
        sender_password=os.getenv("SENDER_APP_PASSWORD"),
        host=os.getenv("SMTP_HOST", "smtp.gmail.com"),
        port=int(os.getenv("SMTP_PORT", "587")),
        use_tls=os.getenv("SMTP_USE_TLS", "true").strip().lower() != "false",
    )
