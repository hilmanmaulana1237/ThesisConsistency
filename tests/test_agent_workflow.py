from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agents.graph import build_thesis_audit_graph
from core.document_parser import parse_docx_file
from database.db import get_db, init_db
from database.repositories import ProjectRepository
from models.schemas import (
    BatchRevisionPlan,
    ConsistencyFinding,
    ConsistencyFindingList,
    ResearchProfile,
)


class FakeChromaStore:
    def __init__(self) -> None:
        self.indexed: list[tuple[str, str, int]] = []

    def index_sections(self, project_id: str, document_id: str, sections: list[Any]) -> int:
        self.indexed.append((project_id, document_id, len(sections)))
        return len(sections)

    def query_evidence(
        self,
        project_id: str,
        document_id: str,
        query_text: str,
        section_filter: str | None = None,
        top_k: int = 4,
    ) -> list[dict[str, Any]]:
        return []


class FakeLLMService:
    def generate_structured(self, prompt: str, response_schema: type[Any], **_kwargs: Any) -> Any:
        if response_schema is ResearchProfile:
            return ResearchProfile(
                research_title="Analisis Sentimen Pengguna Aplikasi E-Commerce Menggunakan Algoritma Naive Bayes",
                background="Opini pengguna sangat banyak di ulasan digital.",
                research_questions=[
                    "Bagaimana sentimen pengguna terhadap layanan aplikasi e-commerce?",
                    "Bagaimana tingkat akurasi algoritma Naive Bayes?",
                ],
                research_objectives=[
                    "Mengukur tingkat kepuasan pengguna melalui survei kuesioner langsung.",
                    "Mengevaluasi performa algoritma Naive Bayes.",
                ],
                research_boundaries=["Ulasan aplikasi e-commerce X di Google Play Store."],
                research_method="Mengumpulkan review pengguna dari Google Play Store dengan web scraping.",
                data_collection_techniques=["Scraping 5.000 ulasan Google Play Store"],
                data_analysis_techniques=["TF-IDF dan Naive Bayes"],
                research_results=["Model Naive Bayes memperoleh akurasi 86,4%."],
                conclusions=["Algoritma Naive Bayes berhasil mencapai akurasi 86,4%."],
            )

        if response_schema is ConsistencyFindingList:
            findings = []
            for cid in ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09"]:
                if cid in prompt:
                    is_c04 = cid == "C04"
                    findings.append(
                        ConsistencyFinding(
                            finding_id=f"{cid}-001",
                            category="OBJECTIVE_METHODOLOGY_ALIGNMENT" if is_c04 else "CHECK",
                            status="INCONSISTENT" if is_c04 else "CONSISTENT",
                            severity="HIGH" if is_c04 else "LOW",
                            title="Ketidaksesuaian tujuan survei dan metode scraping" if is_c04 else "Bagian selaras",
                            section_a={
                                "name": "Tujuan Penelitian",
                                "location": "Bab I",
                                "evidence": "Mengukur tingkat kepuasan pengguna melalui survei kuesioner langsung kepada responden.",
                            },
                            section_b={
                                "name": "Metode Penelitian",
                                "location": "Bab III",
                                "evidence": "mengumpulkan review pengguna dari Google Play Store secara otomatis menggunakan teknik web scraping.",
                            },
                            explanation="Tujuan menyebut survei sedangkan metode mengambil ulasan Play Store.",
                            recommendation="Selaraskan rumusan tujuan atau tambahkan instrumen survei.",
                            needs_user_confirmation=is_c04,
                        )
                    )
            return ConsistencyFindingList(findings=findings)

        if response_schema is BatchRevisionPlan:
            return BatchRevisionPlan(
                groups=[
                    {
                        "finding_id": "C04-001",
                        "tasks": [
                            {
                                "task_title": "Review tujuan penelitian Bab I",
                                "task_description": "Sesuaikan kalimat pengukuran kepuasan melalui survei agar selaras dengan metode scraping.",
                            },
                            {
                                "task_title": "Jalankan audit ulang setelah revisi",
                                "task_description": "Unggah versi revisi dan verifikasi temuan C04.",
                            },
                        ],
                    }
                ]
            )

        raise AssertionError(f"Unexpected schema: {response_schema}")


def test_langgraph_workflow_and_sqlite_persistence() -> None:
    init_db()
    docx_path = Path("data/demo/skripsi_inkonsisten_sentimen.docx")
    parsed = parse_docx_file(docx_path)

    with get_db() as db:
        repo = ProjectRepository(db)
        project = repo.create_project("Uji Workflow LangGraph", "Automated integration test")
        doc = repo.create_document(
            project_id=project.id,
            filename=parsed.filename,
            file_type=parsed.file_type,
            file_path=str(docx_path),
        )
        repo.replace_sections(doc.id, [s.model_dump() for s in parsed.sections])
        project_id = project.id
        document_id = doc.id

    graph = build_thesis_audit_graph(
        llm_service=FakeLLMService(),  # type: ignore[arg-type]
        chroma_store=FakeChromaStore(),  # type: ignore[arg-type]
    )
    final_state = graph.invoke(
        {
            "project_id": project_id,
            "document_id": document_id,
            "file_path": str(docx_path),
            "document_text": parsed.full_text,
            "document_sections": [s.model_dump() for s in parsed.sections],
            "step_logs": [],
        }
    )

    assert final_state["execution_status"] == "COMPLETED"
    assert len(final_state["step_logs"]) >= 10
    assert any(f["finding_id"].startswith("C04") and f["status"] == "INCONSISTENT" for f in final_state["findings"])
    assert len(final_state["revision_tasks"]) >= 2

    with get_db() as db:
        repo = ProjectRepository(db)
        persisted_doc = repo.get_document(document_id)
        assert persisted_doc is not None
        assert persisted_doc.research_profile_json is not None
        profile_data = json.loads(persisted_doc.research_profile_json)
        assert "Naive Bayes" in (profile_data.get("research_title") or "")

        run = repo.get_latest_analysis_run(document_id=document_id)
        assert run is not None
        assert run.status == "COMPLETED"
        assert len(run.findings) == len(final_state["findings"])

        tasks = repo.list_revision_tasks(project_id=project_id)
        assert len(tasks) >= 2
        repo.delete_project(project_id)
