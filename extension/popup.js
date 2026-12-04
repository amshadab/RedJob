const analyzeButton = document.getElementById("analyzeButton");
const statusMessage = document.getElementById("status");
const resultContainer = document.getElementById("resultContainer");

// FastAPI analyze endpoint
const API_URL = "http://127.0.0.1:8000/redjob/api/analyze";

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

  // Animation duration: 1.4 seconds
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
// ANALYZE BUTTON EVENT LISTENER
// =================================

analyzeButton.addEventListener("click", async () => {
  console.log("RedJob button clicked!");

  try {
    // Disable button during analysis
    analyzeButton.disabled = true;

    // Hide previous results
    resultContainer.classList.add("hidden");

    statusMessage.textContent = "Checking current webpage...";

    // Get currently active browser tab
    const [tab] = await chrome.tabs.query({
      active: true,
      currentWindow: true,
    });

    // Check whether current tab is accessible
    if (!tab || !tab.id || !tab.url) {
      throw new Error("Unable to access the current tab.");
    }

    // Allow only HTTP and HTTPS websites
    if (!tab.url.startsWith("http://") && !tab.url.startsWith("https://")) {
      throw new Error("Please open a normal website to analyze.");
    }

    statusMessage.textContent = "Collecting webpage information...";

    // Inject content.js into current webpage
    await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      files: ["content.js"],
    });

    // Request webpage information from content.js
    const response = await chrome.tabs.sendMessage(tab.id, {
      type: "REDJOB_COLLECT_PAGE",
    });

    // Check whether webpage collection succeeded
    if (!response || !response.success) {
      throw new Error(
        response?.error || "Unable to collect webpage information.",
      );
    }

    // Send collected information to FastAPI
    statusMessage.textContent = "Analyzing job information with AI...";

        const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 30000);

    let apiResponse;
    try {
      apiResponse = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(response.data),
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

    // Read backend response
    const result = await apiResponse.json();

    // Check for backend errors
    if (!apiResponse.ok) {
      throw new Error(result.detail || "Backend request failed.");
    }

    // Handle non-job websites cleanly
    if (result.status === "not_a_job") {
      statusMessage.textContent =
        result.message || "Please open a job listing page and try again.";
      return;
    }

    // Validate backend response
    if (
      result.status !== "success" ||
      !result.job_information ||
      !result.risk_analysis
    ) {
      throw new Error("Invalid analysis response from backend.");
    }

    // Display AI analysis
    displayResults(result);

    statusMessage.textContent = "Analysis completed successfully.";

    console.log("RedJob analysis result:", result);
  } catch (error) {
    // Display error message
    statusMessage.textContent = error.message;

    console.error("RedJob error:", error);
  } finally {
    // Enable button again
    analyzeButton.disabled = false;
  }
});

// =================================
// DISPLAY ANALYSIS RESULTS
// =================================

function displayResults(result) {
  // Get nested job information
  const jobInformation = result.job_information;

  // Get nested risk analysis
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

  // Check whether percentage is valid
  const hasValidPercentage =
    typeof riskPercentage === "number" &&
    Number.isFinite(riskPercentage) &&
    riskPercentage >= 0 &&
    riskPercentage <= 100;

  // Set target percentage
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

  // Display job title
  document.getElementById("jobTitle").textContent =
    jobInformation.job_title || "Job title unavailable";

  // Display company name
  document.getElementById("companyName").textContent =
    "Company: " + (jobInformation.company_name || "Unknown");

  // Display job location
  document.getElementById("jobLocation").textContent =
    "Location: " + (jobInformation.location || "Not provided");

  // Display salary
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
