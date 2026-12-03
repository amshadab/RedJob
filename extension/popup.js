const analyzeButton = document.getElementById("analyzeButton");
const statusMessage = document.getElementById("status");
const resultContainer = document.getElementById("resultContainer");

// FastAPI analyze endpoint
const API_URL = "http://127.0.0.1:8000/redjob/api/analyze";

analyzeButton.addEventListener("click", async () => {
  try {
    analyzeButton.disabled = true;

    // Hide previous results
    resultContainer.classList.add("hidden");

    statusMessage.textContent = "Checking current webpage...";

    // Get the currently active browser tab
    const [tab] = await chrome.tabs.query({
      active: true,
      currentWindow: true,
    });

    // Check whether the current tab is accessible
    if (!tab || !tab.id || !tab.url) {
      throw new Error("Unable to access the current tab.");
    }

    // Allow only normal HTTP and HTTPS websites
    if (!tab.url.startsWith("http://") && !tab.url.startsWith("https://")) {
      throw new Error("Please open a normal website to analyze.");
    }

    statusMessage.textContent = "Collecting webpage information...";

    // Inject content.js into the current webpage
    await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      files: ["content.js"],
    });

    // Request webpage information from content.js
    const response = await chrome.tabs.sendMessage(tab.id, {
      type: "REDJOB_COLLECT_PAGE",
    });

    // Check whether webpage collection was successful
    if (!response || !response.success) {
      throw new Error(
        response?.error || "Unable to collect webpage information.",
      );
    }

    // Send collected information to FastAPI
    statusMessage.textContent = "Analyzing job information...";

    const apiResponse = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(response.data),
    });

    // Read the response from FastAPI
    const result = await apiResponse.json();

    // Check whether FastAPI returned an error
    if (!apiResponse.ok) {
      throw new Error(result.detail || "Backend request failed.");
    }

    // Display the analysis result
    displayResults(result);

    statusMessage.textContent = "Analysis completed successfully.";

    console.log("RedJob analysis result:", result);
  } catch (error) {
    statusMessage.textContent = error.message;

    console.error("RedJob error:", error);
  } finally {
    analyzeButton.disabled = false;
  }
});

// Display the analysis result inside the popup
function displayResults(result) {
  // Display risk level
  document.getElementById("riskLevel").textContent =
    result.risk_level || "Unknown Risk";

  // Display job title
  document.getElementById("jobTitle").textContent =
    result.job_title || "Job title unavailable";

  // Display company name
  document.getElementById("companyName").textContent =
    "Company: " + (result.company || "Unknown");

  // Display findings
  const findingsList = document.getElementById("findingsList");

  findingsList.replaceChildren();

  if (Array.isArray(result.findings)) {
    result.findings.forEach((finding) => {
      const listItem = document.createElement("li");

      listItem.textContent = finding;

      findingsList.appendChild(listItem);
    });
  }

  // Display recommendation
  document.getElementById("recommendation").textContent =
    result.recommendation || "No recommendation available.";

  // Show the results section
  resultContainer.classList.remove("hidden");
}
