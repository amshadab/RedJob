
// Prevent registering the same message listener multiple times
if (!window.__REDJOB_CONTENT_SCRIPT_LOADED__) {
    window.__REDJOB_CONTENT_SCRIPT_LOADED__ = true;

    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {

        // Check whether the popup requested webpage collection
        if (message.type !== "REDJOB_COLLECT_PAGE") {
            return;
        }

        try {
            // Collect basic webpage information
            const pageTitle = (document.title || "").slice(0, 1000);
            const pageUrl = (window.location.href || "").slice(0, 2048);

            // Collect visible webpage text
            // Prefer main job content area to avoid menus, ads, and sidebars
            const mainContainer = document.querySelector("main, [role='main'], article");
            const pageText = (mainContainer?.innerText || document.body?.innerText || "").trim();

            // Collect all standard and accessibility-based headings
            const headings = Array.from(
                document.querySelectorAll(
                    "h1, h2, h3, h4, h5, h6, [role='heading'], [aria-level]"
                )
            )
                .map(heading => ({
                    text: (heading.innerText || "").trim().slice(0, 500),
                    level: heading.tagName.match(/^H[1-6]$/)
                        ? Number(heading.tagName[1])
                        : Number(heading.getAttribute("aria-level")) || null
                }))
                .filter(heading => heading.text)
                .slice(0, 150);

            // Collect webpage metadata
            const metadata = Array.from(
                document.querySelectorAll("meta")
            )
                .map(meta => {
                    const name = meta.getAttribute("name");
                    const property = meta.getAttribute("property");
                    const content = meta.getAttribute("content");

                    return {
                        name: name ? name.slice(0, 200) : null,
                        property: property ? property.slice(0, 200) : null,
                        content: content ? content.slice(0, 2000) : null
                    };
                })
                .filter(meta => meta.content)
                .slice(0, 100);

            // Collect JSON-LD structured data
            const jsonLd = Array.from(
                document.querySelectorAll(
                    'script[type="application/ld+json"]'
                )
            )
                .slice(0, 10)
                .map(script => script.textContent.trim())
                .filter(Boolean)
                .map(content => content.slice(0, 20000));

            // Collect webpage links
            const links = Array.from(
                document.querySelectorAll("a[href]")
            )
                .slice(0, 100)
                .map(link => ({
                    text: (link.innerText || "").trim().slice(0, 300),
                    url: (link.href || "").slice(0, 2048)
                }));

            
            // Prepare collected webpage information
            const collectedData = {
                url: pageUrl,
                title: pageTitle,
                text: pageText.slice(0, 60000),
                headings: headings,
                metadata: metadata,
                json_ld: jsonLd,
                links: links
            };

            // Send collected information back to popup.js
            sendResponse({
                success: true,
                data: collectedData
            });

        } catch (error) {

            // Return an error if collection fails
            sendResponse({
                success: false,
                error: error.message
            });
        }

        return true;
    });
}
