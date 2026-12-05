const analyzeButton = document.getElementById("analyzeButton");
const analyzeUrlButton = document.getElementById("analyzeUrlButton");
const urlInput = document.getElementById("urlInput");
const statusMessage = document.getElementById("status");
const resultContainer = document.getElementById("resultContainer");

// FastAPI endpoints
const API_URL = "https://redjob-production.up.railway.app/redjob/api/analyze";
const ANALYZE_URL_API = "https://redjob-production.up.railway.app/redjob/api/analyze-url";
// Convert programming-style names into human-readable labels.
function formatDisplayText(value) {
  if (typeof value !== "string") {
    return value;
  }

  return value
    .replace(/_/g, " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

// =================================
// CIRCULAR GAUGE ANIMATION
// =================================

function animateRiskGauge(
  gaugeElement,
  percentageElement,
  targetPercentage,
  riskColor,
) {
  // Start animation from 0%
  let startTime = null;

  // Animation duration: 0.8 seconds (800 ms)
  const duration = 800;

  // Set risk color
  gaugeElement.style.setProperty("--risk-color", riskColor);

  // Reset circular progress
  gaugeElement.style.setProperty("--risk-progress", "0%");

  // Handle unavailable percentage
  if (targetPercentage === null) {
    percentageElement.textContent = "N/A";
    return;
  }

  // Animation function
  function animate(currentTime) {
    if (startTime === null) {
      startTime = currentTime;
    }

    // Calculate elapsed time
    const elapsedTime = currentTime - startTime;

    // Calculate animation progress
    const animationProgress = Math.min(elapsedTime / duration, 1);

    // Smooth animation effect
    const easedProgress = 1 - Math.pow(1 - animationProgress, 3);

    // Calculate current percentage
    const currentPercentage = targetPercentage * easedProgress;

    // Update circular gauge
    gaugeElement.style.setProperty("--risk-progress", currentPercentage + "%");

    // Update percentage number
    percentageElement.textContent = Math.round(currentPercentage) + "%";

    // Continue animation
    if (animationProgress < 1) {
      requestAnimationFrame(animate);
    }
  }

  // Start animation
  requestAnimationFrame(animate);
}

// =================================
// SHARED BACKEND CALL HELPER
// =================================

  // Update status banner text and color state (idle, loading, success, warning, error)
function setStatus(message, state = "idle") {
  statusMessage.textContent = message;
  statusMessage.className = `status-${state}`;
}

// Disable both action buttons while a request is in progress
function setButtonsDisabled(disabled) {
  analyzeButton.disabled = disabled;
  analyzeUrlButton.disabled = disabled;
}

async function analyzeWithBackend(endpoint, payload, loadingText) {
  setStatus(loadingText, "loading");

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 45000);

  let apiResponse;
  try {
    apiResponse = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
      signal: controller.signal,
    });
  } catch (fetchError) {
    if (fetchError.name === "AbortError") {
      throw new Error("Analysis timed out. Please try again.");
    }
    throw fetchError;
  } finally {
    clearTimeout(timeoutId);
  }

  let result;
  try {
    result = await apiResponse.json();
  } catch {
    throw new Error("Server returned an invalid response.");
  }

  if (!apiResponse.ok) {
    throw new Error(result.detail || "Backend request failed.");
  }

  // Handle non-job pages or blocked/login-required URLs cleanly
  if (result.status === "not_a_job" || result.status === "cannot_fetch") {
    setStatus(
      result.message || "Please open the job listing page and try again.",
      "warning",
    );
    return;
  }

  if (
    result.status !== "success" ||
    !result.job_information ||
    !result.risk_analysis
  ) {
    throw new Error("Invalid analysis response from backend.");
  }

  displayResults(result);
  setStatus("Analysis completed successfully.", "success");
}

// =================================
// ANALYZE CURRENT PAGE BUTTON
// =================================

analyzeButton.addEventListener("click", async () => {
  try {
    setButtonsDisabled(true);
    resultContainer.classList.add("hidden");
    setStatus("Checking current webpage...", "loading");

    const [tab] = await chrome.tabs.query({
      active: true,
      currentWindow: true,
    });

    if (!tab || !tab.id || !tab.url) {
      throw new Error("Unable to access the current tab.");
    }

    if (!tab.url.startsWith("http://") && !tab.url.startsWith("https://")) {
      throw new Error("Please open a normal website to analyze.");
    }

    setStatus("Collecting webpage information...", "loading");

    await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      files: ["content.js"],
    });

    const response = await chrome.tabs.sendMessage(tab.id, {
      type: "REDJOB_COLLECT_PAGE",
    });

    if (!response || !response.success) {
      throw new Error(
        response?.error || "Unable to collect webpage information.",
      );
    }

    await analyzeWithBackend(
      API_URL,
      response.data,
      "Analyzing job information with AI...",
    );
  } catch (error) {
    setStatus(error.message, "error");
    console.error("RedJob error:", error);
  } finally {
    setButtonsDisabled(false);
  }
});

// =================================
// ANALYZE PASTED URL BUTTON
// =================================

analyzeUrlButton.addEventListener("click", async () => {
  try {
    const rawUrl = urlInput.value.trim();

    if (!rawUrl.startsWith("http://") && !rawUrl.startsWith("https://")) {
      throw new Error("Please paste a valid http:// or https:// job link.");
    }

    setButtonsDisabled(true);
    resultContainer.classList.add("hidden");

    await analyzeWithBackend(
      ANALYZE_URL_API,
      { url: rawUrl },
      "Fetching job page and analyzing with AI...",
    );
  } catch (error) {
    setStatus(error.message, "error");
    console.error("RedJob URL error:", error);
  } finally {
    setButtonsDisabled(false);
  }
});

