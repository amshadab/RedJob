
import asyncio

from server.services.gemini_service import analyze_job_risk
from server.prompts.risk_analysis_prompt import RISK_ANALYSIS_SYSTEM_INSTRUCTION


async def main():

    # Sample job with some suspicious but unconfirmed indicators
    extracted_job = """
    Job Title: Junior Python Developer

    Company: Bright Future Solutions

    Company Website: Not provided

    Location: Remote

    Salary: Rs. 1,50,000 per month

    Employment Type: Full-time

    Experience Level: Fresher

    Requirements:
    - Basic Python knowledge
    - No professional experience required

    Responsibilities:
    - Develop Python applications
    - Work with APIs

    Application Method:
    Send resume to brightfuturejobs@gmail.com

    Missing Information:
    - Company website
    - Verified company address
    - Recruiter identity
    """

    # Original webpage evidence
    webpage_evidence = """
    Bright Future Solutions is hiring freshers for remote Python Developer roles.

    Salary: Rs. 1,50,000 per month.

    No company website or physical office address is mentioned.

    Applicants should send their resumes to brightfuturejobs@gmail.com.

    No registration fee, interview fee or security deposit is requested.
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

    print("\nBORDERLINE JOB RISK ANALYSIS:")
    print(result.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
