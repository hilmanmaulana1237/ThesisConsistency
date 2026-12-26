from __future__ import annotations

import json
from typing import Any

from langgraph.graph import END, START, StateGraph

from agents.prompts import CONSISTENCY_SYSTEM_INSTRUCTION, REVISION_PLANNER_SYSTEM_INSTRUCTION
from agents.state import ThesisAgentState
from config import get_settings
from core.consistency_engine import (
    build_analysis_plan,
    run_rule_based_check,
)
from core.document_parser import parse_document_file
from core.evidence_validator import validate_finding_evidence
from core.research_extractor import extract_research_profile
from database.db import get_db
from database.repositories import ProjectRepository
from models.llm import GeminiLLMService, get_llm_service
from models.schemas import (
    BatchRevisionPlan,
    ConsistencyCheckSpec,
    ConsistencyFinding,
    ConsistencyFindingList,
    ParsedSection,
    ResearchProfile,
)
from vectorstore.chroma_store import ThesisChromaStore, get_chroma_store


def _append_log(state: ThesisAgentState, message: str) -> list[str]:
    logs = list(state.get("step_logs") or [])
    logs.append(message)
    return logs


def _to_parsed_sections(raw_sections: list[dict[str, Any]]) -> list[ParsedSection]:
    return [ParsedSection.model_validate(item) for item in raw_sections]


