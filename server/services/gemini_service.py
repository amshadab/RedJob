import asyncio
from google import genai
from server.config import GEMINI_API_KEY, GEMINI_EXTRACTION_MODEL, GEMINI_ANALYSIS_MODEL
from google.genai import types
from google.genai import errors
from server.schemas.job_extraction_schema import JobExtractionSchema
from server.schemas.risk_analysis_schema import RiskAnalysisSchema
import logging

logger=logging.getLogger(__name__)

# Maximum number of simultaneous Gemini requests
MAX_CONCURRENT_GEMINI_REQUESTS = 5
# Maximum number of attempts for temporary API failures
MAX_RETRIES = 3

# Initial waiting time before retrying
INITIAL_RETRY_DELAY = 2

# Limit simultaneous requests
gemini_semaphore = asyncio.Semaphore(MAX_CONCURRENT_GEMINI_REQUESTS)

# Create one reusable Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)


async def generate_response(model: str, prompt: str, config=None) -> str:

    # Limit simultaneous Gemini requests
    async with gemini_semaphore:

        # Start the retry waiting time
        retry_delay = INITIAL_RETRY_DELAY

        # Try the API request up to MAX_RETRIES times
        for attempt in range(MAX_RETRIES):

            try:

                # Send an asynchronous request to Gemini
                response = await client.aio.models.generate_content(
                    model=model, contents=prompt, config=config
                )

                # Return generated text
                if not response.text:
                    raise ValueError("Gemini returned an empty response.")
                return response.text

            except (errors.ServerError, errors.APIError) as error:

                # Retry only temporary server errors and rate limits
                status_code = getattr(error, "code", None)

                if status_code not in (429, 500, 502, 503, 504):
                    raise

                # Stop if all attempts have failed
                if attempt == MAX_RETRIES - 1:
                    raise

                # Wait before trying again
                logger.warning(
                 "Gemini temporary error %s. Retrying in %s seconds...",
                 status_code,
                 retry_delay,
             )

                await asyncio.sleep(retry_delay)

                # Double the waiting time
                retry_delay *= 2


# Step 1: Extract structured job fields (thinking disabled for faster extraction)
async def extract_job_information(
    prompt: str, system_instruction: str | None = None
) -> JobExtractionSchema:

    extraction_config = types.GenerateContentConfig(
        temperature=0.0,
        thinking_config=types.ThinkingConfig(thinking_budget=0),
        system_instruction=system_instruction,
        response_mime_type="application/json",
        response_schema=JobExtractionSchema,
    )

    response_text = await generate_response(
        GEMINI_EXTRACTION_MODEL, prompt, config=extraction_config
    )

    job_information = JobExtractionSchema.model_validate_json(response_text)
    return job_information


# Step 2: Evaluate scam indicators and assign risk level/score
async def analyze_job_risk(
    prompt: str, system_instruction: str | None = None
) -> RiskAnalysisSchema:

    analysis_config = types.GenerateContentConfig(
        temperature=0.0,
        system_instruction=system_instruction,
        response_mime_type="application/json",
        response_schema=RiskAnalysisSchema,
    )

    response_text = await generate_response(
        GEMINI_ANALYSIS_MODEL, prompt, config=analysis_config
    )

    risk_analysis = RiskAnalysisSchema.model_validate_json(response_text)

    return risk_analysis
