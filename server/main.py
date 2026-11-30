from fastapi import FastAPI, Request
from server.controllers.job_controller import router as job_router
from fastapi.exceptions import RequestValidationError
from server.exceptions.exception_handlers import validation_exception_handler

app = FastAPI(
    title="FakeJob Shield API",
    description="Backend API for detecting fraudulent job listings.",
    version="1.0.0",
)

app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.include_router(job_router)


@app.get("/")
def home():
    return {"message": "FakeJob Shield API is running", "status": "active"}
