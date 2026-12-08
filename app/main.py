from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import chat, ingest
from app.db import Base, engine
from app.services.vector_store import ensure_collection


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(engine)
    ensure_collection()
    yield


app = FastAPI(title="RAG Backend", lifespan=lifespan)
app.include_router(ingest.router)
app.include_router(chat.router)