def build_thesis_audit_graph(
    llm_service: GeminiLLMService | None = None,
    chroma_store: ThesisChromaStore | None = None,
):
    """Build the 12-node LangGraph workflow for autonomous thesis consistency analysis."""
    llm = llm_service or get_llm_service()
    store = chroma_store or get_chroma_store()
    settings = get_settings()

    def document_parser_node(state: ThesisAgentState) -> dict[str, Any]:
        # Use pre-loaded sections from DB if already parsed & possibly manually mapped
        existing_sections = state.get("document_sections") or []
        if existing_sections and state.get("document_text"):
            return {
                "execution_status": "PARSED",
                "step_logs": _append_log(state, "1. document_parser_node: Memuat teks dokumen yang sudah diparsing."),
            }

        file_path = state.get("file_path", "")
        if not file_path:
            return {
                "execution_status": "FAILED",
                "error_message": "Path dokumen tidak tersedia untuk diparsing.",
                "step_logs": _append_log(state, "1. document_parser_node: Gagal — file_path kosong."),
            }

        parsed = parse_document_file(file_path)
        if parsed.is_scanned:
            return {
                "is_scanned": True,
                "parse_warning": parsed.parse_warning,
                "document_text": "",
                "document_sections": [],
                "execution_status": "NEEDS_OCR",
                "error_message": parsed.parse_warning,
                "step_logs": _append_log(state, "1. document_parser_node: PDF scan tanpa text layer terdeteksi."),
            }

        return {
            "is_scanned": False,
            "parse_warning": parsed.parse_warning,
            "document_text": parsed.full_text,
            "document_sections": [s.model_dump() for s in parsed.sections],
            "execution_status": "PARSED",
            "step_logs": _append_log(
                state,
                f"1. document_parser_node: Berhasil mengekstrak {len(parsed.sections)} bagian dokumen.",
            ),
        }

    def section_detection_node(state: ThesisAgentState) -> dict[str, Any]:
        sections = _to_parsed_sections(state.get("document_sections") or [])
        project_id = state.get("project_id", "")
        document_id = state.get("document_id", "")
        indexed_count = 0
        if project_id and document_id and sections:
            indexed_count = store.index_sections(project_id, document_id, sections)
        return {
            "step_logs": _append_log(
                state,
                f"2. section_detection_node: {len(sections)} bagian teridentifikasi dan {indexed_count} chunk diindeks ke ChromaDB.",
            ),
        }

    def research_profile_extraction_node(state: ThesisAgentState) -> dict[str, Any]:
        existing_profile = state.get("research_profile")
        if existing_profile and any(bool(v) for v in existing_profile.values()):
            return {
                "step_logs": _append_log(
                    state,
                    "3. research_profile_extraction_node: Menggunakan profil penelitian yang tersimpan.",
                ),
            }

        sections = _to_parsed_sections(state.get("document_sections") or [])
        profile = extract_research_profile(sections, llm_service=llm)
        return {
            "research_profile": profile.model_dump(),
            "step_logs": _append_log(
                state,
                "3. research_profile_extraction_node: Profil penelitian diekstrak ke JSON terstruktur via Gemini.",
            ),
        }

    def profile_validation_node(state: ThesisAgentState) -> dict[str, Any]:
        profile = ResearchProfile.model_validate(state.get("research_profile") or {})
        has_core = bool(
            profile.research_title
            or profile.research_questions
            or profile.research_objectives
            or profile.research_method
        )
        return {
            "profile_complete": has_core,
            "step_logs": _append_log(
                state,
                f"4. profile_validation_node: Validasi profil selesai (inti tersedia={has_core}).",
            ),
        }

    def analysis_planner_node(state: ThesisAgentState) -> dict[str, Any]:
        sections = _to_parsed_sections(state.get("document_sections") or [])
        profile = ResearchProfile.model_validate(state.get("research_profile") or {})
        runnable_specs, skipped = build_analysis_plan(sections, profile)
        return {
            "analysis_plan": [s.model_dump() for s in runnable_specs],
            "skipped_findings": [f.model_dump() for f in skipped],
            "step_logs": _append_log(
                state,
                f"5. analysis_planner_node: Merencanakan {len(runnable_specs)} pemeriksaan aktif dan {len(skipped)} pemeriksaan kurang bukti.",
            ),
        }

    def evidence_retrieval_node(state: ThesisAgentState) -> dict[str, Any]:
        project_id = state.get("project_id", "")
        document_id = state.get("document_id", "")
        sections = _to_parsed_sections(state.get("document_sections") or [])
        plan = [ConsistencyCheckSpec.model_validate(item) for item in (state.get("analysis_plan") or [])]

        retrieved: dict[str, dict[str, Any]] = {}
        for spec in plan:
            chunks_a = store.query_evidence(
                project_id=project_id,
                document_id=document_id,
                query_text=f"{spec.section_a_label} {spec.question}",
                section_filter=spec.section_a_key,
                top_k=3,
            )
            if not chunks_a:
                chunks_a = [
                    {
                        "text": s.content[:1200],
                        "chapter": s.chapter or s.heading,
                        "section": s.section_name,
                        "heading": s.heading,
                        "page_number": s.page_number,
                        "similarity": 0.0,
                    }
                    for s in sections
                    if s.section_name == spec.section_a_key
                ][:2]

            chunks_b = store.query_evidence(
                project_id=project_id,
                document_id=document_id,
                query_text=f"{spec.section_b_label} {spec.question}",
                section_filter=spec.section_b_key,
                top_k=3,
            )
            if not chunks_b:
                fallback_key = "metodologi" if spec.section_b_key in ("instrumen_penelitian", "analisis_data") else spec.section_b_key
                chunks_b = [
                    {
                        "text": s.content[:1200],
                        "chapter": s.chapter or s.heading,
                        "section": s.section_name,
                        "heading": s.heading,
                        "page_number": s.page_number,
                        "similarity": 0.0,
                    }
                    for s in sections
                    if s.section_name in (spec.section_b_key, fallback_key)
                ][:2]

            retrieved[spec.check_id] = {
                "section_a_chunks": chunks_a,
                "section_b_chunks": chunks_b,
            }

        return {
            "retrieved_evidence": retrieved,
            "step_logs": _append_log(
                state,
                f"6. evidence_retrieval_node: Mengambil bukti relevan dari ChromaDB untuk {len(plan)} pasangan bagian.",
            ),
        }

    def rule_based_checker_node(state: ThesisAgentState) -> dict[str, Any]:
        plan = [ConsistencyCheckSpec.model_validate(item) for item in (state.get("analysis_plan") or [])]
        profile = ResearchProfile.model_validate(state.get("research_profile") or {})
        retrieved = state.get("retrieved_evidence") or {}

        hints_map: dict[str, list[str]] = {}
        for spec in plan:
            ev = retrieved.get(spec.check_id, {})
            text_a = "\n".join(c.get("text", "") for c in ev.get("section_a_chunks", []))
            text_b = "\n".join(c.get("text", "") for c in ev.get("section_b_chunks", []))
            hints_map[spec.check_id] = run_rule_based_check(spec, profile, text_a, text_b)

        return {
            "rule_hints": hints_map,
            "step_logs": _append_log(
                state,
                f"7. rule_based_checker_node: Validasi aturan deterministik selesai untuk {len(plan)} pemeriksaan.",
            ),
        }

    def llm_consistency_analyzer_node(state: ThesisAgentState) -> dict[str, Any]:
        plan = [ConsistencyCheckSpec.model_validate(item) for item in (state.get("analysis_plan") or [])]
        profile = ResearchProfile.model_validate(state.get("research_profile") or {})
        retrieved = state.get("retrieved_evidence") or {}
        hints_map = state.get("rule_hints") or {}

        def format_chunks(items: list[dict[str, Any]]) -> str:
            if not items:
                return "(Tidak ada potongan teks ditemukan)"
            lines = []
            for idx, c in enumerate(items, start=1):
                page_str = f"Hal. {c['page_number']}" if c.get("page_number") else "DOCX/Tanpa Halaman"
                lines.append(
                    f"[{idx}] {c.get('chapter', '')} | {c.get('heading', '')} ({page_str}):\n\"{c.get('text', '')}\""
                )
            return "\n\n".join(lines)

        raw_results: list[dict[str, Any]] = []
        # Process checks in batches of up to 5 to minimize RPM quota usage while keeping context crisp
        batch_size = 5
        for start_idx in range(0, len(plan), batch_size):
            batch_specs = plan[start_idx : start_idx + batch_size]
            check_blocks: list[str] = []
            for spec in batch_specs:
                ev = retrieved.get(spec.check_id, {})
                chunks_a = ev.get("section_a_chunks", [])
                chunks_b = ev.get("section_b_chunks", [])
                hints = hints_map.get(spec.check_id, [])
                check_blocks.append(
                    f"--- PEMERIKSAAN {spec.check_id} ({spec.category}) ---\n"
                    f"Pertanyaan Audit: {spec.question}\n"
                    f"Petunjuk Rule-Based: {'; '.join(hints)}\n"
                    f"BUKTI BAGIAN A ({spec.section_a_label}):\n{format_chunks(chunks_a)}\n\n"
                    f"BUKTI BAGIAN B ({spec.section_b_label}):\n{format_chunks(chunks_b)}"
                )

            expected_ids = ", ".join(f"{s.check_id}-001 ({s.category})" for s in batch_specs)
            prompt = (
                f"Ringkasan Profil Penelitian Terkait:\n"
                f"- Judul: {profile.research_title}\n"
                f"- Rumusan Masalah: {profile.research_questions}\n"
                f"- Tujuan Penelitian: {profile.research_objectives}\n"
                f"- Batasan Masalah: {profile.research_boundaries}\n"
                f"- Metode Penelitian: {profile.research_method}\n"
                f"- Pengumpulan Data: {profile.data_collection_techniques}\n"
                f"- Analisis Data: {profile.data_analysis_techniques}\n\n"
                + "\n\n".join(check_blocks)
                + "\n\nInstruksi Output:\n"
                f"Kembalikan JSON object berisi array `findings` untuk TEPAT setiap pemeriksaan berikut: {expected_ids}.\n"
                "- Setiap item wajib menggunakan finding_id `<CHECK_ID>-001` dan category persis seperti di atas.\n"
                "- Isi section_a.evidence dan section_b.evidence dengan kutipan PERSIS (verbatim) dari teks bukti.\n"
                "- Status harus salah satu dari: CONSISTENT, NEEDS_REVIEW, INCONSISTENT, INSUFFICIENT_EVIDENCE.\n"
                "- Severity harus salah satu dari: HIGH, MEDIUM, LOW.\n"
            )

            batch_res = llm.generate_structured(
                prompt=prompt,
                response_schema=ConsistencyFindingList,
                system_instruction=CONSISTENCY_SYSTEM_INSTRUCTION,
                temperature=0.1,
            )

            spec_by_id = {s.check_id: s for s in batch_specs}
            for item in batch_res.findings:
                cid = item.finding_id.split("-")[0].strip().upper()
                spec = spec_by_id.get(cid)
                if spec:
                    item = item.model_copy(
                        update={
                            "finding_id": f"{spec.check_id}-001",
                            "category": spec.category,
                        }
                    )
                raw_results.append(item.model_dump())

        return {
            "consistency_results": raw_results,
            "step_logs": _append_log(
                state,
                f"8. llm_consistency_analyzer_node: Gemini menganalisis {len(raw_results)} pasangan konsistensi.",
            ),
        }

    def evidence_validation_node(state: ThesisAgentState) -> dict[str, Any]:
        raw_results = state.get("consistency_results") or []
        retrieved = state.get("retrieved_evidence") or {}
        full_doc_text = state.get("document_text") or ""

        validated_list: list[dict[str, Any]] = []
        downgraded = 0
        for item in raw_results:
            finding = ConsistencyFinding.model_validate(item)
            check_id = finding.finding_id.split("-")[0]
            ev = retrieved.get(check_id, {})
            sec_a_text = "\n".join(c.get("text", "") for c in ev.get("section_a_chunks", []))
            sec_b_text = "\n".join(c.get("text", "") for c in ev.get("section_b_chunks", []))

            validated, val_res = validate_finding_evidence(
                finding=finding,
                section_a_corpus=sec_a_text,
                section_b_corpus=sec_b_text,
                full_document_corpus=full_doc_text,
            )
            if not val_res.is_valid:
                downgraded += 1
            validated_list.append(validated.model_dump())

        return {
            "consistency_results": validated_list,
            "step_logs": _append_log(
                state,
                f"9. evidence_validation_node: Validasi bukti selesai ({downgraded} temuan diturunkan ke INSUFFICIENT_EVIDENCE karena bukti kurang).",
            ),
        }

    def finding_generator_node(state: ThesisAgentState) -> dict[str, Any]:
        validated = list(state.get("consistency_results") or [])
        skipped = list(state.get("skipped_findings") or [])
        combined = validated + skipped
        combined.sort(key=lambda x: str(x.get("finding_id", "")))
        return {
            "findings": combined,
            "step_logs": _append_log(
                state,
                f"10. finding_generator_node: Menyusun {len(combined)} temuan terstruktur total.",
            ),
        }

    def revision_planner_node(state: ThesisAgentState) -> dict[str, Any]:
        findings = state.get("findings") or []
        actionable = [
            f for f in findings if f.get("status") in ("INCONSISTENT", "NEEDS_REVIEW")
        ]
        tasks_out: list[dict[str, Any]] = []

        if actionable:
            prompt_lines = [
                (
                    f"- finding_id: {f.get('finding_id')} ({f.get('status')} | {f.get('severity')})\n"
                    f"  Judul: {f.get('title')}\n"
                    f"  Alasan: {f.get('explanation')}\n"
                    f"  Rekomendasi: {f.get('recommendation')}"
                )
                for f in actionable
            ]
            prompt = (
                "Buat daftar pekerjaan revisi (2-3 tugas per finding_id) untuk seluruh temuan berikut:\n\n"
                + "\n\n".join(prompt_lines)
            )
            batch_plan = llm.generate_structured(
                prompt=prompt,
                response_schema=BatchRevisionPlan,
                system_instruction=REVISION_PLANNER_SYSTEM_INSTRUCTION,
                temperature=0.1,
            )
            for group in batch_plan.groups:
                for draft in group.tasks[:4]:
                    tasks_out.append(
                        {
                            "finding_code": group.finding_id,
                            "task_title": draft.task_title,
                            "task_description": draft.task_description,
                            "status": "pending",
                        }
                    )

        return {
            "revision_tasks": tasks_out,
            "step_logs": _append_log(
                state,
                f"11. revision_planner_node: Membuat {len(tasks_out)} tugas revisi dari {len(actionable)} temuan bermasalah.",
            ),
        }

    def persistence_node(state: ThesisAgentState) -> dict[str, Any]:
        document_id = state.get("document_id", "")
        analysis_id = state.get("analysis_id", "")
        findings = state.get("findings") or []
        tasks = state.get("revision_tasks") or []
        profile = state.get("research_profile") or {}

        with get_db() as db:
            repo = ProjectRepository(db)
            if document_id and profile:
                repo.save_research_profile(document_id, profile)
            if not analysis_id and document_id:
                run = repo.create_analysis_run(
                    document_id=document_id,
                    model_name=settings.active_gemini_model,
                    status="RUNNING",
                )
                analysis_id = run.id

            if analysis_id:
                saved_findings = repo.save_findings(analysis_id, findings)
                code_to_db_id = {f.finding_code: f.id for f in saved_findings}
                for t in tasks:
                    db_finding_id = code_to_db_id.get(str(t.get("finding_code", "")))
                    if db_finding_id:
                        repo.create_revision_task(
                            finding_id=db_finding_id,
                            task_title=str(t.get("task_title", "")),
                            task_description=str(t.get("task_description", "")),
                            status=str(t.get("status", "pending")),
                        )
                repo.complete_analysis_run(analysis_id, status="COMPLETED")

        return {
            "analysis_id": analysis_id,
            "execution_status": "COMPLETED",
            "step_logs": _append_log(
                state,
                "12. persistence_node: Seluruh profil, temuan, dan daftar revisi berhasil disimpan ke SQLite.",
            ),
        }

    def route_after_parse(state: ThesisAgentState) -> str:
        if state.get("is_scanned") or state.get("execution_status") == "FAILED":
            return "end_early"
        return "continue"

    def route_after_plan(state: ThesisAgentState) -> str:
        if not state.get("analysis_plan"):
            return "skip_llm"
        return "run_checks"

    graph = StateGraph(ThesisAgentState)
    graph.add_node("document_parser_node", document_parser_node)
    graph.add_node("section_detection_node", section_detection_node)
    graph.add_node("research_profile_extraction_node", research_profile_extraction_node)
    graph.add_node("profile_validation_node", profile_validation_node)
    graph.add_node("analysis_planner_node", analysis_planner_node)
    graph.add_node("evidence_retrieval_node", evidence_retrieval_node)
    graph.add_node("rule_based_checker_node", rule_based_checker_node)
    graph.add_node("llm_consistency_analyzer_node", llm_consistency_analyzer_node)
    graph.add_node("evidence_validation_node", evidence_validation_node)
    graph.add_node("finding_generator_node", finding_generator_node)
    graph.add_node("revision_planner_node", revision_planner_node)
    graph.add_node("persistence_node", persistence_node)

    graph.add_edge(START, "document_parser_node")
    graph.add_conditional_edges(
        "document_parser_node",
        route_after_parse,
        {
            "end_early": END,
            "continue": "section_detection_node",
        },
    )
    graph.add_edge("section_detection_node", "research_profile_extraction_node")
    graph.add_edge("research_profile_extraction_node", "profile_validation_node")
    graph.add_edge("profile_validation_node", "analysis_planner_node")
    graph.add_conditional_edges(
        "analysis_planner_node",
        route_after_plan,
        {
            "run_checks": "evidence_retrieval_node",
            "skip_llm": "finding_generator_node",
        },
    )
    graph.add_edge("evidence_retrieval_node", "rule_based_checker_node")
    graph.add_edge("rule_based_checker_node", "llm_consistency_analyzer_node")
    graph.add_edge("llm_consistency_analyzer_node", "evidence_validation_node")
    graph.add_edge("evidence_validation_node", "finding_generator_node")
    graph.add_edge("finding_generator_node", "revision_planner_node")
    graph.add_edge("revision_planner_node", "persistence_node")
    graph.add_edge("persistence_node", END)

    return graph.compile()
