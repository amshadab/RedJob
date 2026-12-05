import logging
import time
from collections import defaultdict

from fastapi import APIRouter, HTTPException, Request

from server.exceptions.scraper_exception import ScrapeBlockedError
from server.schemas.analyze_schema import AnalyzeRequest, AnalyzeUrlRequest
from server.services.redjob_service import analyze_job_listing
from server.services.scraper_service import scrape_job_url

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/redjob/api")

# In-memory per-IP rate limiting (10 requests per 60 seconds)
RATE_LIMIT_MAX_REQUESTS = 10
RATE_LIMIT_WINDOW_SECONDS = 60
request_timestamps: dict[str, list[float]] = defaultdict(list)


def check_rate_limit(client_ip: str) -> None:
    now = time.monotonic()
    cutoff = now - RATE_LIMIT_WINDOW_SECONDS
    recent = [t for t in request_timestamps[client_ip] if t > cutoff]

    if len(recent) >= RATE_LIMIT_MAX_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please wait a minute and try again.",
        )

    recent.append(now)
    request_timestamps[client_ip] = recent


async def run_analysis_pipeline(data: AnalyzeRequest) -> dict:
    """Run AI analysis and format the standard response."""
    try:
        result = await analyze_job_listing(data)

        if result.get("is_job_listing") is False:
            return {
                "status": "not_a_job",
                "message": result["message"],
            }

        return {
            "status": "success",
            **result,
        }
    except Exception as error:
        logger.exception("RedJob analysis error")
        raise HTTPException(
            status_code=502,
            detail="Unable to complete job analysis. Please try again later.",
        ) from error


# Endpoint for webpage data collected directly by the Chrome/Edge extension
@router.post("/analyze")
async def analyze_page(data: AnalyzeRequest, request: Request):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)
    return await run_analysis_pipeline(data)


# Endpoint for pasted job URLs: scrape first, then run the same AI pipeline
@router.post("/analyze-url")
async def analyze_url(data: AnalyzeUrlRequest, request: Request):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)

    try:
        page_data = await scrape_job_url(data.url)
    except ScrapeBlockedError as error:
        return {
            "status": "cannot_fetch",
            "message": str(error),
        }

    return await run_analysis_pipeline(page_data)