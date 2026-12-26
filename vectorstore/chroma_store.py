from __future__ import annotations

from functools import lru_cache
from typing import Any

import chromadb

from config import get_settings
from models.embedding import LocalEmbeddingService, get_embedding_service
from models.schemas import ParsedSection


def chunk_text(text: str, max_chars: int = 900, overlap: int = 150) -> list[str]:
    """Split section text into overlapping chunks without breaking short paragraphs."""
    cleaned = " ".join(text.split()).strip()
    if not cleaned:
        return []
    if len(cleaned) <= max_chars:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    length = len(cleaned)
    while start < length:
        end = min(length, start + max_chars)
        if end < length:
            boundary = cleaned.rfind(" ", start + max_chars // 2, end)
            if boundary > start:
                end = boundary
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= length:
            break
        start = max(end - overlap, start + 1)
    return chunks


class ThesisChromaStore:
    """ChromaDB vector store isolating thesis document chunks by project_id and document_id."""

    COLLECTION_NAME = "thesis_consistency_chunks"

    def __init__(
        self,
        persist_dir: str | None = None,
        embedding_service: LocalEmbeddingService | None = None,
    ) -> None:
        settings = get_settings()
        path = str(persist_dir or settings.chroma_persist_dir)
        self._client = chromadb.PersistentClient(path=path)
        self._collection = self._client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        self._embedder = embedding_service or get_embedding_service()

    def delete_document_chunks(self, project_id: str, document_id: str) -> None:
        self._collection.delete(
            where={
                "$and": [
                    {"project_id": {"$eq": project_id}},
                    {"document_id": {"$eq": document_id}},
                ]
            }
        )

    def index_sections(
        self,
        project_id: str,
        document_id: str,
        sections: list[ParsedSection],
    ) -> int:
        """Chunk sections and store embeddings + metadata in ChromaDB."""
        self.delete_document_chunks(project_id, document_id)

        ids: list[str] = []
        documents: list[str] = []
        metadatas: list[dict[str, Any]] = []
        chunk_counter = 0

        for sec in sections:
            pieces = chunk_text(sec.content)
            for piece in pieces:
                chunk_id = f"{document_id}:c{chunk_counter:04d}"
                ids.append(chunk_id)
                documents.append(piece)
                metadatas.append(
                    {
                        "project_id": project_id,
                        "document_id": document_id,
                        "chapter": sec.chapter or sec.heading,
                        "section": sec.section_name,
                        "heading": sec.heading,
                        "page_number": sec.page_number if sec.page_number is not None else -1,
                        "chunk_index": chunk_counter,
                    }
                )
                chunk_counter += 1

        if not documents:
            return 0

        embeddings = self._embedder.embed_texts(documents)
        self._collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(documents)

    def query_evidence(
        self,
        project_id: str,
        document_id: str,
        query_text: str,
        section_filter: str | None = None,
        top_k: int = 4,
    ) -> list[dict[str, Any]]:
        """Retrieve semantically relevant chunks strictly scoped to a single project and document."""
        if not query_text.strip():
            return []

        conditions: list[dict[str, Any]] = [
            {"project_id": {"$eq": project_id}},
            {"document_id": {"$eq": document_id}},
        ]
        if section_filter:
            conditions.append({"section": {"$eq": section_filter}})

        where_clause: dict[str, Any] = {"$and": conditions}
        query_embedding = self._embedder.embed_query(query_text)

        result = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_clause,
            include=["documents", "metadatas", "distances"],
        )

        docs = (result.get("documents") or [[]])[0]
        metas = (result.get("metadatas") or [[]])[0]
        dists = (result.get("distances") or [[]])[0]

        items: list[dict[str, Any]] = []
        for doc_text, meta, dist in zip(docs, metas, dists):
            page_raw = meta.get("page_number", -1)
            page_num = int(page_raw) if isinstance(page_raw, int) and page_raw > 0 else None
            items.append(
                {
                    "text": doc_text,
                    "chapter": str(meta.get("chapter", "")),
                    "section": str(meta.get("section", "")),
                    "heading": str(meta.get("heading", "")),
                    "page_number": page_num,
                    "chunk_index": int(meta.get("chunk_index", 0)),
                    "similarity": round(max(0.0, 1.0 - float(dist)), 4),
                }
            )
        return items


@lru_cache(maxsize=1)
def get_chroma_store() -> ThesisChromaStore:
    return ThesisChromaStore()
