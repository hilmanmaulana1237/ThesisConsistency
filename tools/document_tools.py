from __future__ import annotations

import json
from typing import Any

from core.document_parser import parse_document_file
from database.db import get_db
from database.repositories import ProjectRepository


def parse_thesis_document_tool(file_path: str) -> dict[str, Any]:
    """Tool: parse_thesis_document — membaca dokumen PDF/DOCX dan mendeteksi bab/bagian."""
    parsed = parse_document_file(file_path)
    return {
        "filename": parsed.filename,
        "file_type": parsed.file_type,
        "page_count": parsed.page_count,
        "is_scanned": parsed.is_scanned,
        "parse_warning": parsed.parse_warning,
        "section_count": len(parsed.sections),
        "sections": [
            {
                "section_name": s.section_name,
                "heading": s.heading,
                "chapter": s.chapter,
                "page_number": s.page_number,
                "preview": s.content[:240],
            }
            for s in parsed.sections
        ],
    }


def get_research_profile_tool(document_id: str) -> dict[str, Any]:
    """Tool: get_research_profile — mengambil struktur profil penelitian yang sudah diekstrak."""
    with get_db() as db:
        repo = ProjectRepository(db)
        doc = repo.get_document(document_id)
        if not doc:
            return {"error": f"Dokumen '{document_id}' tidak ditemukan."}
        if doc.research_profile_json:
            return {
                "document_id": document_id,
                "filename": doc.filename,
                "research_profile": json.loads(doc.research_profile_json),
            }
        return {
            "document_id": document_id,
            "filename": doc.filename,
            "research_profile": None,
            "message": "Profil penelitian belum diekstrak untuk dokumen ini.",
        }
