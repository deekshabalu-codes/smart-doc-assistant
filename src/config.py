"""Reads the app's settings (API key and model name) from the environment.

Settings live in a `.env` file on your computer, not in the code, so your
secret key never ends up on GitHub.
"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

DEFAULT_MODEL = "claude-opus-5-5"


@dataclass(frozen=True)
class Settings:
    api_key: str | None  # None means "use the `ant auth login` sign-in instead"
    model: str


def get_settings() -> Settings:
    """Load settings from `.env` (if present) and the environment."""
    load_dotenv()  # copies values from .env into os.environ
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip() or None
    model = os.getenv("CLAUDE_MODEL", "").strip() or DEFAULT_MODEL
    return Settings(api_key=api_key, model=model)
