from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agents.graph import build_thesis_audit_graph
from agents.prompts import ASSISTANT_SYSTEM_INSTRUCTION
from config import get_settings
from core.document_parser import parse_document_file
from core.research_extractor import extract_research_profile
from database.db import get_db
from database.repositories import ProjectRepository
from models.llm import GeminiLLMService, get_llm_service
from models.schemas import AssistantChatResponse, AssistantCitation, ParsedSection
from tools.analysis_tools import (
    compare_method_analysis,
    compare_objective_method,
    compare_problem_objective,
    compare_title_scope,
)
from tools.document_tools import get_research_profile_tool
from tools.retrieval_tools import retrieve_section_evidence_tool
from tools.revision_tools import generate_consistency_report_tool
from vectorstore.chroma_store import ThesisChromaStore, get_chroma_store


def ingest_document(
    project_id: str,
    file_path: str | Path,
    filename: str | None = None,
    extract_profile_now: bool = True,
    llm_service: GeminiLLMService | None = None,
    chroma_store: ThesisChromaStore | None = None,
) -> dict[str, Any]:
    """Parse PDF/DOCX, persist sections in SQLite, index chunks in ChromaDB, and optionally extract profile."""
    path = Path(file_path)
    parsed = parse_document_file(path)
    store = chroma_store or get_chroma_store()

    with get_db() as db:
        repo = ProjectRepository(db)
        doc = repo.create_document(
            project_id=project_id,
            filename=filename or parsed.filename,
            file_type=parsed.file_type,
            file_path=str(path),
            page_count=parsed.page_count,
            is_scanned=parsed.is_scanned,
            parse_warning=parsed.parse_warning,
        )
        doc_id = doc.id
        doc_version = doc.version

        saved_sections = []
        if not parsed.is_scanned and parsed.sections:
            sections_dicts = [s.model_dump() for s in parsed.sections]
            db_secs = repo.replace_sections(doc_id, sections_dicts)
            saved_sections = [
                {
                    "id": s.id,
                    "section_name": s.section_name,
                    "heading": s.heading,
                    "chapter": s.chapter,
                    "content": s.content,
                    "page_number": s.page_number,
                    "section_order": s.section_order,
                }
                for s in db_secs
            ]

    if not parsed.is_scanned and parsed.sections:
        store.index_sections(project_id, doc_id, parsed.sections)

    profile_dict: dict[str, Any] | None = None
    profile_error: str | None = None
    if extract_profile_now and not parsed.is_scanned and parsed.sections:
        try:
            profile = extract_research_profile(parsed.sections, llm_service=llm_service)
            profile_dict = profile.model_dump()
            with get_db() as db:
                repo = ProjectRepository(db)
                repo.save_research_profile(doc_id, profile_dict)
        except Exception as exc:
            profile_error = str(exc)

    return {
        "document_id": doc_id,
        "project_id": project_id,
        "filename": filename or parsed.filename,
        "file_type": parsed.file_type,
        "version": doc_version,
        "page_count": parsed.page_count,
        "is_scanned": parsed.is_scanned,
        "parse_warning": parsed.parse_warning,
        "sections": saved_sections,
        "research_profile": profile_dict,
        "profile_error": profile_error,
    }


def run_consistency_audit(
    document_id: str,
    llm_service: GeminiLLMService | None = None,
    chroma_store: ThesisChromaStore | None = None,
) -> dict[str, Any]:
    """Execute the 12-node LangGraph autonomous consistency audit on an ingested document."""
    settings = get_settings()

    with get_db() as db:
        repo = ProjectRepository(db)
        doc = repo.get_document(document_id)
        if not doc:
            raise ValueError(f"Dokumen '{document_id}' tidak ditemukan.")
        if doc.is_scanned:
            raise ValueError(
                doc.parse_warning
                or "Dokumen PDF terdeteksi sebagai scan tanpa text layer dan memerlukan OCR."
            )

        project_id = doc.project_id
        file_path = doc.file_path
        sections_data = [
            ParsedSection(
                section_name=s.section_name,
                heading=s.heading,
                chapter=s.chapter,
                content=s.content,
                page_number=s.page_number,
                section_order=s.section_order,
            ).model_dump()
            for s in doc.sections
        ]
        full_text = "\n\n".join(s.content for s in doc.sections)
        existing_profile = (
            json.loads(doc.research_profile_json) if doc.research_profile_json else None
        )
        run = repo.create_analysis_run(
            document_id=document_id,
            model_name=settings.active_gemini_model,
            status="RUNNING",
        )
        analysis_id = run.id

    graph = build_thesis_audit_graph(llm_service=llm_service, chroma_store=chroma_store)
    initial_state = {
        "project_id": project_id,
        "document_id": document_id,
        "analysis_id": analysis_id,
        "file_path": file_path,
        "document_text": full_text,
        "document_sections": sections_data,
        "research_profile": existing_profile or {},
        "step_logs": [],
    }

    try:
        final_state = graph.invoke(initial_state)
        if final_state.get("execution_status") in ("FAILED", "NEEDS_OCR"):
            with get_db() as db:
                repo = ProjectRepository(db)
                repo.complete_analysis_run(
                    analysis_id,
                    status="FAILED",
                    error_message=final_state.get("error_message") or "Analisis dihentikan.",
                )
        return dict(final_state)
    except Exception as exc:
        with get_db() as db:
            repo = ProjectRepository(db)
            repo.complete_analysis_run(analysis_id, status="FAILED", error_message=str(exc))
        raise


