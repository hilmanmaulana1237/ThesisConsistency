from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any


def build_report_payload(
    project_title: str,
    filename: str,
    version: int,
    analysis_id: str,
    model_name: str,
    analyzed_at: datetime | str | None,
    findings: list[dict[str, Any]],
) -> dict[str, Any]:
    """Assemble standardized report dictionary for JSON export and API responses."""
    status_counts = {
        "CONSISTENT": 0,
        "NEEDS_REVIEW": 0,
        "INCONSISTENT": 0,
        "INSUFFICIENT_EVIDENCE": 0,
    }
    for f in findings:
        st = str(f.get("status", "INSUFFICIENT_EVIDENCE"))
        status_counts[st] = status_counts.get(st, 0) + 1

    ts = (
        analyzed_at.isoformat()
        if isinstance(analyzed_at, datetime)
        else (analyzed_at or datetime.now(timezone.utc).isoformat())
    )

    return {
        "report_title": "Thesis Consistency Checker — Laporan Audit Konsistensi Skripsi",
        "project": {"title": project_title},
        "document": {"filename": filename, "version": version},
        "analysis": {
            "analysis_id": analysis_id,
            "model_name": model_name,
            "analyzed_at": ts,
        },
        "summary": {
            "total_findings": len(findings),
            "status_counts": status_counts,
        },
        "findings": findings,
    }


def generate_json_report(report_payload: dict[str, Any]) -> str:
    return json.dumps(report_payload, ensure_ascii=False, indent=2)


def generate_markdown_report(report_payload: dict[str, Any]) -> str:
    proj = report_payload.get("project", {})
    doc = report_payload.get("document", {})
    ana = report_payload.get("analysis", {})
    summary = report_payload.get("summary", {})
    counts = summary.get("status_counts", {})
    findings = report_payload.get("findings", [])

    lines = [
        f"# {report_payload.get('report_title', 'Laporan Audit Konsistensi')}",
        "",
        "## Informasi Proyek & Dokumen",
        f"- **Proyek:** {proj.get('title', '-')}",
        f"- **Dokumen:** {doc.get('filename', '-')} (Versi {doc.get('version', 1)})",
        f"- **ID Analisis:** `{ana.get('analysis_id', '-')}`",
        f"- **Model LLM:** `{ana.get('model_name', '-')}`",
        f"- **Waktu Pemeriksaan:** {ana.get('analyzed_at', '-')}",
        "",
        "## Ringkasan Status Temuan",
        f"- Total Pemeriksaan: **{summary.get('total_findings', 0)}**",
        f"- CONSISTENT: **{counts.get('CONSISTENT', 0)}**",
        f"- NEEDS_REVIEW: **{counts.get('NEEDS_REVIEW', 0)}**",
        f"- INCONSISTENT: **{counts.get('INCONSISTENT', 0)}**",
        f"- INSUFFICIENT_EVIDENCE: **{counts.get('INSUFFICIENT_EVIDENCE', 0)}**",
        "",
        "## Daftar Temuan",
    ]

    for f in findings:
        sec_a = f.get("section_a") if isinstance(f.get("section_a"), dict) else {
            "name": f.get("section_a", ""),
            "location": f.get("location_a", ""),
            "evidence": f.get("evidence_a", ""),
        }
        sec_b = f.get("section_b") if isinstance(f.get("section_b"), dict) else {
            "name": f.get("section_b", ""),
            "location": f.get("location_b", ""),
            "evidence": f.get("evidence_b", ""),
        }
        lines.extend(
            [
                "",
                f"### {f.get('finding_code') or f.get('finding_id')} — {f.get('title', '')}",
                f"- **Kategori:** `{f.get('category', '')}`",
                f"- **Status:** `{f.get('status', '')}` | **Prioritas:** `{f.get('severity', '')}`",
                "",
                "**Bukti Dokumen:**",
                f"- **{sec_a.get('name', 'Bagian A')}** ({sec_a.get('location', '-')}): \"{sec_a.get('evidence', '')}\"",
                f"- **{sec_b.get('name', 'Bagian B')}** ({sec_b.get('location', '-')}): \"{sec_b.get('evidence', '')}\"",
                "",
                f"**Alasan Temuan:** {f.get('explanation', '')}",
                "",
                f"**Rekomendasi Perbaikan:** {f.get('recommendation', '')}",
            ]
        )

    lines.append("")
    return "\n".join(lines)
