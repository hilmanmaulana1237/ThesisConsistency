from __future__ import annotations

from core.evidence_validator import validate_finding_evidence
from models.schemas import ConsistencyFinding, SectionEvidence


def test_evidence_validator_accepts_grounded_quotes() -> None:
    finding = ConsistencyFinding(
        finding_id="C04-001",
        category="OBJECTIVE_METHODOLOGY_ALIGNMENT",
        status="NEEDS_REVIEW",
        severity="MEDIUM",
        title="Ketidaksesuaian tujuan dan metode",
        section_a=SectionEvidence(
            name="Tujuan Penelitian",
            location="Bab I",
            evidence="Mengukur tingkat kepuasan pengguna melalui survei kuesioner langsung.",
        ),
        section_b=SectionEvidence(
            name="Metode Penelitian",
            location="Bab III",
            evidence="Mengumpulkan review pengguna dari Google Play Store secara otomatis.",
        ),
        explanation="Tujuan memakai survei sedangkan metode memakai scraping review.",
        recommendation="Selaraskan tujuan atau lengkapi metode survei.",
        needs_user_confirmation=True,
    )
    corpus_a = "1. Mengukur tingkat kepuasan pengguna melalui survei kuesioner langsung kepada responden."
    corpus_b = "Penelitian ini mengumpulkan review pengguna dari Google Play Store secara otomatis."

    validated, result = validate_finding_evidence(finding, corpus_a, corpus_b, corpus_a + "\n" + corpus_b)
    assert result.is_valid is True
    assert validated.status == "NEEDS_REVIEW"


def test_evidence_validator_downgrades_fabricated_quote() -> None:
    finding = ConsistencyFinding(
        finding_id="C04-001",
        category="OBJECTIVE_METHODOLOGY_ALIGNMENT",
        status="INCONSISTENT",
        severity="HIGH",
        title="Dugaan tanpa bukti nyata",
        section_a=SectionEvidence(
            name="Tujuan Penelitian",
            location="Bab I",
            evidence="Kutipan palsu yang tidak pernah tertulis di dalam skripsi.",
        ),
        section_b=SectionEvidence(
            name="Metode Penelitian",
            location="Bab III",
            evidence="Mengumpulkan review pengguna dari Google Play Store.",
        ),
        explanation="Alasan",
        recommendation="Rekomendasi",
        needs_user_confirmation=False,
    )
    corpus = "Tujuan penelitian adalah menganalisis sentimen. Metode mengumpulkan review pengguna dari Google Play Store."

    validated, result = validate_finding_evidence(finding, corpus, corpus, corpus)
    assert result.is_valid is False
    assert validated.status == "INSUFFICIENT_EVIDENCE"
    assert validated.needs_user_confirmation is True
