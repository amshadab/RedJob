import pytest
from unittest.mock import AsyncMock
from server.services.playwright_service import (
    check_browser_request,
    extract_job_structured_data,
    extract_job_html_data,
    is_job_posting
)
from playwright.async_api import async_playwright

@pytest.mark.asyncio
async def test_private_ip_request_blocked():
    
    route = AsyncMock()
    request = AsyncMock()
    
    request.url="http://127.0.0.1"
    await check_browser_request(route, request)

    route.abort.assert_awaited_once()
    route.continue_.assert_not_awaited()


@pytest.mark.asyncio
async def test_public_website_request_allowed():

    route = AsyncMock()
    request = AsyncMock()

    request.url = "https://example.com"

    await check_browser_request(route, request)

    route.continue_.assert_awaited_once()
    route.abort.assert_not_awaited()
    
    
@pytest.mark.asyncio
async def test_extract_jobposting_json_ld():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            page = await browser.new_page()

            await page.set_content("""
                <html>
                    <head>
                        <script type="application/ld+json">
                        {
                            "@type": "JobPosting",
                            "title": "Python Developer",
                            "description": "Looking for a Python developer",
                            "employmentType": "FULL_TIME"
                        }
                        </script>
                    </head>
                    <body>
                        <h1>Python Developer</h1>
                    </body>
                </html>
            """)

            result = await extract_job_structured_data(page)

            assert result["title"] == "Python Developer"
            assert result["@type"] == "JobPosting"

        finally:
            await browser.close()

@pytest.mark.asyncio
async def test_extract_jobposting_with_type_list():

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        try:
            page = await browser.new_page()

            await page.set_content("""
                <script type="application/ld+json">
                {
                    "@type": ["JobPosting", "Thing"],
                    "title": "Backend Developer"
                }
                </script>
            """)

            result = await extract_job_structured_data(page)

            assert result["title"] == "Backend Developer"
            assert is_job_posting(result) is True

        finally:
            await browser.close()

@pytest.mark.asyncio
async def test_extract_job_html_data():

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        try:
            page = await browser.new_page()

            await page.set_content("""
                <html>
                    <body>
                        <h1>Backend Developer</h1>

                        <div class="job-description">
                            We are looking for a Python developer.
                        </div>
                    </body>
                </html>
            """)

            result = await extract_job_html_data(page)

            assert result["title"] == "Backend Developer"

            assert result["description"] == (
                "We are looking for a Python developer."
            )

        finally:
            await browser.close()

def test_is_job_posting_schema_url():

    data = {
        "@type": "https://schema.org/JobPosting",
        "title": "Python Developer"
    }

    assert is_job_posting(data) is True

def test_is_job_posting_schema_url_list():

    data = {
        "@type": [
            "https://schema.org/JobPosting",
            "Thing"
        ]
    }

    assert is_job_posting(data) is True
    
@pytest.mark.asyncio
async def test_extract_jobposting_from_json_array():

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        try:
            page = await browser.new_page()

            await page.set_content("""
                <script type="application/ld+json">
                [
                    {
                        "@type": "Organization",
                        "name": "Example Company"
                    },
                    {
                        "@type": "JobPosting",
                        "title": "Python Developer"
                    }
                ]
                </script>
            """)

            result = await extract_job_structured_data(page)

            assert result["title"] == "Python Developer"

        finally:
            await browser.close()

@pytest.mark.asyncio
async def test_extract_jobposting_from_nested_graph():

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        try:
            page = await browser.new_page()

            await page.set_content("""
                <script type="application/ld+json">
                {
                    "@graph": [
                        {
                            "@type": "Organization",
                            "name": "Example Company"
                        },
                        {
                            "@graph": [
                                {
                                    "@type": "JobPosting",
                                    "title": "Backend Developer"
                                }
                            ]
                        }
                    ]
                }
                </script>
            """)

            result = await extract_job_structured_data(page)

            assert result["title"] == "Backend Developer"

        finally:
            await browser.close()