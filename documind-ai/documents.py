"""Load, chunk and search uploaded documents."""
import io
import re

from docx import Document
from pypdf import PdfReader
from rank_bm25 import BM25Plus


def extract(name: str, data: bytes) -> list[tuple[str, str]]:
    """Return (location, text) pairs for a file."""
    ext = name.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        pages = PdfReader(io.BytesIO(data)).pages
        return [(f"p. {i}", p.extract_text() or "") for i, p in enumerate(pages, 1)]
    if ext == "docx":
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            lines += [" | ".join(c.text for c in row.cells) for row in table.rows]
        return [("document", "\n".join(lines))]
    return [("document", data.decode("utf-8", errors="replace"))]


def chunk(name: str, data: bytes, size: int = 220, overlap: int = 40) -> list[dict]:
    chunks = []
    for location, text in extract(name, data):
        words = text.split()
        for start in range(0, len(words), size - overlap):
            chunks.append({
                "source": f"{name}, {location}",
                "text": " ".join(words[start:start + size]),
            })
    return chunks


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def search(chunks: list[dict], query: str, k: int = 6) -> list[dict]:
    if not chunks:
        return []
    index = BM25Plus([tokenize(c["text"]) for c in chunks])
    scores = index.get_scores(tokenize(query))
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:k]
    return [chunks[i] for i in best]
