"""Settings loading and validation.

The API key is read from the environment (or a local .env file) and is never
hard-coded, printed or logged.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

DEFAULT_MODEL = "gemini-3.5-flash-lite"
KEY_VARIABLES = ("GEMINI_API_KEY", "GOOGLE_API_KEY")
PLACEHOLDER_KEYS = {"your_key_here", "paste_your_key_here", "changeme"}


class ConfigError(Exception):
    """Raised when required configuration is missing or invalid."""


@dataclass(frozen=True)
class Settings:
    """Runtime settings. repr=False keeps the key out of logs and tracebacks."""

    api_key: str = field(repr=False)
    model: str = DEFAULT_MODEL
    timeout_seconds: int = 60
    max_retries: int = 2
    max_input_chars: int = 1000


def _read_api_key() -> str:
    for name in KEY_VARIABLES:
        value = os.getenv(name, "").strip()
        if value:
            return value
    raise ConfigError(
        "No API key found. Copy .env.example to .env and set GEMINI_API_KEY."
    )


def load_settings() -> Settings:
    """Load settings from the environment and validate them."""
    load_dotenv()
    api_key = _read_api_key()

    if api_key.lower() in PLACEHOLDER_KEYS:
        raise ConfigError("GEMINI_API_KEY is still the placeholder. Add your real key.")
    if any(ch.isspace() for ch in api_key) or api_key[0] in "\"'" or api_key[-1] in "\"'":
        raise ConfigError("GEMINI_API_KEY has spaces or quotes. Remove them in .env.")

    model = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL
    return Settings(api_key=api_key, model=model)
