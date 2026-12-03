import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

GEMINI_EXTRACTION_MODEL = "gemini-3.1-flash-lite"
GEMINI_ANALYSIS_MODEL = "gemini-3.8-flash"

APP_NAME = "RedJob"
APP_VERSION = "1.0.0"