// Allow pressing Enter inside the URL input to submit
urlInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !analyzeUrlButton.disabled) {
    analyzeUrlButton.click();
  }
});

// =================================
// DISPLAY ANALYSIS RESULTS
// =================================

function displayResults(result) {
  const jobInformation = result.job_information;
  const riskAnalysis = result.risk_analysis;

  // =================================
  // RISK GAUGE
  // =================================

  const riskLevel = riskAnalysis.risk_level || "Unknown Risk";

  const riskPercentage = riskAnalysis.risk_percentage;

  const riskGauge = document.getElementById("riskGauge");

  const riskPercentageElement = document.getElementById("riskPercentage");

  const riskDescription = document.getElementById("riskDescription");

  // Determine risk color
  let riskColor = "#64748b";

  let riskMessage = "Risk assessment unavailable.";

  switch (riskLevel.toLowerCase()) {
    case "low risk":
      riskColor = "#16a34a";

      riskMessage = "This job shows relatively low risk indicators.";

      break;

    case "medium risk":
      riskColor = "#eab308";

      riskMessage = "Some warning signs require your attention.";

      break;

    case "high risk":
      riskColor = "#ea580c";

      riskMessage = "Multiple warning signs detected. Proceed carefully.";

      break;

    case "insufficient information":
      riskColor = "#64748b";

      riskMessage = "Not enough information to assess this job.";

      break;

    default:
      riskColor = "#64748b";

      riskMessage = "Risk assessment unavailable.";
  }

  // Convert invalid or missing scores to null so the gauge shows N/A
  const hasValidPercentage =
    typeof riskPercentage === "number" &&
    Number.isFinite(riskPercentage) &&
    riskPercentage >= 0 &&
    riskPercentage <= 100;

  const progress = hasValidPercentage ? riskPercentage : null;

  // Animate circular gauge and percentage
  animateRiskGauge(riskGauge, riskPercentageElement, progress, riskColor);

  // Display risk description
  riskDescription.textContent = riskMessage;

  // Display risk level badge
  const riskLevelElement = document.getElementById("riskLevel");

  riskLevelElement.textContent = riskLevel;

  riskLevelElement.style.backgroundColor = riskColor + "20";

  riskLevelElement.style.color = riskColor;

  // =================================
  // JOB INFORMATION
  // =================================

  // Populate extracted job details
  document.getElementById("jobTitle").textContent =
    jobInformation.job_title || "Job title unavailable";

  document.getElementById("companyName").textContent =
    "Company: " + (jobInformation.company_name || "Unknown");

  document.getElementById("jobLocation").textContent =
    "Location: " + (jobInformation.location || "Not provided");

  document.getElementById("jobSalary").textContent =
    "Salary: " + (jobInformation.salary || "Not provided");

  // =================================
  // FINDINGS
  // =================================

  const findingsList = document.getElementById("findingsList");

  findingsList.replaceChildren();

  if (
    Array.isArray(riskAnalysis.findings) &&
    riskAnalysis.findings.length > 0
  ) {
    riskAnalysis.findings.forEach((finding) => {
      const listItem = document.createElement("li");

      // Display finding reason
      const reason = document.createElement("strong");

      reason.textContent = finding.reason || "Warning";

      // Display supporting evidence
      const evidence = document.createElement("p");

      evidence.textContent =
        "Evidence: " + (finding.evidence || "Not provided");

      // Display severity
      const severity = document.createElement("p");

      severity.textContent = "Severity: " + (finding.severity || "Unknown");

      listItem.append(reason, evidence, severity);

      findingsList.appendChild(listItem);
    });
  } else {
    const listItem = document.createElement("li");

    listItem.textContent = "No suspicious findings were identified.";

    findingsList.appendChild(listItem);
  }

  // =================================
  // RECOMMENDATION
  // =================================

  document.getElementById("recommendation").textContent =
    riskAnalysis.recommendation || "No recommendation available.";

  // =================================
  // MISSING INFORMATION
  // =================================

  // Display missing job information.
  const missingInformationList = document.getElementById(
    "missingInformationList",
  );

  missingInformationList.innerHTML = "";

  if (
    Array.isArray(jobInformation.missing_information) &&
    jobInformation.missing_information.length > 0
  ) {
    jobInformation.missing_information.forEach((item) => {
      const li = document.createElement("li");

      li.textContent = formatDisplayText(item);

      missingInformationList.appendChild(li);
    });
  } else {
    const li = document.createElement("li");
    li.textContent = "No missing information reported.";

    missingInformationList.appendChild(li);
  }

  // =================================
  // ANALYSIS LIMITATIONS
  // =================================

  // Display analysis limitations.
  const limitationsList = document.getElementById("limitationsList");

  limitationsList.innerHTML = "";

  if (
    Array.isArray(riskAnalysis.limitations) &&
    riskAnalysis.limitations.length > 0
  ) {
    riskAnalysis.limitations.forEach((item) => {
      const li = document.createElement("li");

      li.textContent = formatDisplayText(item);

      limitationsList.appendChild(li);
    });
  } else {
    const li = document.createElement("li");
    li.textContent = "No additional limitations reported.";

    limitationsList.appendChild(li);
  }

  // =================================
  // SHOW RESULTS
  // =================================

  resultContainer.classList.remove("hidden");
}
