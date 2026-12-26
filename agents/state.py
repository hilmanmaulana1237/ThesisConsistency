from __future__ import annotations

from typing import Any, TypedDict


class ThesisAgentState(TypedDict, total=False):
    project_id: str
    document_id: str
    analysis_id: str
    file_path: str
    document_text: str
    document_sections: list[dict[str, Any]]
    is_scanned: bool
    parse_warning: str | None
    research_profile: dict[str, Any]
    profile_complete: bool
    analysis_plan: list[dict[str, Any]]
    skipped_findings: list[dict[str, Any]]
    retrieved_evidence: dict[str, dict[str, Any]]
    rule_hints: dict[str, list[str]]
    consistency_results: list[dict[str, Any]]
    findings: list[dict[str, Any]]
    revision_tasks: list[dict[str, Any]]
    execution_status: str
    step_logs: list[str]
    error_message: str | None
