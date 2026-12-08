import io
import uuid

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pypdf import PdfReader

from app.db import Document, SessionLocal
from app.schemas import ChunkStrategy, IngestResponse
from app.services import vector_store
from app.services.chunking import chunk_text

router = APIRouter(tags=["ingestion"])


def extract_text(filename: str, data: bytes) -> str:
    if filename.lower().endswith(".pdf"):
        try:
            pages = PdfReader(io.BytesIO(data)).pages
            return "\n".join(p.extract_text() or "" for p in pages)
        except Exception as exc:
            raise HTTPException(400, "Could not read PDF") from exc
    if filename.lower().endswith(".txt"):
        return data.decode("utf-8", errors="replace")
    raise HTTPException(400, "Only .pdf and .txt files are supported")


@router.post("/documents", response_model=IngestResponse, status_code=201)
def ingest(
    file: UploadFile = File(...),
    strategy: ChunkStrategy = Form(ChunkStrategy.FIXED),
) -> IngestResponse:
    filename = file.filename or ""
    chunks = chunk_text(extract_text(filename, file.file.read()), strategy)
    if not chunks:
        raise HTTPException(400, "No extractable text found")
    document_id = str(uuid.uuid4())
    vector_store.store(document_id, filename, chunks)
    with SessionLocal() as db:
        db.add(Document(id=document_id, filename=filename,
                        strategy=strategy.value, chunk_count=len(chunks)))
        db.commit()
    return IngestResponse(document_id=document_id, filename=filename,
                          strategy=strategy, chunk_count=len(chunks))