def ask_thesis_assistant(
    project_id: str,
    document_id: str,
    question: str,
    history: list[dict[str, str]] | None = None,
    llm_service: GeminiLLMService | None = None,
) -> AssistantChatResponse:
    """Document-aware AI assistant backed by Gemini Function Calling, ChromaDB, and SQLite."""
    llm = llm_service or get_llm_service()
    latest_analysis_id = ""
    doc_filename = ""

    with get_db() as db:
        repo = ProjectRepository(db)
        doc = repo.get_document(document_id)
        if not doc or doc.project_id != project_id:
            return AssistantChatResponse(
                answer="Dokumen skripsi yang dipilih tidak ditemukan pada proyek ini.",
                insufficient_info=True,
            )
        doc_filename = doc.filename
        latest_run = repo.get_latest_analysis_run(document_id=document_id)
        if latest_run:
            latest_analysis_id = latest_run.id

    collected_citations: list[AssistantCitation] = []

    def _retrieve_wrapper(query: str, section_filter: str = "") -> dict[str, Any]:
        res = retrieve_section_evidence_tool(
            project_id=project_id,
            document_id=document_id,
            query=query,
            section_filter=section_filter or None,
            top_k=4,
        )
        for c in res.get("evidence_chunks", []):
            collected_citations.append(
                AssistantCitation(
                    chapter=str(c.get("chapter", "")),
                    section=str(c.get("section", "")),
                    page_number=c.get("page_number"),
                    quote=str(c.get("text", ""))[:260],
                )
            )
        return res

    def _profile_wrapper() -> dict[str, Any]:
        return get_research_profile_tool(document_id=document_id)

    def _report_wrapper() -> dict[str, Any]:
        if not latest_analysis_id:
            return {"message": "Belum ada hasil audit konsistensi untuk dokumen ini."}
        return generate_consistency_report_tool(analysis_id=latest_analysis_id)

    def _compare_wrapper(check_type: str) -> dict[str, Any]:
        mapping = {
            "title_scope": compare_title_scope,
            "problem_objective": compare_problem_objective,
            "objective_method": compare_objective_method,
            "method_analysis": compare_method_analysis,
        }
        fn = mapping.get(check_type)
        if not fn:
            return {"error": f"Jenis perbandingan '{check_type}' tidak dikenal."}
        return fn(project_id=project_id, document_id=document_id)

    tool_declarations = [
        {
            "name": "get_research_profile",
            "description": "Mengambil profil struktur penelitian (judul, rumusan masalah, tujuan, metodologi, dll) dari dokumen skripsi aktif.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
        {
            "name": "retrieve_section_evidence",
            "description": "Mencari kutipan teks relevan dari dokumen skripsi menggunakan semantic search ChromaDB.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Kata kunci atau pertanyaan pencarian dalam Bahasa Indonesia."},
                    "section_filter": {
                        "type": "string",
                        "description": "Opsional filter bagian: latar_belakang, rumusan_masalah, tujuan_penelitian, batasan_masalah, metodologi, hasil_penelitian, kesimpulan.",
                    },
                },
                "required": ["query"],
            },
        },
        {
            "name": "get_consistency_report",
            "description": "Mengambil hasil temuan audit konsistensi terbaru, status, bukti, dan rekomendasi revisi.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
        {
            "name": "compare_sections",
            "description": "Membandingkan pasangan bagian penelitian menggunakan engine konsistensi.",
            "parameters": {
                "type": "object",
                "properties": {
                    "check_type": {
                        "type": "string",
                        "enum": ["title_scope", "problem_objective", "objective_method", "method_analysis"],
                    }
                },
                "required": ["check_type"],
            },
        },
    ]

    tool_registry = {
        "get_research_profile": _profile_wrapper,
        "retrieve_section_evidence": _retrieve_wrapper,
        "get_consistency_report": _report_wrapper,
        "compare_sections": _compare_wrapper,
    }

    history_block = ""
    if history:
        turns = [f"{h.get('role', 'user').upper()}: {h.get('content', '')}" for h in history[-6:]]
        history_block = "Riwayat Percakapan:\n" + "\n".join(turns) + "\n\n"

    prompt = (
        f"Dokumen Skripsi Aktif: {doc_filename} (ID: {document_id})\n"
        f"{history_block}"
        f"Pertanyaan Mahasiswa: {question}\n\n"
        "Gunakan tools yang tersedia untuk mengambil data nyata sebelum menjawab."
    )

    answer_text, used_tools = llm.run_with_tools(
        user_prompt=prompt,
        tool_declarations=tool_declarations,
        tool_registry=tool_registry,
        system_instruction=ASSISTANT_SYSTEM_INSTRUCTION,
    )

    # Deduplicate citations by (chapter, section, page_number)
    seen = set()
    unique_citations: list[AssistantCitation] = []
    for c in collected_citations:
        key = (c.chapter, c.section, c.page_number)
        if key not in seen:
            seen.add(key)
            unique_citations.append(c)

    return AssistantChatResponse(
        answer=answer_text or "Maaf, informasi tersebut tidak ditemukan pada dokumen aktif.",
        citations=unique_citations[:4],
        used_tools=used_tools,
        insufficient_info=not bool(answer_text),
    )
