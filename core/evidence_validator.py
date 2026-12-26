from __future__ import annotations

import re

from models.schemas import ConsistencyFinding, EvidenceValidationResult


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", text.lower())).strip()


def _is_quote_grounded(quote: str, corpus_text: str) -> bool:
    """Check whether a quoted evidence string is genuinely present in the source document."""
    q_norm = _normalize(quote)
    if len(q_norm) < 8:
        return False
    corpus_norm = _normalize(corpus_text)
    if q_norm in corpus_norm:
        return True

    # Token overlap check to allow minor punctuation/line-wrap differences from PDF extraction
    q_tokens = [tok for tok in q_norm.split() if len(tok) > 2]
    if not q_tokens:
        return False
    matched = sum(1 for tok in q_tokens if tok in corpus_norm)
    return (matched / len(q_tokens)) >= 0.72


def validate_finding_evidence(
    finding: ConsistencyFinding,
    section_a_corpus: str,
    section_b_corpus: str,
    full_document_corpus: str,
) -> tuple[ConsistencyFinding, EvidenceValidationResult]:
    """Ensure every finding cites real document evidence; downgrade unsupported accusations."""
    ev_a = finding.section_a.evidence.strip()
    ev_b = finding.section_b.evidence.strip()

    has_a = bool(ev_a) and _is_quote_grounded(ev_a, section_a_corpus + "\n" + full_document_corpus)
    has_b = bool(ev_b) and _is_quote_grounded(ev_b, section_b_corpus + "\n" + full_document_corpus)

    if finding.status == "INSUFFICIENT_EVIDENCE":
        return finding, EvidenceValidationResult(
            is_valid=True,
            has_section_a_evidence=has_a,
            has_section_b_evidence=has_b,
            adjusted_status="INSUFFICIENT_EVIDENCE",
            validation_note="Status sudah INSUFFICIENT_EVIDENCE.",
        )

    if not has_a or not has_b:
        updated = finding.model_copy(
            update={
                "status": "INSUFFICIENT_EVIDENCE",
                "needs_user_confirmation": True,
                "section_a": finding.section_a.model_copy(
                    update={"evidence": ev_a if has_a else "(Kutipan terverifikasi tidak ditemukan di dokumen)"}
                ),
                "section_b": finding.section_b.model_copy(
                    update={"evidence": ev_b if has_b else "(Kutipan terverifikasi tidak ditemukan di dokumen)"}
                ),
                "explanation": (
                    f"{finding.explanation} [Catatan Validasi Bukti: Bukti dua arah belum sepenuhnya "
                    "terverifikasi secara tekstual pada dokumen sehingga status ditandai INSUFFICIENT_EVIDENCE.]"
                ),
            }
        )
        return updated, EvidenceValidationResult(
            is_valid=False,
            has_section_a_evidence=has_a,
            has_section_b_evidence=has_b,
            adjusted_status="INSUFFICIENT_EVIDENCE",
            validation_note="Salah satu atau kedua kutipan bukti tidak terverifikasi di teks dokumen.",
        )

    return finding, EvidenceValidationResult(
        is_valid=True,
        has_section_a_evidence=True,
        has_section_b_evidence=True,
        adjusted_status=finding.status,
        validation_note="Kedua bukti kutipan terverifikasi berasal dari dokumen.",
    )
