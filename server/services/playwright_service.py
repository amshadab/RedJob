from playwright.async_api import async_playwright
from server.services.url_validation_service import (
    validate_url_format,
    validate_public_host,
)
import json


async def check_browser_request(route, request):
    try:
        parsed_url = validate_url_format(request.url)
        validate_public_host(parsed_url)

        await route.continue_()
    except ValueError:
        await route.abort()


def is_job_posting(data):
    data_type = data.get("@type")

    if isinstance(data_type, str):
        data_type = [data_type]

    if not isinstance(data_type, list):
        return False

    for item in data_type:
        if isinstance(item, str):
            if item.rstrip("/").split("/")[-1] == "JobPosting":
                return True

    return False


def find_job_posting(data):
    if isinstance(data, dict):

        if is_job_posting(data):
            return data
        graph = data.get("@graph", [])

        result = find_job_posting(graph)
        if result is not None:
            return result

    elif isinstance(data, list):

        for item in data:
            result = find_job_posting(item)

            if result is not None:
                return result

    return None


async def extract_job_structured_data(page):
    scripts = await page.locator(
        'script[type="application/ld+json"]'
    ).all_text_contents()

    for script in scripts:
        try:
            data = json.loads(script)
        except json.JSONDecodeError:
            continue

        result = find_job_posting(data)

        if result is not None:
            return result

    return None


async def extract_job_html_data(page):
    title = None
    description = None

    title_selectors = [
        "h1",
        '[class*="job-title"]',
        '[id*="job-title"]',
        '[class*="jobTitle"]',
    ]

    description_selectors = [
        '[class*="job-description"]',
        '[id*="job-description"]',
        '[class*="jobDescription"]',
        "article",
        "main",
    ]
    for selector in title_selectors:
        element = page.locator(selector).first

        if await element.count() > 0:
            if await element.is_visible():
                text = (await element.inner_text()).strip()

                if text:
                    title = text
                    break
    for selector in description_selectors:
        element = page.locator(selector).first

        if await element.count() > 0:
            if await element.is_visible():
                text = (await element.inner_text()).strip()

                if text:
                    description = text[:10000]
                    break
    return {"title": title, "description": description}


async def extract_job_data(job_url: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        try:
            page = await browser.new_page()
            await page.route("**/*", check_browser_request)
            await page.goto(job_url, wait_until="domcontentloaded", timeout=30000)
            structured_data = await extract_job_structured_data(page)

            html_data = None

            if structured_data is None:
                html_data = await extract_job_html_data(page)

            page_title = await page.title()

            page_text = await page.locator("body").inner_text(timeout=10000)

            return {
                "job_url": job_url,
                "page_title": page_title,
                "page_text": page_text[:12000],
                "structured_data": structured_data,
                "html_data": html_data,
                "status": "extracted",
            }
        finally:
            await browser.close()
