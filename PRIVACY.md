# RedJob Privacy Policy

**Last updated:** December 5, 2026

RedJob is a browser extension that helps users evaluate job listings for potential recruitment scams.

## What Data RedJob Collects
RedJob **only** reads webpage data when you explicitly click **Analyze Current Page** or **Analyze Pasted URL**:
- **Analyze Current Page:** Reads the active tab's URL, page title, visible text, headings, meta tags, JSON-LD structured data, and links.
- **Analyze Pasted URL:** Sends only the URL you paste in the input box so the RedJob server can fetch and analyze that public job page.

## How Your Data Is Used
- The collected job listing information is sent over HTTPS to the RedJob backend (`redjob-production.up.railway.app`) and processed by the Google Gemini API solely to extract job details and generate a scam risk assessment.
- Recent analysis results may be temporarily held in server memory for up to 10 minutes to speed up repeat checks of the exact same listing.
- Your browser's local IP address may be checked transiently in memory to enforce API rate limits.

## What RedJob Does Not Do
- RedJob does **not** track your browsing history in the background.
- RedJob does **not** require user accounts, passwords, or payment details.
- RedJob does **not** sell, rent, or share your data for advertising.

## Contact
If you have questions about this Privacy Policy, please open an issue at:
https://github.com/amshadab/RedJob
