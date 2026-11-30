from pydantic import BaseModel, HttpUrl


class JobScanRequest(BaseModel):
    job_url: HttpUrl