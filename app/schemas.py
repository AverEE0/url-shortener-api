"""Pydantic-схемы запросов и ответов."""

from datetime import datetime

from pydantic import BaseModel, HttpUrl, ConfigDict


class LinkCreate(BaseModel):
    url: HttpUrl


class LinkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    original_url: str
    created_at: datetime


class LinkStats(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    original_url: str
    clicks: int
    created_at: datetime
