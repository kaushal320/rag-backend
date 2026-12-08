# Document Ingestion and Conversational RAG API

FastAPI, Qdrant, Redis, SQLite, FastEmbed and Groq. Custom RAG, no chain libraries.

## Run (Python 3.10+)
Create a free Qdrant Cloud cluster and a free Redis Cloud database for the `.env` values.

    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env    # fill in your keys and URLs
    uvicorn app.main:app --reload

## Use
    curl -F "file=@sample.pdf" -F "strategy=sentence" localhost:8000/documents
    curl -H "Content-Type: application/json" -d '{"session_id":"s1","message":"What is this document about?"}' localhost:8000/chat
    curl -H "Content-Type: application/json" -d '{"session_id":"s1","message":"Book an interview"}' localhost:8000/chat

## Design
- Chunking: `fixed` (800 characters, 100 overlap) or `sentence` (whole sentences).
- Multi-turn: history lives in Redis; follow-ups are rewritten before retrieval.
- Booking: the LLM extracts fields, Pydantic validates them, SQLite stores them.

## Limitations
No authentication, tests or OCR for scanned PDFs. A failed database write can leave orphan vectors.
