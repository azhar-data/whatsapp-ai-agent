"""Document ingestion and TF-IDF retrieval for a small personal knowledge base."""
from pathlib import Path
import re
from .config import KNOWLEDGE_BASE_DIR
from .database import save_chunks, all_chunks


def _read_document(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md", ".csv"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        from pypdf import PdfReader
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    if suffix == ".docx":
        from docx import Document
        return "\n".join(p.text for p in Document(str(path)).paragraphs)
    raise ValueError("Supported formats: PDF, DOCX, TXT, MD, CSV")


def _split(text: str, size=900, overlap=120):
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return []
    chunks, start = [], 0
    while start < len(clean):
        end = min(start + size, len(clean))
        chunks.append(clean[start:end])
        if end == len(clean):
            break
        start = end - overlap
    return chunks


def ingest_file(path: Path):
    text = _read_document(path)
    chunks = _split(text)
    if not chunks:
        raise ValueError("No readable text found in document")
    save_chunks(path.name, chunks)
    return len(chunks)


def ingest_directory():
    KNOWLEDGE_BASE_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for path in KNOWLEDGE_BASE_DIR.iterdir():
        if path.is_file() and path.suffix.lower() in {".pdf", ".docx", ".txt", ".md", ".csv"}:
            try:
                count += ingest_file(path)
            except Exception:
                continue
    return count


def retrieve(query: str, top_k=3) -> str:
    rows = all_chunks()
    if not rows or not query.strip():
        return ""
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        corpus = [row["chunk_text"] for row in rows]
        matrix = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit_transform(corpus + [query])
        scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
        indexes = scores.argsort()[::-1][:top_k]
        selected = [rows[i]["chunk_text"] for i in indexes if scores[i] > 0.02]
        return "\n\n".join(selected)
    except ValueError:
        return ""
