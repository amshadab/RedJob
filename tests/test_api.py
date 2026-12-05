# Offline FastAPI API tests (Gemini and Scrapling calls are mocked)
from fastapi.testclient import TestClient
from server.main import app
from server.schemas.job_extraction_schema import JobExtractionSchema
from server.schemas.risk_analysis_schema import RiskAnalysisSchema, FindingSchema
from server.exceptions.scraper_exception import ScrapeBlockedError
from server.schemas.analyze_schema import AnalyzeRequest
client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_rejects_missing_fields():
    response = client.post("/redjob/api/analyze", json={})
    assert response.status_code == 422


def test_analyze_success_with_mocked_ai(monkeypatch):
    async def fake_extract(prompt, system_instruction=None):
        return JobExtractionSchema(
            job_title="Python Developer",
            company_name="ABC Tech",
            location="Mumbai",
            salary="Rs. 30,000/month",
            application_method="Pay Rs. 1500 registration fee",
        )

    async def fake_analyze(prompt, system_instruction=None):
        return RiskAnalysisSchema(
            risk_level="High Risk",
            risk_percentage=80,
            findings=[
                FindingSchema(
                    reason="Requests upfront registration fee",
                    evidence="Pay Rs. 1500 registration fee",
                    severity="High",
                )
            ],
            recommendation="Do not pay any fee for an interview.",
            limitations=[],
        )

    monkeypatch.setattr("server.services.redjob_service.extract_job_information", fake_extract)
    monkeypatch.setattr("server.services.redjob_service.analyze_job_risk", fake_analyze)

    payload = {
        "url": "https://example.com/job/1",
        "title": "Python Developer",
        "text": "ABC Tech is hiring. Pay Rs. 1500 registration fee.",
    }
    response = client.post("/redjob/api/analyze", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["risk_analysis"]["risk_level"] == "High Risk"
    assert data["risk_analysis"]["risk_percentage"] == 80


def test_analyze_non_job_page_skips_risk_analysis(monkeypatch):
    async def fake_extract(prompt, system_instruction=None):
        return JobExtractionSchema(is_job_listing=False)

    async def fake_analyze(prompt, system_instruction=None):
        raise AssertionError("Step 2 should not run on non-job websites!")

    monkeypatch.setattr("server.services.redjob_service.extract_job_information", fake_extract)
    monkeypatch.setattr("server.services.redjob_service.analyze_job_risk", fake_analyze)

    payload = {
        "url": "https://example.com/fun-game",
        "title": "Play Free Online Racing Game",
        "text": "Press spacebar to jump and collect coins in this racing game!",
    }
    response = client.post("/redjob/api/analyze", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "not_a_job"
    assert "job listing" in data["message"].lower()



def test_analyze_url_blocked_returns_cannot_fetch(monkeypatch):
    async def fake_scrape(url):
        raise ScrapeBlockedError(
            "This website requires login. Please open the page and click 'Analyze Current Page'."
        )

    monkeypatch.setattr("server.controllers.analyze_controller.scrape_job_url", fake_scrape)

    response = client.post(
        "/redjob/api/analyze-url",
        json={"url": "https://linkedin.com/jobs/view/123"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "cannot_fetch"
    assert "analyze current page" in data["message"].lower()


def test_analyze_url_success_with_mocked_scraper_and_ai(monkeypatch):
    async def fake_scrape(url):
        return AnalyzeRequest(
            url=url,
            title="Python Developer",
            text="ABC Tech is hiring. Pay Rs. 1500 registration fee.",
        )

    async def fake_extract(prompt, system_instruction=None):
        return JobExtractionSchema(
            job_title="Python Developer",
            company_name="ABC Tech",
            application_method="Pay Rs. 1500 registration fee",
        )

    async def fake_analyze(prompt, system_instruction=None):
        return RiskAnalysisSchema(
            risk_level="High Risk",
            risk_percentage=85,
            findings=[],
            recommendation="Do not pay any registration fee.",
            limitations=[],
        )

    monkeypatch.setattr("server.controllers.analyze_controller.scrape_job_url", fake_scrape)
    monkeypatch.setattr("server.services.redjob_service.extract_job_information", fake_extract)
    monkeypatch.setattr("server.services.redjob_service.analyze_job_risk", fake_analyze)

    response = client.post(
        "/redjob/api/analyze-url",
        json={"url": "https://example.com/jobs/python"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["risk_analysis"]["risk_level"] == "High Risk"


def test_normalize_risk_score_prevents_random_medium_jump():
    from server.services.redjob_service import normalize_risk_score

    # Medium Risk with zero Medium/High findings should normalize back to Low Risk
    result = normalize_risk_score(
        RiskAnalysisSchema(
            risk_level="Medium Risk",
            risk_percentage=30,
            findings=[],
            recommendation="Verify details.",
        )
    )
    assert result.risk_level == "Low Risk"
    assert result.risk_percentage == 5

    # 1 Medium finding always produces 37%
    med = normalize_risk_score(
        RiskAnalysisSchema(
            risk_level="Medium Risk",
            risk_percentage=40,
            findings=[FindingSchema(reason="Gmail", evidence="@gmail", severity="Medium")],
            recommendation="Verify company email.",
        )
    )
    assert med.risk_level == "Medium Risk"
    assert med.risk_percentage == 37

    # Insufficient Information always stays None
    insuff = normalize_risk_score(
        RiskAnalysisSchema(
            risk_level="Insufficient Information",
            risk_percentage=15,
            findings=[],
            recommendation="Open full listing.",
        )
    )
    assert insuff.risk_percentage is None