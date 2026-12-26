from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from database.models import AnalysisRun, Document, Finding, Project, RevisionTask, Section


class ProjectRepository:
    """CRUD operations for thesis projects, documents, sections, findings, and revision tasks."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_project(self, title: str, description: str = "") -> Project:
        project = Project(title=title.strip(), description=description.strip())
        self.db.add(project)
        self.db.flush()
        return project

    def list_projects(self) -> list[Project]:
        stmt = (
            select(Project)
            .options(joinedload(Project.documents).joinedload(Document.analysis_runs))
            .order_by(Project.created_at.desc())
        )
        return list(self.db.scalars(stmt).unique().all())

    def get_project(self, project_id: str) -> Project | None:
        stmt = (
            select(Project)
            .options(
                joinedload(Project.documents).joinedload(Document.sections),
                joinedload(Project.documents).joinedload(Document.analysis_runs).joinedload(AnalysisRun.findings),
            )
            .where(Project.id == project_id)
        )
        return self.db.scalars(stmt).unique().first()

    def delete_project(self, project_id: str) -> bool:
        project = self.db.get(Project, project_id)
        if not project:
            return False
        self.db.delete(project)
        self.db.flush()
        return True

    def next_document_version(self, project_id: str) -> int:
        max_ver = self.db.scalar(
            select(func.max(Document.version)).where(Document.project_id == project_id)
        )
        return int(max_ver or 0) + 1

    def create_document(
        self,
        project_id: str,
        filename: str,
        file_type: str,
        file_path: str,
        page_count: int | None = None,
        is_scanned: bool = False,
        parse_warning: str | None = None,
    ) -> Document:
        version = self.next_document_version(project_id)
        doc = Document(
            project_id=project_id,
            filename=filename,
            file_type=file_type,
            version=version,
            file_path=file_path,
            page_count=page_count,
            is_scanned=is_scanned,
            parse_warning=parse_warning,
        )
        self.db.add(doc)
        self.db.flush()
        return doc

    def get_document(self, document_id: str) -> Document | None:
        stmt = (
            select(Document)
            .options(
                joinedload(Document.sections),
                joinedload(Document.analysis_runs).joinedload(AnalysisRun.findings),
                joinedload(Document.project),
            )
            .where(Document.id == document_id)
        )
        return self.db.scalars(stmt).unique().first()

    def replace_sections(self, document_id: str, sections_data: list[dict[str, Any]]) -> list[Section]:
        existing = self.db.scalars(select(Section).where(Section.document_id == document_id)).all()
        for sec in existing:
            self.db.delete(sec)
        self.db.flush()

        created: list[Section] = []
        for idx, item in enumerate(sections_data):
            sec = Section(
                document_id=document_id,
                section_name=str(item.get("section_name", "lainnya")),
                heading=str(item.get("heading", ""))[:300],
                chapter=str(item.get("chapter", ""))[:120],
                content=str(item.get("content", "")),
                page_number=item.get("page_number"),
                section_order=int(item.get("section_order", idx)),
            )
            self.db.add(sec)
            created.append(sec)
        self.db.flush()
        return created

    def update_section_mapping(self, section_id: str, new_section_name: str) -> Section | None:
        sec = self.db.get(Section, section_id)
        if not sec:
            return None
        sec.section_name = new_section_name
        self.db.flush()
        return sec

    def save_research_profile(self, document_id: str, profile_dict: dict[str, Any]) -> Document | None:
        doc = self.db.get(Document, document_id)
        if not doc:
            return None
        doc.research_profile_json = json.dumps(profile_dict, ensure_ascii=False)
        self.db.flush()
        return doc

    def create_analysis_run(self, document_id: str, model_name: str, status: str = "RUNNING") -> AnalysisRun:
        run = AnalysisRun(document_id=document_id, model_name=model_name, status=status)
        self.db.add(run)
        self.db.flush()
        return run

    def complete_analysis_run(
        self,
        analysis_id: str,
        status: str,
        error_message: str | None = None,
    ) -> AnalysisRun | None:
        run = self.db.get(AnalysisRun, analysis_id)
        if not run:
            return None
        run.status = status
        run.error_message = error_message
        run.completed_at = datetime.now(timezone.utc)
        self.db.flush()
        return run

    def get_analysis_run(self, analysis_id: str) -> AnalysisRun | None:
        stmt = (
            select(AnalysisRun)
            .options(
                joinedload(AnalysisRun.findings).joinedload(Finding.revision_tasks),
                joinedload(AnalysisRun.document).joinedload(Document.project),
            )
            .where(AnalysisRun.id == analysis_id)
        )
        return self.db.scalars(stmt).unique().first()

    def get_latest_analysis_run(self, document_id: str | None = None) -> AnalysisRun | None:
        stmt = select(AnalysisRun).options(
            joinedload(AnalysisRun.findings).joinedload(Finding.revision_tasks),
            joinedload(AnalysisRun.document).joinedload(Document.project),
        )
        if document_id:
            stmt = stmt.where(AnalysisRun.document_id == document_id)
        stmt = stmt.order_by(AnalysisRun.created_at.desc()).limit(1)
        return self.db.scalars(stmt).unique().first()

    def save_findings(self, analysis_id: str, findings_data: list[dict[str, Any]]) -> list[Finding]:
        created: list[Finding] = []
        for item in findings_data:
            sec_a = item.get("section_a") or {}
            sec_b = item.get("section_b") or {}
            finding = Finding(
                analysis_id=analysis_id,
                finding_code=str(item.get("finding_id") or item.get("finding_code") or ""),
                category=str(item.get("category") or ""),
                status=str(item.get("status") or "INSUFFICIENT_EVIDENCE"),
                severity=str(item.get("severity") or "MEDIUM"),
                title=str(item.get("title") or ""),
                section_a=str(sec_a.get("name") if isinstance(sec_a, dict) else item.get("section_a", "")),
                location_a=str(sec_a.get("location", "") if isinstance(sec_a, dict) else item.get("location_a", "")),
                evidence_a=str(sec_a.get("evidence", "") if isinstance(sec_a, dict) else item.get("evidence_a", "")),
                section_b=str(sec_b.get("name") if isinstance(sec_b, dict) else item.get("section_b", "")),
                location_b=str(sec_b.get("location", "") if isinstance(sec_b, dict) else item.get("location_b", "")),
                evidence_b=str(sec_b.get("evidence", "") if isinstance(sec_b, dict) else item.get("evidence_b", "")),
                explanation=str(item.get("explanation") or ""),
                recommendation=str(item.get("recommendation") or ""),
                needs_user_confirmation=bool(item.get("needs_user_confirmation", False)),
            )
            self.db.add(finding)
            created.append(finding)
        self.db.flush()
        return created

    def create_revision_task(
        self,
        finding_id: str,
        task_title: str,
        task_description: str = "",
        status: str = "pending",
    ) -> RevisionTask:
        task = RevisionTask(
            finding_id=finding_id,
            task_title=task_title[:300],
            task_description=task_description,
            status=status,
        )
        self.db.add(task)
        self.db.flush()
        return task

    def list_revision_tasks(self, project_id: str | None = None, analysis_id: str | None = None) -> list[RevisionTask]:
        stmt = (
            select(RevisionTask)
            .join(Finding, RevisionTask.finding_id == Finding.id)
            .join(AnalysisRun, Finding.analysis_id == AnalysisRun.id)
            .join(Document, AnalysisRun.document_id == Document.id)
            .options(joinedload(RevisionTask.finding))
            .order_by(RevisionTask.created_at.desc())
        )
        if project_id:
            stmt = stmt.where(Document.project_id == project_id)
        if analysis_id:
            stmt = stmt.where(Finding.analysis_id == analysis_id)
        return list(self.db.scalars(stmt).unique().all())

    def update_revision_task_status(self, task_id: str, status: str) -> RevisionTask | None:
        task = self.db.get(RevisionTask, task_id)
        if not task:
            return None
        task.status = status
        task.updated_at = datetime.now(timezone.utc)
        self.db.flush()
        return task

    def delete_revision_task(self, task_id: str) -> bool:
        task = self.db.get(RevisionTask, task_id)
        if not task:
            return False
        self.db.delete(task)
        self.db.flush()
        return True

    def get_dashboard_summary(self) -> dict[str, Any]:
        project_count = int(self.db.scalar(select(func.count(Project.id))) or 0)
        document_count = int(self.db.scalar(select(func.count(Document.id))) or 0)
        open_revisions = int(
            self.db.scalar(
                select(func.count(RevisionTask.id)).where(RevisionTask.status != "completed")
            )
            or 0
        )
        total_revisions = int(self.db.scalar(select(func.count(RevisionTask.id))) or 0)

        latest_run = self.get_latest_analysis_run()
        status_counts = {
            "CONSISTENT": 0,
            "NEEDS_REVIEW": 0,
            "INCONSISTENT": 0,
            "INSUFFICIENT_EVIDENCE": 0,
        }
        latest_run_info: dict[str, Any] | None = None
        if latest_run:
            for f in latest_run.findings:
                status_counts[f.status] = status_counts.get(f.status, 0) + 1
            latest_run_info = {
                "analysis_id": latest_run.id,
                "document_id": latest_run.document_id,
                "filename": latest_run.document.filename if latest_run.document else "",
                "project_id": latest_run.document.project_id if latest_run.document else "",
                "project_title": latest_run.document.project.title if latest_run.document and latest_run.document.project else "",
                "model_name": latest_run.model_name,
                "status": latest_run.status,
                "created_at": latest_run.created_at.isoformat(),
                "completed_at": latest_run.completed_at.isoformat() if latest_run.completed_at else None,
                "finding_counts": status_counts,
                "total_findings": len(latest_run.findings),
            }

        return {
            "project_count": project_count,
            "document_count": document_count,
            "open_revisions": open_revisions,
            "total_revisions": total_revisions,
            "latest_run": latest_run_info,
        }
