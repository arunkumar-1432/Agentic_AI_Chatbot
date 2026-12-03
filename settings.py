from pathlib import Path
import os
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=True)

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip().strip('"').strip("'")
GOOGLE_MODEL = os.getenv("GOOGLE_MODEL", "gemini-3.8-flash").strip() or "gemini-3.8-flash"

try:
    MAX_MEMORY_MESSAGES = max(2, int(os.getenv("MAX_MEMORY_MESSAGES", "12")))
except ValueError:
    MAX_MEMORY_MESSAGES = 12

_PLACEHOLDERS = {
    "",
    "your_google_api_key_here",
    "paste_your_new_key_here",
    "paste_your_api_key_here",
    "your_actual_gemini_api_key",
    "your_api_key",
}

API_KEY_CONFIGURED = (
    GOOGLE_API_KEY.lower() not in _PLACEHOLDERS
    and not GOOGLE_API_KEY.lower().startswith("your_")
    and not GOOGLE_API_KEY.lower().startswith("paste_")
)
