from __future__ import annotations

from pathlib import Path

import pymupdf
import pytest

from core.document_parser import parse_docx_file, parse_pdf_file
from core.section_extractor import classify_heading, detect_sections
from data.demo.generate_demo_theses import generate_all_demo_documents


@pytest.fixture(scope="module", autouse=True)
def demo_docs() -> list[Path]:
    return generate_all_demo_documents()


def test_docx_parser_extracts_sections_without_fake_pages() -> None:
    docx_path = Path("data/demo/skripsi_inkonsisten_sentimen.docx")
    parsed = parse_docx_file(docx_path)

    assert parsed.file_type == "docx"
    assert parsed.is_scanned is False
    assert parsed.page_count is None
    assert len(parsed.sections) >= 6
    assert all(s.page_number is None for s in parsed.sections)

    section_names = {s.section_name for s in parsed.sections}
    assert "judul" in section_names
    assert "rumusan_masalah" in section_names
    assert "tujuan_penelitian" in section_names
    assert "metodologi" in section_names


def test_pdf_parser_preserves_page_numbers() -> None:
    pdf_path = Path("data/demo/skripsi_inkonsisten_sentimen.pdf")
    parsed = parse_pdf_file(pdf_path)

    assert parsed.file_type == "pdf"
    assert parsed.is_scanned is False
    assert parsed.page_count == 3
    assert len(parsed.sections) >= 5
    assert any(s.page_number is not None and s.page_number >= 1 for s in parsed.sections)


def test_pdf_scanned_detection_warns_user(tmp_path: Path) -> None:
    scanned_pdf = tmp_path / "scanned.pdf"
    pdf = pymupdf.open()
    pdf.new_page(width=595, height=842)
    pdf.save(str(scanned_pdf))
    pdf.close()

    parsed = parse_pdf_file(scanned_pdf)
    assert parsed.is_scanned is True
    assert parsed.parse_warning is not None
    assert "OCR" in parsed.parse_warning
    assert parsed.sections == []


def test_nonstandard_heading_detection() -> None:
    docx_path = Path("data/demo/skripsi_heading_nonstandar.docx")
    parsed = parse_docx_file(docx_path)

    section_names = {s.section_name for s in parsed.sections}
    assert "latar_belakang" in section_names
    assert "rumusan_masalah" in section_names
    assert "tujuan_penelitian" in section_names
    assert "batasan_masalah" in section_names
    assert "metodologi" in section_names
    assert classify_heading("Ruang Lingkup Penelitian") == "batasan_masalah"
    assert detect_sections(pages=[(1, "Rumusan Masalah\nBagaimana kinerja sistem?")])


def test_real_proposal_pdf_ignores_toc_tables_and_author_initials(tmp_path: Path) -> None:
    pdf_path = tmp_path / "proposal_xgboost.pdf"
    pages = [
        (
            "PROPOSAL TUGAS AKHIR\n"
            "PREDIKSI RISIKO KETERLAMBATAN KELULUSAN MAHASISWA\n"
            "MENGGUNAKAN EXTREME GRADIENT BOOSTING (XGBOOST) DAN SHAP\n"
            "HILMAN MAULANA\nNIM. 1237050020\nPROGRAM STUDI TEKNIK INFORMATIKA"
        ),
        (
            "DAFTAR ISI\n"
            "BAB I PENDAHULUAN ..................................................... 1\n"
            "1.1 Latar Belakang ...................................................... 1\n"
            "1.2 Rumusan Masalah ..................................................... 4\n"
            "BAB II KAJIAN LITERATUR ................................................. 9\n"
            "METODOLOGI PENELITIAN .................................................. 21\n"
            "DAFTAR TABEL\n"
            "Tabel 3.1 Tujuan Penelitian dan Cara Mengukurnya ....................... 22\n"
        ),
        (
            "BAB I\nPENDAHULUAN\n"
            "1.1 Latar Belakang\n"
            "Kelulusan mahasiswa merupakan indikator penting.\n"
            "Tabel 1.1 Sumber Data\n"
            "Sumber Data\nInformasi yang Diperlukan\n"
            "1.2 Rumusan Masalah\n"
            "1. Bagaimana membangun model XGBoost untuk prediksi kelulusan?\n"
            "1.3 Tujuan Penelitian\n"
            "1. Membangun model klasifikasi risiko keterlambatan kelulusan.\n"
            "1.4 Batasan Masalah\n"
            "Penelitian menggunakan data mahasiswa angkatan 2015-2017.\n"
        ),
        (
            "BAB II\nKAJIAN LITERATUR\n"
            "2.1 Penelitian Terdahulu\n"
            "N. Fadillah dkk. [13] melaporkan bahwa IPK merupakan prediktor informatif.\n"
            "2.2.4 Persiapan Data dan Pencegahan Data Leakage\n"
            "Data preparation mencegah kebocoran waktu.\n"
            "BAB III\nMETODOLOGI PENELITIAN\n"
            "3.1.2 Tujuan yang Ingin Dicapai\n"
            "Membandingkan model dasar dan XGBoost pada metrik macro F1.\n"
            "3.2 Data Preparation\n"
            "Audit metadata dilakukan sebelum pemodelan.\n"
            "DAFTAR PUSTAKA\n"
            "[1] A. Passos, D. Cournapeau, Scikit-learn, JMLR, 2011.\n"
        ),
    ]
    pdf = pymupdf.open()
    for p_text in pages:
        page = pdf.new_page(width=595, height=842)
        page.insert_textbox(pymupdf.Rect(40, 40, 555, 800), p_text, fontsize=10, fontname="helv")
    pdf.save(str(pdf_path))
    pdf.close()

    parsed = parse_pdf_file(pdf_path)
    headings = [s.heading for s in parsed.sections]
    by_name = {s.section_name: s for s in parsed.sections}

    # Cover title merged cleanly
    assert "PREDIKSI RISIKO KETERLAMBATAN KELULUSAN MAHASISWA" in by_name["judul"].content
    assert "XGBOOST" in by_name["judul"].content

    # TOC, table headers, and author initials must NOT become separate sections
    assert not any("Fadillah" in h for h in headings)
    assert not any("Passos" in h for h in headings)
    assert not any(h == "Sumber Data" for h in headings)
    assert not any("Tujuan Penelitian dan Cara Mengukurnya" in h for h in headings)

    # Real sections detected automatically
    assert "latar_belakang" in by_name
    assert "rumusan_masalah" in by_name
    assert "tujuan_penelitian" in by_name
    assert "batasan_masalah" in by_name
    assert "landasan_teori" in by_name
    assert "metodologi" in by_name
    # Bab III "3.1.2 Tujuan yang Ingin Dicapai" must stay metodologi, not overwrite Bab I tujuan_penelitian
    assert "Membangun model klasifikasi" in by_name["tujuan_penelitian"].content

