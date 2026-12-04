from fastapi.testclient import TestClient
from server.main import app
from server.schemas.job_extraction_schema import JobExtractionSchema
from server.schemas.risk_analysis_schema import RiskAnalysisSchema, FindingSchema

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