from __future__ import annotations

from core.consistency_engine import build_analysis_plan, run_rule_based_check
from models.schemas import ParsedSection, ResearchProfile


def test_proposal_without_results_skips_c08_and_c09() -> None:
    sections = [
        ParsedSection(section_name="judul", heading="Judul", content="Analisis Sentimen E-Commerce", section_order=0),
        ParsedSection(section_name="latar_belakang", heading="Latar Belakang", content="Ulasan e-commerce sangat banyak di Play Store.", section_order=1),
        ParsedSection(section_name="rumusan_masalah", heading="Rumusan Masalah", content="Bagaimana sentimen pengguna?", section_order=2),
        ParsedSection(section_name="tujuan_penelitian", heading="Tujuan Penelitian", content="Mengetahui sentimen pengguna.", section_order=3),
        ParsedSection(section_name="batasan_masalah", heading="Batasan Masalah", content="Terbatas pada 1000 ulasan aplikasi X.", section_order=4),
        ParsedSection(section_name="metodologi", heading="Metodologi", content="Menggunakan Naive Bayes pada ulasan Play Store.", section_order=5),
    ]
    profile = ResearchProfile(
        research_title="Analisis Sentimen E-Commerce",
        background="Ulasan e-commerce sangat banyak di Play Store.",
        research_questions=["Bagaimana sentimen pengguna?"],
        research_objectives=["Mengetahui sentimen pengguna."],
        research_boundaries=["1000 ulasan aplikasi X"],
        research_method="Naive Bayes pada ulasan Play Store",
    )

    plan, skipped = build_analysis_plan(sections, profile)
    check_ids = {c.check_id for c in plan}
    assert "C01" in check_ids
    assert "C03" in check_ids
    assert "C04" in check_ids
    assert "C08" not in check_ids
    assert "C09" not in check_ids
    assert all(f.status == "INSUFFICIENT_EVIDENCE" for f in skipped)


def test_rule_based_detects_survey_vs_scraping_mismatch_and_rq_count() -> None:
    sections = [
        ParsedSection(section_name="rumusan_masalah", heading="Rumusan Masalah", content="1. A? 2. B? 3. C?", section_order=0),
        ParsedSection(section_name="tujuan_penelitian", heading="Tujuan Penelitian", content="Mengukur kepuasan pengguna melalui survei.", section_order=1),
        ParsedSection(section_name="metodologi", heading="Metodologi", content="Mengumpulkan review pengguna dari Google Play Store dengan web scraping.", section_order=2),
    ]
    profile = ResearchProfile(
        research_questions=["Q1", "Q2", "Q3"],
        research_objectives=["Mengukur kepuasan pengguna melalui survei"],
        research_method="Scraping Google Play Store",
    )
    plan, _ = build_analysis_plan(sections, profile)
    c03 = next(c for c in plan if c.check_id == "C03")
    c04 = next(c for c in plan if c.check_id == "C04")

    hints_c03 = run_rule_based_check(c03, profile, "Q1 Q2 Q3", "Mengukur kepuasan")
    hints_c04 = run_rule_based_check(
        c04,
        profile,
        "Mengukur tingkat kepuasan pengguna melalui survei.",
        "Mengumpulkan review pengguna dari Google Play Store secara web scraping.",
    )

    assert any("berbeda dengan jumlah tujuan" in h for h in hints_c03)
    assert any("survei/kuesioner/wawancara" in h for h in hints_c04)
