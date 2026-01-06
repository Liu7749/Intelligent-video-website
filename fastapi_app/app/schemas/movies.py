from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class Movie(BaseModel):
    id: int
    title: str
    poster_url: Optional[str] = None
    area: Optional[str] = None
    language: Optional[str] = None
    year: Optional[str] = None
    remark: Optional[str] = None
    director: Optional[str] = None
    alias: Optional[str] = None
    synopsis: Optional[str] = None
    cast: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MovieCreate(BaseModel):
    title: str
    poster_url: Optional[str] = None
    area: Optional[str] = None
    language: Optional[str] = None
    year: Optional[str] = None
    remark: Optional[str] = None
    director: Optional[str] = None
    alias: Optional[str] = None
    synopsis: Optional[str] = None
    cast: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class MovieUpdate(BaseModel):
    title: Optional[str] = None
    poster_url: Optional[str] = None
    area: Optional[str] = None
    language: Optional[str] = None
    year: Optional[str] = None
    remark: Optional[str] = None
    director: Optional[str] = None
    alias: Optional[str] = None
    synopsis: Optional[str] = None
    cast: Optional[list[str]] = None
    tags: Optional[list[str]] = None
