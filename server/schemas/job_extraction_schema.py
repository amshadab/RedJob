
from pydantic import BaseModel, Field


class JobExtractionSchema(BaseModel):

    is_job_listing: bool = Field(
        default=True,
        description="True only if this webpage is a job listing or hiring post; False for unrelated pages like games, news, videos, shopping, or homepages."
    )

    # Basic job information
    job_title: str | None = None
    company_name: str | None = None
    company_website: str | None = None

    # Job conditions
    location: str | None = None
    salary: str | None = None
    employment_type: str | None = None
    experience_level: str | None = None

    # Job description
    responsibilities: list[str] = Field(default_factory=list)
    requirements: list[str] = Field(default_factory=list)

    # Application information
    application_method: str | None = None
    contact_details: list[str] = Field(default_factory=list)

    # Information that could not be found
    missing_information: list[str] = Field(default_factory=list)
