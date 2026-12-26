from __future__ import annotations

from typing import Any

from core.report_generator import build_report_payload, generate_markdown_report
from database.db import get_db
from database.repositories import ProjectRepository


def create_revision_task_tool(
    finding_id: str,
    task_title: str,
    task_description: str = "",
) -> dict[str, Any]:
    """Tool: create_revision_task — membuat dan menyimpan pekerjaan revisi dari suatu temuan."""
    with get_db() as db:
        repo = ProjectRepository(db)
        task = repo.create_revision_task(
            finding_id=finding_id,
            task_title=task_title,
            task_description=task_description,
            status="pending",
        )
        return {
            "task_id": task.id,
            "finding_id": task.finding_id,
            "task_title": task.task_title,
            "status": task.status,
        }


def generate_consistency_report_tool(analysis_id: str) -> dict[str, Any]:
    """Tool: generate_consistency_report — menyusun laporan konsistensi terstruktur dan Markdown."""
    with get_db() as db:
        repo = ProjectRepository(db)
        run = repo.get_analysis_run(analysis_id)
        if not run:
            return {"error": f"Analysis run '{analysis_id}' tidak ditemukan."}
        doc = run.document
        proj_title = doc.project.title if doc and doc.project else "-"
        findings_dicts = [
            {
                "finding_id": f.finding_code,
                "category": f.category,
                "status": f.status,
                "severity": f.severity,
                "title": f.title,
                "section_a": {"name": f.section_a, "location": f.location_a, "evidence": f.evidence_a},
                "section_b": {"name": f.section_b, "location": f.location_b, "evidence": f.evidence_b},
                "explanation": f.explanation,
                "recommendation": f.recommendation,
                "needs_user_confirmation": f.needs_user_confirmation,
            }
            for f in run.findings
        ]
        payload = build_report_payload(
            project_title=proj_title,
            filename=doc.filename if doc else "-",
            version=doc.version if doc else 1,
            analysis_id=run.id,
            model_name=run.model_name,
            analyzed_at=run.completed_at or run.created_at,
            findings=findings_dicts,
        )
        markdown = generate_markdown_report(payload)
        return {"report": payload, "markdown": markdown}
