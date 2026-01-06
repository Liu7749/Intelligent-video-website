from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class LiveSessionCreate(BaseModel):
    title: str
    hls_url: str
    rtmp_url: Optional[str] = None
    stream_key: Optional[str] = None
    starts_at: Optional[datetime] = None


class LiveSessionUpdate(BaseModel):
    title: Optional[str] = None
    hls_url: Optional[str] = None
    rtmp_url: Optional[str] = None
    stream_key: Optional[str] = None
    starts_at: Optional[datetime] = None


class LiveSessionDetail(BaseModel):
    id: int
    title: str
    hls_url: str
    rtmp_url: Optional[str] = None
    stream_key: Optional[str] = None
    starts_at: Optional[datetime] = None
    products: list[int] = Field(default_factory=list)

    class Config:
        from_attributes = True
