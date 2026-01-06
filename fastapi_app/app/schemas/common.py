from datetime import datetime
from typing import Any

from pydantic import BaseModel


class Message(BaseModel):
    message: str

    class Config:
        from_attributes = True


class Paginated(BaseModel):
    items: list[Any]
    total: int


class QARequest(BaseModel):
    question: str


class QAResponse(BaseModel):
    answer: str
    sources: list[str] = []


class AgentSearchRequest(BaseModel):
    query: str
    top_k: int = 6


class AgentSearchItem(BaseModel):
    movie_id: int
    title: str
    reason: str | None = None

    class Config:
        from_attributes = True


class AgentSearchResponse(BaseModel):
    items: list[AgentSearchItem]


class LiveSession(BaseModel):
    id: int
    title: str
    hls_url: str
    starts_at: datetime | None = None

    class Config:
        from_attributes = True


class Product(BaseModel):
    id: int
    name: str
    price: float
    currency: str = "CNY"
    image_url: str | None = None
    description: str | None = None

    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    name: str
    price: float
    currency: str = "CNY"
    image_url: str | None = None
    description: str | None = None


class OrderCreate(BaseModel):
    product_id: int
    quantity: int = 1
    buyer_name: str | None = None


class Order(BaseModel):
    id: int
    session_id: int
    product_id: int
    quantity: int
    status: str
    buyer_name: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True
