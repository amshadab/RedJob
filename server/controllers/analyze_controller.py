import logging
from fastapi import APIRouter, HTTPException,Request
import time
from collections import defaultdict
from server.schemas.analyze_schema import AnalyzeRequest
from server.services.redjob_service import analyze_job_listing

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/redjob/api")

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

@router.post("/analyze")
async def analyze_page(data: AnalyzeRequest, request: Request):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)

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
