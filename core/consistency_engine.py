from __future__ import annotations

import re

from models.schemas import (
    ConsistencyCheckSpec,
    ConsistencyFinding,
    ParsedSection,
    ResearchProfile,
    SectionEvidence,
)

CONSISTENCY_CHECK_SPECS: tuple[ConsistencyCheckSpec, ...] = (
    ConsistencyCheckSpec(
        check_id="C01",
        category="TITLE_SCOPE_ALIGNMENT",
        section_a_key="judul",
        section_a_label="Judul Penelitian",
        section_b_key="batasan_masalah",
        section_b_label="Batasan Masalah",
        question="Apakah ruang lingkup dan batasan masalah sesuai dengan judul penelitian?",
    ),
    ConsistencyCheckSpec(
        check_id="C02",
        category="BACKGROUND_PROBLEM_ALIGNMENT",
        section_a_key="latar_belakang",
        section_a_label="Latar Belakang",
        section_b_key="rumusan_masalah",
        section_b_label="Rumusan Masalah",
        question="Apakah rumusan masalah didukung oleh argumen dan gap pada latar belakang?",
    ),
    ConsistencyCheckSpec(
        check_id="C03",
        category="PROBLEM_OBJECTIVE_ALIGNMENT",
        section_a_key="rumusan_masalah",
        section_a_label="Rumusan Masalah",
        section_b_key="tujuan_penelitian",
        section_b_label="Tujuan Penelitian",
        question="Apakah setiap pertanyaan dalam rumusan masalah memiliki tujuan penelitian yang sesuai?",
    ),
    ConsistencyCheckSpec(
        check_id="C04",
        category="OBJECTIVE_METHODOLOGY_ALIGNMENT",
        section_a_key="tujuan_penelitian",
        section_a_label="Tujuan Penelitian",
        section_b_key="metodologi",
        section_b_label="Metodologi Penelitian",
        question="Apakah metodologi penelitian yang dijelaskan mampu mencapai seluruh tujuan penelitian?",
    ),
    ConsistencyCheckSpec(
        check_id="C05",
        category="SCOPE_METHODOLOGY_ALIGNMENT",
        section_a_key="batasan_masalah",
        section_a_label="Batasan Masalah",
        section_b_key="metodologi",
        section_b_label="Metodologi Penelitian",
        question="Apakah metodologi dan objek penelitian tetap berada dalam batasan masalah yang ditetapkan?",
    ),
    ConsistencyCheckSpec(
        check_id="C06",
        category="VARIABLES_INSTRUMENTS_ALIGNMENT",
        section_a_key="variabel_penelitian",
        section_a_label="Variabel Penelitian",
        section_b_key="instrumen_penelitian",
        section_b_label="Instrumen Penelitian",
        question="Apakah variabel atau konsep yang diteliti dapat diukur oleh instrumen penelitian yang dijelaskan?",
    ),
    ConsistencyCheckSpec(
        check_id="C07",
        category="COLLECTION_ANALYSIS_ALIGNMENT",
        section_a_key="pengumpulan_data",
        section_a_label="Teknik Pengumpulan Data",
        section_b_key="analisis_data",
        section_b_label="Teknik Analisis Data",
        question="Apakah data yang dikumpulkan sesuai dan memadai untuk teknik analisis data yang dipilih?",
    ),
    ConsistencyCheckSpec(
        check_id="C08",
        category="OBJECTIVE_RESULTS_ALIGNMENT",
        section_a_key="tujuan_penelitian",
        section_a_label="Tujuan Penelitian",
        section_b_key="hasil_penelitian",
        section_b_label="Hasil Penelitian",
        question="Apakah hasil dan pembahasan benar-benar menjawab setiap tujuan penelitian?",
        requires_results_chapter=True,
    ),
    ConsistencyCheckSpec(
        check_id="C09",
        category="OBJECTIVE_CONCLUSION_ALIGNMENT",
        section_a_key="tujuan_penelitian",
        section_a_label="Tujuan Penelitian",
        section_b_key="kesimpulan",
        section_b_label="Kesimpulan",
        question="Apakah kesimpulan menjawab seluruh tujuan penelitian secara konsisten?",
        requires_results_chapter=True,
    ),
)


def _has_section_or_profile(
    section_key: str,
    sections: list[ParsedSection],
    profile: ResearchProfile,
) -> bool:
    if any(s.section_name == section_key and len(s.content.strip()) > 10 for s in sections):
        return True
    mapping = {
        "judul": bool(profile.research_title),
        "latar_belakang": bool(profile.background),
        "rumusan_masalah": bool(profile.research_questions),
        "tujuan_penelitian": bool(profile.research_objectives),
        "batasan_masalah": bool(profile.research_boundaries or profile.research_scope),
        "metodologi": bool(profile.research_method or profile.research_approach),
        "variabel_penelitian": bool(profile.research_variables),
        "instrumen_penelitian": bool(profile.research_instruments),
        "pengumpulan_data": bool(profile.data_collection_techniques or profile.data_sources),
        "analisis_data": bool(profile.data_analysis_techniques),
        "hasil_penelitian": bool(profile.research_results),
        "kesimpulan": bool(profile.conclusions),
    }
    return mapping.get(section_key, False)


