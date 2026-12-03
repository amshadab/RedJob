
import asyncio

from server.services.gemini_service import analyze_job_risk
from server.prompts.risk_analysis_prompt import RISK_ANALYSIS_SYSTEM_INSTRUCTION


async def main():

    # Very limited extracted job information
    extracted_job = """
    Job Title: Not provided
    Company: Not provided
    Company Website: Not provided
    Location: Not provided
    Salary: Not provided
    Employment Type: Not provided
    Experience Level: Not provided

    Responsibilities: None provided
    Requirements: None provided
    Application Method: Not provided

    Missing Information:
    - Job title
    - Company name
    - Company website
    - Salary
    - Job responsibilities
    - Job requirements
    - Application method
    """

    # Very limited webpage evidence
    webpage_evidence = """
    We are hiring!

    Contact us for more details.
    """

    # Build the analysis prompt
    prompt = f"""
    {RISK_ANALYSIS_SYSTEM_INSTRUCTION}

    EXTRACTED JOB INFORMATION:
    {extracted_job}

    ORIGINAL WEBPAGE EVIDENCE:
    {webpage_evidence}

    Analyze this job listing and return the risk assessment.
    """

    # Analyze the job listing
    result = await analyze_job_risk(prompt)

    print("\nINSUFFICIENT INFORMATION TEST:")
    print(result.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
