from fastapi import APIRouter
from server.schemas.job_schema import JobScanRequest

router = APIRouter(
    prefix="/jobs",
    tags=["Job Analysis"]
)

@router.post("/analyze")
def analyze_job(job: JobScanRequest):
    return {
        "message": "Job URL received successfully",
        "job_url": str(job.job_url),
        "status": "pending"
    }