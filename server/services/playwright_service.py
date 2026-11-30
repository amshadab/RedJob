from playwright.async_api import async_playwright

async def extract_job_data(job_url:str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        try:
            page = await browser.new_page()
            await page.goto(
                job_url,
                wait_until="domcontentloaded",
                timeout=30000
            )
            page_title=await page.title()
            
            page_text= await page.locator("body").inner_html(
                timeout=10000
            )
            
            return {
                "job_url": job_url,
                "page_title": page_title,
                "page_text": page_text[:12000],
                "status": "extracted"
            }
        finally:
            await browser.close()