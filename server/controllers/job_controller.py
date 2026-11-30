from fastapi import APIRouter,HTTPException
from server.schemas.job_schema import JobScanRequest
from server.services.url_validation_service import (
    validate_url_format,
    validate_public_host
)

router = APIRouter(
    prefix="/jobs",
    tags=["Job Analysis"]
)

@router.post("/analyze")
def analyze_job(job: JobScanRequest):
    
    try:
        parsed_url=validate_url_format(str(job.job_url))
        validate_public_host(parsed_url)
    except ValueError as error:
        raise HTTPException(status_code=400,detail=str(error))
    return {
        "message": "Job URL received successfully",
        "job_url": str(job.job_url),
        "status": "pending"
    }