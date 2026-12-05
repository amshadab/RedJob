# RedJob

AI-powered browser extension and FastAPI backend that helps job seekers evaluate job listings for potential recruitment scams.

## Features

- **Analyze Current Page:** Reads the active job listing tab from the browser Side Panel and runs AI scam analysis.
- **Analyze Pasted URL:** Paste any public job link and fetch it on the backend with Scrapling (with a friendly prompt to open the page in the browser if a site requires login or blocks automated fetching).
- **Non-Job Detection:** Detects unrelated pages (such as news or game sites) after Step 1 and skips Step 2 risk scoring to save time and API calls.
- **Two-Step AI + Rule Analysis:**
  1. Extracts structured job fields (`JobExtractionSchema`).
  2. Runs deterministic Python checks (fee keywords, free personal email contacts, WhatsApp/Telegram links, insecure `http://`) and evaluates scam risk (`RiskAnalysisSchema` with `0–100%` score, risk level, findings with evidence, missing info, and recommendations).
- **Caching & Rate Limiting:** 10-minute in-memory result cache and per-IP rate limiting (10 requests/minute).

## Tech Stack

- **Browser Extension (`extension/`):** Manifest V3 (Chrome & Microsoft Edge), Side Panel API, HTML5, CSS3, Vanilla JavaScript
- **Backend (`server/`):** Python 3.12, FastAPI, Uvicorn, Pydantic v2, Google Gemini (`google-genai`), Scrapling (`scrapling[fetchers]`), `python-dotenv`
- **Testing (`tests/`):** Pytest, FastAPI `TestClient` (with mocked AI & scraper responses)

## Project Structure

```text
RedJob/
├── extension/              # Browser extension (Manifest V3 Side Panel)
│   ├── manifest.json
│   ├── background.js
│   ├── content.js
│   ├── popup.html
│   ├── popup.css
│   ├── popup.js
│   └── images/
├── server/                 # FastAPI backend
│   ├── main.py
│   ├── config.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── controllers/
│   ├── exceptions/
│   ├── prompts/
│   ├── schemas/
│   └── services/
├── tests/                  # Automated API tests (test_api.py) & manual scripts
├── Procfile                # Railway process file
├── requirements.txt        # Root dependencies list for Railway
└── PRIVACY.md              # Privacy Policy
```

## Local Setup

1. **Create and activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install Python dependencies:**
   ```powershell
   pip install -r server/requirements.txt
   ```

3. **Configure environment variables:**
   Copy `server/.env.example` to `server/.env` and add your Gemini API key:
   ```text
   GEMINI_API_KEY=your_gemini_api_key_here
   ALLOWED_ORIGINS=*
   GEMINI_EXTRACTION_MODEL=gemini-3.5-flash-lite
   GEMINI_ANALYSIS_MODEL=gemini-3.5-flash-lite
   ```

4. **Start the backend server:**
   ```powershell
   uvicorn server.main:app --reload --host 127.0.0.1 --port 8000
   ```
   Health check: `http://127.0.0.1:8000/health`

5. **Load the extension in Chrome or Microsoft Edge:**
   - Open `edge://extensions/` (or `chrome://extensions/`) and enable **Developer mode**.
   - Click **Load unpacked** and select the `extension/` folder.
   - *(Note: `extension/popup.js` currently points to the live Railway backend URL. Change `API_URL` and `ANALYZE_URL_API` to `http://127.0.0.1:8000/...` if you want to test against your local server.)*

## Running Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Privacy

See [PRIVACY.md](PRIVACY.md) for details on how webpage data is handled.
