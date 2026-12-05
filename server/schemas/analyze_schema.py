from typing import Annotated
from pydantic import BaseModel, Field


class HeadingData(BaseModel):
    text: str = Field(max_length=500)
    level: int | None = None


class MetadataData(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    property: str | None = Field(default=None, max_length=200)
    content: str | None = Field(default=None, max_length=2000)


class LinkData(BaseModel):
    text: str = Field(max_length=300)
    url: str = Field(max_length=2048)


class AnalyzeRequest(BaseModel):
    url: str = Field(max_length=2048)
    title: str = Field(max_length=1000)

    text: str = Field(max_length=60000)
    html: str = Field(default="", max_length=80000)

    headings: list[HeadingData] = Field(default_factory=list, max_length=150)
    metadata: list[MetadataData] = Field(default_factory=list, max_length=100)
    json_ld: list[Annotated[str, Field(max_length=20000)]] = Field(
        default_factory=list, max_length=10
    )
    links: list[LinkData] = Field(default_factory=list, max_length=100)

class AnalyzeUrlRequest(BaseModel):
    url: str = Field(max_length=2048)