
import asyncio

from server.schemas.analyze_schema import AnalyzeRequest
from server.services.redjob_service import analyze_job_listing


async def main():

    # Sample webpage data
    page_data = AnalyzeRequest(
        url="https://example.com/jobs/python",
        title="Python Developer Job",

        text="""
        ABC Technologies is hiring Python Developers.

        Location: Mumbai
        Salary: Rs. 30,000 per month

        Requirements:
        - Knowledge of Python
        - Basic FastAPI experience

        Registration fee:
        Pay Rs. 1500 to confirm your interview.
        """,

        html="<html><body>Sample job listing</body></html>",

        headings=[],
        metadata=[],
        json_ld=[],
        links=[]
    )

    # Run the complete RedJob analysis
    result = await analyze_job_listing(page_data)

    # Display extracted job information
    print("\nJOB INFORMATION:")
    print(result["job_information"])

    # Display risk analysis
    print("\nRISK ANALYSIS:")
    print(result["risk_analysis"])


if __name__ == "__main__":
    asyncio.run(main())
