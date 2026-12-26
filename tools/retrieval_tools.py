from __future__ import annotations

from typing import Any

from database.db import get_db
from database.repositories import ProjectRepository
from vectorstore.chroma_store import get_chroma_store


def retrieve_section_evidence_tool(
    project_id: str,
    document_id: str,
    query: str,
    section_filter: str | None = None,
    top_k: int = 4,
) -> dict[str, Any]:
    """Tool: retrieve_section_evidence — mengambil kutipan relevan dari ChromaDB dan bagian SQLite."""
    store = get_chroma_store()
    chunks = store.query_evidence(
        project_id=project_id,
        document_id=document_id,
        query_text=query,
        section_filter=section_filter or None,
        top_k=max(1, min(top_k, 8)),
    )

    if not chunks:
        with get_db() as db:
            repo = ProjectRepository(db)
            doc = repo.get_document(document_id)
            if doc and doc.project_id == project_id:
                for sec in doc.sections:
                    if not section_filter or sec.section_name == section_filter:
                        chunks.append(
                            {
                                "text": sec.content[:900],
                                "chapter": sec.chapter or sec.heading,
                                "section": sec.section_name,
                                "heading": sec.heading,
                                "page_number": sec.page_number,
                                "chunk_index": sec.section_order,
                                "similarity": 0.0,
                            }
                        )
                        if len(chunks) >= top_k:
                            break

    return {
        "project_id": project_id,
        "document_id": document_id,
        "query": query,
        "section_filter": section_filter,
        "evidence_chunks": chunks,
    }
