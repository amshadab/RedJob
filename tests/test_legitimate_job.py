
import asyncio

from server.services.gemini_service import analyze_job_risk
from server.prompts.risk_analysis_prompt import RISK_ANALYSIS_SYSTEM_INSTRUCTION


async def main():

    # Sample legitimate job information
    extracted_job = """
    Job Title: Python Backend Developer

    Company: Infosys

    Company Website: https://www.infosys.com

    Location: Pune, India

    Salary: Rs. 4,00,000 to Rs. 6,00,000 per year

    Employment Type: Full-time

    Experience Level: Entry-level

    Requirements:
    - Knowledge of Python
    - Understanding of REST APIs
    - Basic SQL knowledge

    Responsibilities:
    - Develop backend applications
    - Maintain APIs
    - Work with development teams

    Application Method:
    Apply through the company's official careers website.
    """

    # Original webpage evidence
    webpage_evidence = """
    The company careers page lists a Python Backend Developer vacancy.

    Applicants must submit their resume through the official careers portal.

    The recruitment process includes:
    1. Resume screening.
    2. Technical assessment.
    3. Technical interview.
    4. HR interview.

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

    print("\nLEGITIMATE JOB RISK ANALYSIS:")
    print(result.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
