
import asyncio

from server.services.gemini_service import extract_job_information
from server.prompts.extraction_prompt import EXTRACTION_SYSTEM_INSTRUCTION


async def main():

    # Sample job listing for testing
    job_listing = """
    Job Title: Python Developer

    Company: ABC Technologies

    Location: Mumbai, India

    Salary: Rs. 30,000 per month

    Requirements:
    - Knowledge of Python
    - Basic FastAPI experience

    Responsibilities:
    - Develop backend APIs
    - Maintain Python applications

    Application Method: Send your resume to careers@example.com
    """

    # Combine system instructions and job listing
    prompt = f"""
    {EXTRACTION_SYSTEM_INSTRUCTION}

    Extract job information from the following listing:

    {job_listing}
    """

    # Send the prompt to Gemini
    result = await extract_job_information(prompt)

    # Display the structured result
    print("\nEXTRACTION RESULT:")
    print(result.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
