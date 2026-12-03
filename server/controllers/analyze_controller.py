
from fastapi import APIRouter, HTTPException

from server.schemas.analyze_schema import AnalyzeRequest
from server.services.redjob_service import analyze_job_listing


router = APIRouter(prefix="/redjob/api")


@router.post("/analyze")
async def analyze_page(data: AnalyzeRequest):

    try:

        # Run the complete RedJob AI analysis pipeline
        result = await analyze_job_listing(data)

        # Return the actual analysis results
        return {
            "status": "success",
            **result
        }

    except Exception as error:

        # Handle unexpected analysis failures
        print(f"RedJob analysis error: {error}")

        raise HTTPException(
            status_code=502,
            detail="Unable to complete job analysis. Please try again later."
        ) from error
