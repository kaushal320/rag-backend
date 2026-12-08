import uuid

from fastembed import TextEmbedding
from qdrant_client import QdrantClient, models

from app.config import settings

embedder = TextEmbedding(settings.embedding_model)
client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)


def embed(texts: list[str]) -> list[list[float]]:
    return [v.tolist() for v in embedder.embed(texts)]


def ensure_collection() -> None:
    if not client.collection_exists(settings.collection):
        size = len(embed(["probe"])[0])
        client.create_collection(
            settings.collection,
            vectors_config=models.VectorParams(size=size, distance=models.Distance.COSINE),
        )


def store(document_id: str, filename: str, chunks: list[str]) -> None:
    points = [
        models.PointStruct(
            id=str(uuid.uuid4()),
            vector=vector,
            payload={"document_id": document_id, "filename": filename, "text": chunk},
        )
        for chunk, vector in zip(chunks, embed(chunks))
    ]
    client.upsert(settings.collection, points=points)


def search(query: str, limit: int = 4) -> list[dict[str, str]]:
    result = client.query_points(settings.collection, query=embed([query])[0], limit=limit)
    return [p.payload for p in result.points if p.payload]