def build_analysis_plan(
    sections: list[ParsedSection],
    profile: ResearchProfile,
) -> tuple[list[ConsistencyCheckSpec], list[ConsistencyFinding]]:
    """Select runnable checks based on chapter availability and record INSUFFICIENT_EVIDENCE for missing parts."""
    has_results = _has_section_or_profile("hasil_penelitian", sections, profile)
    has_conclusion = _has_section_or_profile("kesimpulan", sections, profile)

    runnable: list[ConsistencyCheckSpec] = []
    skipped_findings: list[ConsistencyFinding] = []

    for spec in CONSISTENCY_CHECK_SPECS:
        if spec.requires_results_chapter:
            if spec.section_b_key == "hasil_penelitian" and not has_results:
                continue
            if spec.section_b_key == "kesimpulan" and not has_conclusion:
                continue

        has_a = _has_section_or_profile(spec.section_a_key, sections, profile)
        has_b = _has_section_or_profile(spec.section_b_key, sections, profile)

        # Fallback: for C06/C07, methodology section often contains variables/instruments/collection/analysis
        if not has_a and spec.section_a_key in ("variabel_penelitian", "pengumpulan_data"):
            has_a = _has_section_or_profile("metodologi", sections, profile)
        if not has_b and spec.section_b_key in ("instrumen_penelitian", "analisis_data"):
            has_b = _has_section_or_profile("metodologi", sections, profile)

        if not has_a or not has_b:
            missing_parts = []
            if not has_a:
                missing_parts.append(spec.section_a_label)
            if not has_b:
                missing_parts.append(spec.section_b_label)
            skipped_findings.append(
                ConsistencyFinding(
                    finding_id=f"{spec.check_id}-001",
                    category=spec.category,
                    status="INSUFFICIENT_EVIDENCE",
                    severity="LOW",
                    title=f"Bukti tidak cukup untuk {spec.check_id} ({spec.section_a_label} vs {spec.section_b_label})",
                    section_a=SectionEvidence(
                        name=spec.section_a_label,
                        location="-" if not has_a else spec.section_a_key,
                        evidence="" if not has_a else "Bagian tersedia, menunggu pasangan pembanding.",
                    ),
                    section_b=SectionEvidence(
                        name=spec.section_b_label,
                        location="-" if not has_b else spec.section_b_key,
                        evidence="" if not has_b else "Bagian tersedia, menunggu pasangan pembanding.",
                    ),
                    explanation=(
                        f"Pemeriksaan {spec.check_id} tidak dapat dinilai secara penuh karena bagian berikut "
                        f"tidak ditemukan atau belum terpetakan di dokumen: {', '.join(missing_parts)}."
                    ),
                    recommendation=(
                        f"Lengkapi bagian {', '.join(missing_parts)} pada dokumen skripsi atau periksa "
                        "pemetaan bab manual jika bagian tersebut sebenarnya sudah ada."
                    ),
                    needs_user_confirmation=True,
                )
            )
            continue

        runnable.append(spec)

    return runnable, skipped_findings


def run_rule_based_check(
    spec: ConsistencyCheckSpec,
    profile: ResearchProfile,
    evidence_a_text: str,
    evidence_b_text: str,
) -> list[str]:
    """Run deterministic NLP/rule signals to assist LLM reasoning (never replacing LLM analysis)."""
    hints: list[str] = []
    combined_a = evidence_a_text.lower()
    combined_b = evidence_b_text.lower()

    if spec.check_id == "C03":
        q_count = len(profile.research_questions)
        o_count = len(profile.research_objectives)
        if q_count > 0 and o_count > 0 and q_count != o_count:
            hints.append(
                f"Jumlah rumusan masalah ({q_count}) berbeda dengan jumlah tujuan penelitian ({o_count})."
            )

    if spec.check_id == "C04":
        uses_survey_a = bool(re.search(r"\b(?:survei|survey|kuesioner|angket|wawancara)\b", combined_a))
        uses_scraping_b = bool(re.search(r"\b(?:scraping|crawl|ulasan|review|play store|twitter|x\.com|media sosial)\b", combined_b))
        uses_survey_b = bool(re.search(r"\b(?:survei|survey|kuesioner|angket|wawancara)\b", combined_b))
        if uses_survey_a and uses_scraping_b and not uses_survey_b:
            hints.append(
                "Indikasi ketidakselarasan metode: Tujuan menyebut survei/kuesioner/wawancara, sedangkan metodologi menggunakan scraping/ulasan tanpa menyebutkan survei."
            )

    if spec.check_id == "C07":
        collects_qual = bool(re.search(r"\b(?:wawancara|observasi|dokumentasi|focus group)\b", combined_a))
        analyzes_ml = bool(re.search(r"\b(?:naive bayes|svm|random forest|regresi|anova|chi-square|uji t)\b", combined_b))
        if collects_qual and analyzes_ml and not re.search(r"\b(?:kuesioner|dataset|skor|angka|teks ulasan)\b", combined_a):
            hints.append(
                "Teknik pengumpulan data cenderung kualitatif sementara teknik analisis menggunakan metode kuantitatif/komputasional; perlu dipastikan bentuk datanya."
            )

    if spec.check_id in ("C08", "C09"):
        o_count = len(profile.research_objectives)
        b_items = profile.research_results if spec.check_id == "C08" else profile.conclusions
        if o_count >= 2 and 0 < len(b_items) < o_count:
            hints.append(
                f"Terdapat {o_count} tujuan penelitian, namun hanya {len(b_items)} poin yang terekstrak pada {spec.section_b_label}."
            )

    if not hints:
        hints.append("Tidak ada pelanggaran aturan deterministik yang mencolok; lakukan evaluasi semantik mendalam dengan Gemini.")
    return hints
