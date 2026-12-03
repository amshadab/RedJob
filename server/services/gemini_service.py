import asyncio
from google import genai
from server.config import (
    GEMINI_API_KEY,
    GEMINI_EXTRACTION_MODEL,
    GEMINI_ANALYSIS_MODEL
)

MAX_CONCURRENT_GEMINI_REQUESTS = 5

gemini_semaphore = asyncio.Semaphore(
    MAX_CONCURRENT_GEMINI_REQUESTS
)

client = genai.Client(
    api_key=GEMINI_API_KEY
)

async def generate_response(model:str,prompt:str)->str:
    async with gemini_semaphore:
        response = await asyncio.to_thread(
            client.interactions.create,
            model=model,
            store=False
        )
        
        return response.output_text

async def extract_job_information(prompt:str)->str:
    return await generate_response(
        GEMINI_EXTRACTION_MODEL,
        prompt
    )

async def analyze_job_risk(prompt: str) -> str:

    return await generate_response(
        GEMINI_ANALYSIS_MODEL,
        prompt
    )