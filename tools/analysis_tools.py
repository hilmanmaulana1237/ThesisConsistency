from __future__ import annotations

import json
from typing import Any

from core.consistency_engine import CONSISTENCY_CHECK_SPECS, run_rule_based_check
from core.evidence_validator import validate_finding_evidence
from database.db import get_db
from database.repositories import ProjectRepository
from models.schemas import ConsistencyFinding, ParsedSection, ResearchProfile
from tools.retrieval_tools import retrieve_section_evidence_tool


def _compare_pair(
    project_id: str,
    document_id: str,
    check_id: str,
) -> dict[str, Any]:
    spec = next((s for s in CONSISTENCY_CHECK_SPECS if s.check_id == check_id), None)
    if not spec:
        return {"error": f"Kode pemeriksaan '{check_id}' tidak dikenal."}

    with get_db() as db:
        repo = ProjectRepository(db)
        doc = repo.get_document(document_id)
        if not doc or doc.project_id != project_id:
            return {"error": "Dokumen tidak ditemukan pada proyek tersebut."}
        profile = (
            ResearchProfile.model_validate(json.loads(doc.research_profile_json))
            if doc.research_profile_json
            else ResearchProfile()
        )
        sections = [
            ParsedSection(
                section_name=s.section_name,
                heading=s.heading,
                chapter=s.chapter,
                content=s.content,
                page_number=s.page_number,
                section_order=s.section_order,
            )
            for s in doc.sections
        ]

    ev_a = retrieve_section_evidence_tool(
        project_id=project_id,
        document_id=document_id,
        query=spec.section_a_label,
        section_filter=spec.section_a_key,
        top_k=3,
    )
    ev_b = retrieve_section_evidence_tool(
        project_id=project_id,
        document_id=document_id,
        query=spec.section_b_label,
        section_filter=spec.section_b_key,
        top_k=3,
    )

    text_a = "\n".join(c["text"] for c in ev_a["evidence_chunks"]) or "\n".join(
        s.content for s in sections if s.section_name == spec.section_a_key
    )
    text_b = "\n".join(c["text"] for c in ev_b["evidence_chunks"]) or "\n".join(
        s.content for s in sections if s.section_name == spec.section_b_key
    )
    hints = run_rule_based_check(spec, profile, text_a, text_b)
    return {
        "check_id": spec.check_id,
        "category": spec.category,
        "question": spec.question,
        "section_a": {"label": spec.section_a_label, "excerpts": ev_a["evidence_chunks"]},
        "section_b": {"label": spec.section_b_label, "excerpts": ev_b["evidence_chunks"]},
        "rule_hints": hints,
    }


def compare_title_scope(project_id: str, document_id: str) -> dict[str, Any]:
    """Tool: compare_title_scope — membandingkan judul dan batasan masalah (C01)."""
    return _compare_pair(project_id, document_id, "C01")


def compare_problem_objective(project_id: str, document_id: str) -> dict[str, Any]:
    """Tool: compare_problem_objective — memeriksa rumusan masalah dan tujuan (C03)."""
    return _compare_pair(project_id, document_id, "C03")


def compare_objective_method(project_id: str, document_id: str) -> dict[str, Any]:
    """Tool: compare_objective_method — memeriksa tujuan dan metodologi (C04)."""
    return _compare_pair(project_id, document_id, "C04")


def compare_method_analysis(project_id: str, document_id: str) -> dict[str, Any]:
    """Tool: compare_method_analysis — memeriksa teknik pengumpulan dan analisis data (C07)."""
    return _compare_pair(project_id, document_id, "C07")


def validate_finding_evidence_tool(
    document_id: str,
    finding_json: dict[str, Any],
) -> dict[str, Any]:
    """Tool: validate_finding_evidence — memastikan temuan memiliki kutipan bukti nyata."""
    finding = ConsistencyFinding.model_validate(finding_json)
    with get_db() as db:
        repo = ProjectRepository(db)
        doc = repo.get_document(document_id)
        if not doc:
            return {"error": f"Dokumen '{document_id}' tidak ditemukan."}
        full_text = "\n".join(s.content for s in doc.sections)

    validated, report = validate_finding_evidence(finding, full_text, full_text, full_text)
    return {
        "validated_finding": validated.model_dump(),
        "validation": report.model_dump(),
    }
