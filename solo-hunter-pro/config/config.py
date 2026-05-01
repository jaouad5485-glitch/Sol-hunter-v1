"""
Secure configuration loader for Solo Hunter Pro.
Validates environment variables and provides a typed interface for the bot.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Path management
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

# Load environment variables
if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)
else:
    # In production, variables might be injected directly into the environment
    load_dotenv()

class Config:
    """
    Centralized configuration class with strict validation.
    """
    def __init__(self):
        self.TELEGRAM_API_ID = self._get_required("TELEGRAM_API_ID")
        self.TELEGRAM_API_HASH = self._get_required("TELEGRAM_API_HASH")
        self.PRIVATE_KEY = self._get_required("PRIVATE_KEY")
        self.RPC_URL = self._get_required("RPC_URL")
        self.SHREDSTREAM_RPC = self._get_required("SHREDSTREAM_RPC")

        # Optional or default settings
        self.DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    def _get_required(self, var_name: str) -> str:
        """ Fetches a variable or raises a descriptive error. """
        val = os.getenv(var_name)
        if not val:
            raise EnvironmentError(
                f"CRITICAL: Missing required environment variable: '{var_name}'. "
                f"Ensure it is set in your .env file or system environment."
            )
        return val

# Singleton instance
settings = Config()
