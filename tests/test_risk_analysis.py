
import asyncio

from server.services.gemini_service import analyze_job_risk
from server.prompts.risk_analysis_prompt import RISK_ANALYSIS_SYSTEM_INSTRUCTION


async def main():

    # Sample extracted job information
    extracted_job = """
    Job Title: Python Developer
    Company: ABC Technologies
    Location: Mumbai, India
    Salary: Rs. 30,000 per month
    Requirements:
    - Knowledge of Python
    - Basic FastAPI experience
    Application Method: Send resume to careers@example.com
    """

    # Original webpage evidence
    webpage_evidence = """
    Registration fee: Pay Rs. 1500 to confirm your interview.
    """

    # Combine instructions, extracted information and evidence
    prompt = f"""
    {RISK_ANALYSIS_SYSTEM_INSTRUCTION}

    EXTRACTED JOB INFORMATION:
    {extracted_job}

    ORIGINAL WEBPAGE EVIDENCE:
    {webpage_evidence}

    Analyze this job listing and return the risk assessment.
    """

    # Send the prompt to Gemini Model 2
    result = await analyze_job_risk(prompt)

    # Display the structured risk analysis
    print("\nRISK ANALYSIS RESULT:")
    print(result.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
