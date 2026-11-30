from fastapi import FastAPI
from server.controllers.job_controller import router as job_router

app = FastAPI(
    title="FakeJob Shield API",
    description="Backend API for detecting fraudulent job listings.",
    version="1.0.0"
)

app.include_router(job_router)


@app.get("/")
def home():
    return {
        "message": "FakeJob Shield API is running",
        "status": "active"
    }