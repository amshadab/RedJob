import os
from dotenv import load_dotenv

# Get the directory containing this config.py file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load the .env file from the server directory
load_dotenv(os.path.join(BASE_DIR, ".env"))

# Gemini API configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Gemini model configuration
GEMINI_EXTRACTION_MODEL = (
    os.getenv("GEMINI_EXTRACTION_MODEL", "gemini-3.5-flash-lite").strip()
    or "gemini-3.5-flash-lite"
)
GEMINI_ANALYSIS_MODEL = (
    os.getenv("GEMINI_ANALYSIS_MODEL", "gemini-3.5-flash-lite").strip()
    or "gemini-3.5-flash-lite"
)

# Application settings
APP_NAME = "RedJob"
APP_VERSION = "1.0.0"

# Fail fast on startup if the Gemini API key is missing
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing. Add it to server/.env or your environment variables.")

ALLOWED_ORIGINS=[
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS","*").split(",")
    if origin.strip()
]