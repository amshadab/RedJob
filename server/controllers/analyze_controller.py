from fastapi import APIRouter, HTTPException
from server.schemas.analyze_schema import AnalyzeRequest
from server.services.gemini_service import send_to_n8n

router = APIRouter(prefix="/redjob/api")

@router.post("/analyze")
async def analyze_page(data:AnalyzeRequest):
    # try:
    #     job_data=data.model_dump()
        
    #     result = await send_to_n8n(job_data)
        
    #     return result
    # except ValueError as error:
    #     raise HTTPException(status_code=503,
    #         detail=str(error))
    # except Exception:
    #     raise HTTPException(status_code=502,
    #         detail="Unable to communicate with n8n.")
    return {
        "status": "success",
        "risk_level": "Medium Risk",
        "job_title": "Backend Developer",
        "company": "Example Company",
        "findings": [
            "Company information needs verification.",
            "Job description contains limited details."
        ],
        "recommendation": "Verify the company and job listing before applying."
    }
