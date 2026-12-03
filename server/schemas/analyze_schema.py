
from pydantic import BaseModel, Field


class HeadingData(BaseModel):
    text: str
    level: int | None = None


class MetadataData(BaseModel):
    name: str | None = None
    property: str | None = None
    content: str | None = None


class LinkData(BaseModel):
    text: str
    url: str


class AnalyzeRequest(BaseModel):
    url: str = Field(max_length=2048)
    title: str = Field(max_length=1000)

    text: str = Field(max_length=60000)
    html: str = Field(max_length=80000)

    headings: list[HeadingData] = Field(default_factory=list, max_length=150)
    metadata: list[MetadataData] = Field(default_factory=list, max_length=100)
    json_ld: list[str] = Field(default_factory=list, max_length=10)
    links: list[LinkData] = Field(default_factory=list, max_length=100)
