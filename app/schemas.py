import datetime as dt
from enum import Enum

from pydantic import BaseModel, EmailStr, Field


class ChunkStrategy(str, Enum):
    FIXED = "fixed"
    SENTENCE = "sentence"


class IngestResponse(BaseModel):
    document_id: str
    filename: str
    strategy: ChunkStrategy
    chunk_count: int


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = []
    booking_id: int | None = None


class BookingDetails(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    date: dt.date
    time: dt.time
