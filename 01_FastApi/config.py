import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")


def get_openrouter_api_key() -> str:
    """Liest den OpenRouter API-Key aus der .env-Datei bzw. den Umgebungsvariablen."""
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key or api_key == "sk-or-v1-your-api-key-here":
        raise RuntimeError(
            "OPENROUTER_API_KEY ist nicht gesetzt. "
            "Bitte trage deinen echten Key in die Datei .env ein."
        )
    return api_key
