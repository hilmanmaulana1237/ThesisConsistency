from __future__ import annotations

import json
import shutil
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from agents.thesis_agent import ask_thesis_assistant, ingest_document, run_consistency_audit
from config import get_settings
from core.report_generator import build_report_payload, generate_json_report, generate_markdown_report
from database.db import get_db, init_db
from database.repositories import ProjectRepository
from models.llm import (
    LLMConfigurationError,
    LLMRateLimitError,
    LLMServiceError,
    LLMStructuredOutputError,
    LLMTimeoutError,
)
from models.schemas import CANONICAL_SECTIONS


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    settings.ensure_directories()
    init_db()
    yield


app = FastAPI(
    title="Thesis Consistency Checker — Backend API",
    description="Autonomous NLP Agent for Internal Thesis Consistency Analysis",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ProjectCreateBody(BaseModel):
    title: str = Field(..., min_length=2, max_length=300)
    description: str = Field(default="", max_length=2000)


class SectionMappingBody(BaseModel):
    section_name: str


class RevisionStatusBody(BaseModel):
    status: str = Field(..., pattern="^(pending|in_progress|completed)$")


class AssistantChatBody(BaseModel):
    project_id: str
    document_id: str
    question: str = Field(..., min_length=2, max_length=1500)
    history: list[dict[str, str]] = Field(default_factory=list)


class DemoLoadBody(BaseModel):
    project_id: str
    demo_key: str = Field(default="inkonsisten_sentimen")


def _serialize_project(p: Any) -> dict[str, Any]:
    docs = []
    for d in getattr(p, "documents", []) or []:
        runs = getattr(d, "analysis_runs", []) or []
        latest_run = runs[0] if runs else None
        docs.append(
            {
                "id": d.id,
                "filename": d.filename,
                "file_type": d.file_type,
                "version": d.version,
                "page_count": d.page_count,
                "is_scanned": d.is_scanned,
                "uploaded_at": d.uploaded_at.isoformat(),
                "latest_analysis_id": latest_run.id if latest_run else None,
                "latest_analysis_status": latest_run.status if latest_run else None,
            }
        )
    return {
        "id": p.id,
        "title": p.title,
        "description": p.description,
        "created_at": p.created_at.isoformat(),
        "documents": docs,
    }


def _serialize_finding(f: Any) -> dict[str, Any]:
    return {
        "id": f.id,
        "analysis_id": f.analysis_id,
        "finding_id": f.finding_code,
        "finding_code": f.finding_code,
        "category": f.category,
        "status": f.status,
        "severity": f.severity,
        "title": f.title,
        "section_a": {
            "name": f.section_a,
            "location": f.location_a,
            "evidence": f.evidence_a,
        },
        "section_b": {
            "name": f.section_b,
            "location": f.location_b,
            "evidence": f.evidence_b,
        },
        "explanation": f.explanation,
        "recommendation": f.recommendation,
        "needs_user_confirmation": f.needs_user_confirmation,
        "created_at": f.created_at.isoformat(),
    }


def _map_llm_exception(exc: Exception) -> HTTPException:
    if isinstance(exc, LLMConfigurationError):
        return HTTPException(status_code=503, detail=str(exc))
    if isinstance(exc, LLMRateLimitError):
        return HTTPException(status_code=429, detail=str(exc))
    if isinstance(exc, LLMTimeoutError):
        return HTTPException(status_code=504, detail=str(exc))
    if isinstance(exc, LLMStructuredOutputError):
        return HTTPException(status_code=502, detail=str(exc))
    if isinstance(exc, LLMServiceError):
        return HTTPException(status_code=502, detail=str(exc))
    return HTTPException(status_code=500, detail=str(exc))


@app.get("/health")
def health() -> dict[str, Any]:
    settings = get_settings()
    return {
        "status": "ok",
        "model": settings.active_gemini_model,
        "embedding_model": settings.embedding_model,
        "api_key_configured": bool(settings.gemini_api_key.strip()),
    }


@app.get("/v1/dashboard")
def get_dashboard() -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        return repo.get_dashboard_summary()


@app.get("/v1/projects")
def list_projects() -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        projects = repo.list_projects()
        return {"projects": [_serialize_project(p) for p in projects]}


@app.post("/v1/projects")
def create_project(body: ProjectCreateBody) -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        proj = repo.create_project(title=body.title, description=body.description)
        return {"project": _serialize_project(proj)}


@app.delete("/v1/projects/{project_id}")
def delete_project(project_id: str) -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        ok = repo.delete_project(project_id)
        if not ok:
            raise HTTPException(status_code=404, detail="Proyek tidak ditemukan.")
        return {"deleted": True, "project_id": project_id}


@app.get("/v1/demos")
def list_demos() -> dict[str, Any]:
    settings = get_settings()
    catalog = [
        {
            "key": "inkonsisten_sentimen",
            "label": "Skripsi Inkonsisten (Sentimen vs Survei)",
            "filename": "skripsi_inkonsisten_sentimen.docx",
            "description": "Skripsi 5 bab dengan ketidaksesuaian tujuan (survei) vs metode (scraping Play Store).",
        },
        {
            "key": "konsisten_sentimen",
            "label": "Skripsi Konsisten (Sentimen E-Commerce)",
            "filename": "skripsi_konsisten_sentimen.docx",
            "description": "Skripsi 5 bab dengan keselarasan penuh antarbagian penelitian.",
        },
        {
            "key": "proposal_tanpa_bab4_5",
            "label": "Proposal Skripsi (Bab I–III)",
            "filename": "proposal_tanpa_bab4_5.docx",
            "description": "Dokumen belum memiliki Bab IV & V; pemeriksaan C08/C09 dilewati otomatis.",
        },
        {
            "key": "heading_nonstandar",
            "label": "Format Heading Non-Standar",
            "filename": "skripsi_heading_nonstandar.docx",
            "description": "Menggunakan format subbagian tanpa label BAB I/II/III baku.",
        },
    ]
    available = []
    for item in catalog:
        p = settings.demo_dir / item["filename"]
        if p.exists():
            available.append({**item, "available": True})
    return {"demos": available}


@app.post("/v1/documents/upload")
async def upload_document(
    project_id: str = Form(...),
    extract_profile: bool = Form(True),
    file: UploadFile = File(...),
) -> dict[str, Any]:
    settings = get_settings()
    filename = file.filename or "dokumen.docx"
    ext = Path(filename).suffix.lower()
    if ext not in (".pdf", ".docx"):
        raise HTTPException(
            status_code=400,
            detail="Format file tidak didukung. Unggah dokumen .pdf atau .docx.",
        )

    with get_db() as db:
        repo = ProjectRepository(db)
        if not repo.get_project(project_id):
            raise HTTPException(status_code=404, detail="Proyek tidak ditemukan.")

    safe_name = f"{uuid.uuid4().hex[:10]}_{Path(filename).name}"
    dest_path = settings.upload_dir / safe_name
    with dest_path.open("wb") as out:
        shutil.copyfileobj(file.file, out)

    try:
        result = ingest_document(
            project_id=project_id,
            file_path=dest_path,
            filename=Path(filename).name,
            extract_profile_now=extract_profile,
        )
        return result
    except Exception as exc:
        raise _map_llm_exception(exc) from exc


@app.post("/v1/documents/demo")
def load_demo_document(body: DemoLoadBody) -> dict[str, Any]:
    settings = get_settings()
    key_to_file = {
        "inkonsisten_sentimen": "skripsi_inkonsisten_sentimen.docx",
        "konsisten_sentimen": "skripsi_konsisten_sentimen.docx",
        "proposal_tanpa_bab4_5": "proposal_tanpa_bab4_5.docx",
        "heading_nonstandar": "skripsi_heading_nonstandar.docx",
    }
    filename = key_to_file.get(body.demo_key)
    if not filename:
        raise HTTPException(status_code=400, detail="Demo key tidak dikenal.")

    src_path = settings.demo_dir / filename
    if not src_path.exists():
        raise HTTPException(status_code=404, detail=f"File demo '{filename}' belum dibuat.")

    with get_db() as db:
        repo = ProjectRepository(db)
        if not repo.get_project(body.project_id):
            raise HTTPException(status_code=404, detail="Proyek tidak ditemukan.")

    dest_path = settings.upload_dir / f"{uuid.uuid4().hex[:8]}_{filename}"
    shutil.copy2(src_path, dest_path)

    try:
        return ingest_document(
            project_id=body.project_id,
            file_path=dest_path,
            filename=filename,
            extract_profile_now=True,
        )
    except Exception as exc:
        raise _map_llm_exception(exc) from exc


@app.get("/v1/documents/{document_id}")
def get_document_detail(document_id: str) -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        doc = repo.get_document(document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Dokumen tidak ditemukan.")

        return {
            "id": doc.id,
            "project_id": doc.project_id,
            "project_title": doc.project.title if doc.project else "",
            "filename": doc.filename,
            "file_type": doc.file_type,
            "version": doc.version,
            "page_count": doc.page_count,
            "is_scanned": doc.is_scanned,
            "parse_warning": doc.parse_warning,
            "uploaded_at": doc.uploaded_at.isoformat(),
            "research_profile": (
                json.loads(doc.research_profile_json) if doc.research_profile_json else None
            ),
            "sections": [
                {
                    "id": s.id,
                    "section_name": s.section_name,
                    "heading": s.heading,
                    "chapter": s.chapter,
                    "content": s.content,
                    "page_number": s.page_number,
                    "section_order": s.section_order,
                }
                for s in doc.sections
            ],
            "canonical_sections": list(CANONICAL_SECTIONS),
        }


@app.patch("/v1/sections/{section_id}")
def update_section_mapping(section_id: str, body: SectionMappingBody) -> dict[str, Any]:
    if body.section_name not in CANONICAL_SECTIONS:
        raise HTTPException(status_code=400, detail="Nama bagian kanonis tidak valid.")
    with get_db() as db:
        repo = ProjectRepository(db)
        sec = repo.update_section_mapping(section_id, body.section_name)
        if not sec:
            raise HTTPException(status_code=404, detail="Bagian dokumen tidak ditemukan.")
        return {
            "id": sec.id,
            "section_name": sec.section_name,
            "heading": sec.heading,
        }


@app.post("/v1/documents/{document_id}/analyze")
def analyze_document(document_id: str) -> dict[str, Any]:
    try:
        state = run_consistency_audit(document_id=document_id)
        if state.get("execution_status") in ("FAILED", "NEEDS_OCR"):
            raise HTTPException(
                status_code=422,
                detail=state.get("error_message") or "Dokumen tidak dapat dianalisis.",
            )
        return {
            "analysis_id": state.get("analysis_id"),
            "document_id": document_id,
            "execution_status": state.get("execution_status"),
            "findings": state.get("findings", []),
            "revision_tasks": state.get("revision_tasks", []),
            "step_logs": state.get("step_logs", []),
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise _map_llm_exception(exc) from exc


@app.get("/v1/reports/latest")
def get_latest_report(document_id: str | None = None) -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        run = repo.get_latest_analysis_run(document_id=document_id)
        if not run:
            return {"report": None}
        doc = run.document
        findings_list = [_serialize_finding(f) for f in run.findings]
        payload = build_report_payload(
            project_title=doc.project.title if doc and doc.project else "-",
            filename=doc.filename if doc else "-",
            version=doc.version if doc else 1,
            analysis_id=run.id,
            model_name=run.model_name,
            analyzed_at=run.completed_at or run.created_at,
            findings=findings_list,
        )
        return {"report": payload}


@app.get("/v1/reports/{analysis_id}")
def get_report(analysis_id: str) -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        run = repo.get_analysis_run(analysis_id)
        if not run:
            raise HTTPException(status_code=404, detail="Laporan analisis tidak ditemukan.")
        doc = run.document
        findings_list = [_serialize_finding(f) for f in run.findings]
        payload = build_report_payload(
            project_title=doc.project.title if doc and doc.project else "-",
            filename=doc.filename if doc else "-",
            version=doc.version if doc else 1,
            analysis_id=run.id,
            model_name=run.model_name,
            analyzed_at=run.completed_at or run.created_at,
            findings=findings_list,
        )
        return {"report": payload}


@app.get("/v1/reports/{analysis_id}/export")
def export_report(analysis_id: str, fmt: str = "markdown") -> PlainTextResponse:
    with get_db() as db:
        repo = ProjectRepository(db)
        run = repo.get_analysis_run(analysis_id)
        if not run:
            raise HTTPException(status_code=404, detail="Laporan analisis tidak ditemukan.")
        doc = run.document
        findings_list = [_serialize_finding(f) for f in run.findings]
        payload = build_report_payload(
            project_title=doc.project.title if doc and doc.project else "-",
            filename=doc.filename if doc else "-",
            version=doc.version if doc else 1,
            analysis_id=run.id,
            model_name=run.model_name,
            analyzed_at=run.completed_at or run.created_at,
            findings=findings_list,
        )

    if fmt.lower() == "json":
        content = generate_json_report(payload)
        return PlainTextResponse(
            content=content,
            media_type="application/json; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="thesis-consistency-{analysis_id[:8]}.json"'},
        )

    content = generate_markdown_report(payload)
    return PlainTextResponse(
        content=content,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="thesis-consistency-{analysis_id[:8]}.md"'},
    )


@app.get("/v1/revisions")
def list_revisions(project_id: str | None = None, analysis_id: str | None = None) -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        tasks = repo.list_revision_tasks(project_id=project_id, analysis_id=analysis_id)
        return {
            "tasks": [
                {
                    "id": t.id,
                    "finding_id": t.finding_id,
                    "finding_code": t.finding.finding_code if t.finding else "",
                    "finding_title": t.finding.title if t.finding else "",
                    "finding_severity": t.finding.severity if t.finding else "MEDIUM",
                    "task_title": t.task_title,
                    "task_description": t.task_description,
                    "status": t.status,
                    "created_at": t.created_at.isoformat(),
                    "updated_at": t.updated_at.isoformat(),
                }
                for t in tasks
            ]
        }


@app.patch("/v1/revisions/{task_id}")
def update_revision_status(task_id: str, body: RevisionStatusBody) -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        task = repo.update_revision_task_status(task_id, body.status)
        if not task:
            raise HTTPException(status_code=404, detail="Tugas revisi tidak ditemukan.")
        return {"id": task.id, "status": task.status, "updated_at": task.updated_at.isoformat()}


@app.delete("/v1/revisions/{task_id}")
def delete_revision_task(task_id: str) -> dict[str, Any]:
    with get_db() as db:
        repo = ProjectRepository(db)
        ok = repo.delete_revision_task(task_id)
        if not ok:
            raise HTTPException(status_code=404, detail="Tugas revisi tidak ditemukan.")
        return {"deleted": True, "task_id": task_id}


@app.post("/v1/assistant/chat")
def assistant_chat(body: AssistantChatBody) -> dict[str, Any]:
    try:
        resp = ask_thesis_assistant(
            project_id=body.project_id,
            document_id=body.document_id,
            question=body.question,
            history=body.history,
        )
        return resp.model_dump()
    except Exception as exc:
        raise _map_llm_exception(exc) from exc
