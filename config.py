"""Environment-backed application configuration."""
from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    adzuna_app_id: str = os.getenv("ADZUNA_APP_ID", "")
    adzuna_app_key: str = os.getenv("ADZUNA_APP_KEY", "")
    adzuna_country: str = os.getenv("ADZUNA_COUNTRY", "in")
    minimum_results: int = int(os.getenv("MINIMUM_RESULTS", "20"))
    target_results: int = int(os.getenv("TARGET_RESULTS", "100"))
    max_retries: int = min(2, max(0, int(os.getenv("MAX_RETRIES", "2"))))
    batch_size: int = max(1, int(os.getenv("BATCH_SIZE", "50")))
    demo_mode: bool = os.getenv("DEMO_MODE", "false").lower() == "true"

settings = Settings()

COUNTRY_LABELS = {
    "au": "Australia", "at": "Austria", "be": "Belgium", "br": "Brazil",
    "ca": "Canada", "fr": "France", "de": "Germany", "in": "India",
    "it": "Italy", "mx": "Mexico", "nl": "Netherlands", "nz": "New Zealand",
    "pl": "Poland", "sg": "Singapore", "za": "South Africa", "es": "Spain",
    "ch": "Switzerland", "gb": "United Kingdom", "us": "United States",
}

def infer_country_code(location: str, fallback: str = "in") -> str:
    """Infer a market code from explicit country/state names; otherwise use fallback."""
    value = (location or "").strip().lower()
    if any(token in value for token in ("united states", "usa", "u.s.", "texas", "california", "new york", "florida", "washington", "illinois", "austin", "san francisco", "seattle", "chicago", "boston")):
        return "us"
    if any(token in value for token in ("united kingdom", "uk", "england", "london", "manchester")): return "gb"
    if "canada" in value or "toronto" in value or "vancouver" in value: return "ca"
    if "australia" in value or "sydney" in value: return "au"
    if "india" in value or "bangalore" in value or "bengaluru" in value or "pune" in value: return "in"
    for code, label in COUNTRY_LABELS.items():
        if label.lower() in value: return code
    return fallback.lower()

