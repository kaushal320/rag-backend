import re

from app.schemas import ChunkStrategy


def fixed_chunks(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Split into fixed-size character windows that overlap."""
    return [text[i : i + size] for i in range(0, len(text), size - overlap)]


def sentence_chunks(text: str, size: int = 800) -> list[str]:
    """Group whole sentences up to roughly `size` characters."""
    chunks: list[str] = []
    current = ""
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if current and len(current) + len(sentence) > size:
            chunks.append(current)
            current = ""
        current = f"{current} {sentence}".strip()
    return chunks + [current] if current else chunks


def chunk_text(text: str, strategy: ChunkStrategy) -> list[str]:
    splitter = fixed_chunks if strategy is ChunkStrategy.FIXED else sentence_chunks
    return [c for c in splitter(text) if c.strip()]
