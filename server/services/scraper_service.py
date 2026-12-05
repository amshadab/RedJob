import ipaddress
import socket
import asyncio
from scrapling.fetchers import AsyncFetcher
from urllib.parse import urljoin,urlparse
from server.schemas.analyze_schema import (
    AnalyzeRequest,
    HeadingData,
    LinkData,
    MetadataData,
)
from server.exceptions.scraper_exception import ScrapeBlockedError

# URL fragments that usually indicate a login/signup redirect wall
LOGIN_URL_HINTS = (
    "/login",
    "/signin",
    "/signup",
    "/authwall",
    "/uas/login"
)

# Text phrases indicating CAPTCHA, JS-required, or blocked pages
BLOCKED_TEXT_HINTS = (
    "verify you are human",
    "captcha",
    "enable javascript",
    "access denied",
    "sign in to view",
    "log in to view",
    "please sign in",
)

# Validate scheme and block private/local IPs (SSRF protection)
async def validate_public_url(raw_url: str) -> str:
    url=raw_url.strip()
    parsed=urlparse(url)

    if parsed.scheme not in ("http","https") or not parsed.hostname:
        raise ScrapeBlockedError("Please enter a valid http:// or https:// job link.")

    try:
        ip_str = await asyncio.to_thread(socket.gethostbyname, parsed.hostname)
        ip_obj=ipaddress.ip_address(ip_str)
    except OSError as error:
        raise ScrapeBlockedError("Could not find that website. Please check the URL or open it in your browser.")from error

    if (ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved):
        raise ScrapeBlockedError("This URL points to a private/local address and cannot be fetched.")
    
    return url

# Fetch a public job webpage with Scrapling and map it to AnalyzeRequest
async def scrape_job_url(raw_url:str)->AnalyzeRequest:
    url = await validate_public_url(raw_url)

    try:
        page= await AsyncFetcher.get(url,timeout=15,follow_redirects=True)
    except Exception as error:
        raise ScrapeBlockedError(
            "Could not reach this website right now. Please open the page and click 'Analyze Current Page'."
        ) from error
    
    # Reject HTTP errors and login redirects with a browser-fallback message
    status = getattr(page, "status", None)
    final_url = str(getattr(page, "url", url) or url)

    if status in (401, 403, 429):
        raise ScrapeBlockedError(
            "This website blocked automated fetching or requires login. Please open the page and click 'Analyze Current Page'."
        )
    if status == 404:
        raise ScrapeBlockedError(
            "This job link was not found (404). Please check the URL."
        )
    if status and status >= 400:
        raise ScrapeBlockedError(
            f"Website returned an error (status {status}). Please open the page and click 'Analyze Current Page'."
        )
    if any(hint in final_url.lower() for hint in LOGIN_URL_HINTS):
        raise ScrapeBlockedError(
            "This website requires login/signup to view the job. Please open it in your browser and click 'Analyze Current Page'."
        )
    # Prefer main job container to reduce navigation/footer noise
    main_node = page.css("main, [role='main'], article").first
    if main_node:
        visible_text = str(
        main_node.get_all_text(
            ignore_tags=("script", "style", "noscript", "svg"),
            strip=True
        ) or ""
    )
    else:
        visible_text = str(
            page.get_all_text(ignore_tags=("script", "style", "noscript", "svg"), strip=True)
            or ""
        )
    # Stop if page looks empty or gated by login/CAPTCHA/JavaScript
    lower_text = visible_text.lower()
    if len(visible_text) < 200 or (len(visible_text) < 1200 and any(hint in lower_text for hint in BLOCKED_TEXT_HINTS)):
        raise ScrapeBlockedError(
            "Could not read job details automatically (page requires login, JavaScript, or human verification). Please open the page and click 'Analyze Current Page'."
        )
    
    # Extract page metadata, structured data, and links within schema limits
    title_node = page.css("title").first
    title = str((title_node.text if title_node else "") or "").strip()[:1000]

    headings = []
    for node in page.css("h1, h2, h3, h4, h5, h6")[:150]:
        text = str(node.get_all_text(strip=True) or "").strip()[:500]
        if text:
            tag = str(getattr(node, "tag", "")).lower()
            level = int(tag[1]) if len(tag) == 2 and tag[1].isdigit() else None
            headings.append(HeadingData(text=text, level=level))

    metadata = []
    for node in page.css("meta")[:100]:
        content = node.attrib.get("content")
        if content:
            name = node.attrib.get("name")
            prop = node.attrib.get("property")
            metadata.append(
                MetadataData(
                    name=str(name)[:200] if name else None,
                    property=str(prop)[:200] if prop else None,
                    content=str(content)[:2000],
                )
            )

    json_ld = []
    for node in page.css('script[type="application/ld+json"]')[:10]:
        content = str(node.text or "").strip()
        if content:
            json_ld.append(content[:20000])

    links = []
    for node in page.css("a[href]")[:100]:
        href = str(node.attrib.get("href") or "").strip()
        if href:
            links.append(
                LinkData(
                    text=str(node.get_all_text(strip=True) or "").strip()[:300],
                    url=urljoin(final_url, href)[:2048],
                )
            )

    return AnalyzeRequest(
        url=final_url[:2048],
        title=title or "Untitled Page",
        text=visible_text[:60000],
        headings=headings,
        metadata=metadata,
        json_ld=json_ld,
        links=links,
    )
