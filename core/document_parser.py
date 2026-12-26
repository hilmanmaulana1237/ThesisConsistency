from __future__ import annotations

from pathlib import Path
from statistics import median

import docx
import pymupdf

from core.section_extractor import detect_sections
from models.schemas import ParsedDocument, ParsedSection


def _extract_pdf_pages_with_layout(pdf_doc: pymupdf.Document) -> tuple[list[tuple[int, str]], list[tuple[str, bool, int | None]]]:
    """Extract per-page text and font-aware line hints (bold / larger font) from PDF."""
    pages_text: list[tuple[int, str]] = []
    raw_lines_with_sizes: list[tuple[str, float, bool, int]] = []
    body_sizes: list[float] = []

    for page_num, page in enumerate(pdf_doc, start=1):
        page_dict = page.get_text("dict")
        page_line_strings: list[str] = []

        for block in page_dict.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                spans = line.get("spans", [])
                if not spans:
                    continue
                line_text = "".join(span.get("text", "") for span in spans).strip()
                if not line_text:
                    continue

                max_size = max(float(span.get("size", 0.0)) for span in spans)
                is_bold = any(bool(int(span.get("flags", 0)) & 16) or "bold" in str(span.get("font", "")).lower() for span in spans)

                page_line_strings.append(line_text)
                raw_lines_with_sizes.append((line_text, max_size, is_bold, page_num))
                if len(line_text) > 35:
                    body_sizes.append(max_size)

        pages_text.append((page_num, "\n".join(page_line_strings).strip()))

    median_body_size = median(body_sizes) if body_sizes else 11.0
    annotated_lines: list[tuple[str, bool, int | None]] = []
    for line_text, max_size, is_bold, page_num in raw_lines_with_sizes:
        looks_like_heading = (max_size >= median_body_size + 1.0) or (is_bold and len(line_text) <= 120)
        annotated_lines.append((line_text, looks_like_heading, page_num))

    return pages_text, annotated_lines


def parse_pdf_file(file_path: str | Path) -> ParsedDocument:
    """Extract per-page text from PDF using PyMuPDF and detect scanned documents lacking a text layer."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File PDF tidak ditemukan: {path}")

    with pymupdf.open(str(path)) as pdf_doc:
        page_count = len(pdf_doc)
        pages, annotated_lines = _extract_pdf_pages_with_layout(pdf_doc)

    non_empty_chars = sum(len(t) for _, t in pages)
    if page_count > 0 and non_empty_chars < 60:
        return ParsedDocument(
            filename=path.name,
            file_type="pdf",
            full_text="",
            page_count=page_count,
            is_scanned=True,
            parse_warning=(
                "Dokumen PDF terdeteksi sebagai hasil scan tanpa text layer. "
                "Lakukan OCR terlebih dahulu sebelum menjalankan analisis konsistensi."
            ),
            sections=[],
        )

    full_text = "\n\n".join(f"[Halaman {p_num}]\n{p_text}" for p_num, p_text in pages if p_text)
    sections = detect_sections(annotated_lines=annotated_lines)

    return ParsedDocument(
        filename=path.name,
        file_type="pdf",
        full_text=full_text,
        page_count=page_count,
        is_scanned=False,
        parse_warning=None if sections else "Struktur bab tidak terdeteksi otomatis; gunakan pemetaan manual.",
        sections=sections,
    )


def parse_docx_file(file_path: str | Path) -> ParsedDocument:
    """Extract paragraphs, headings, and tables from DOCX without fabricating page numbers."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File DOCX tidak ditemukan: {path}")

    doc = docx.Document(str(path))
    blocks: list[tuple[str, bool, str]] = []  # (text, is_heading_style, style_name)

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style_name = (para.style.name if para.style else "") or ""
        is_heading = style_name.lower().startswith("heading") or style_name.lower().startswith("title")
        blocks.append((text, is_heading, style_name))

    for table in doc.tables:
        row_lines: list[str] = []
        for row in table.rows:
            cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
            if any(cells):
                row_lines.append(" | ".join(cells))
        if row_lines:
            blocks.append(("\n".join(row_lines), False, "Table"))

    full_text = "\n\n".join(text for text, _, _ in blocks)
    if not full_text.strip():
        return ParsedDocument(
            filename=path.name,
            file_type="docx",
            full_text="",
            page_count=None,
            is_scanned=False,
            parse_warning="Dokumen DOCX kosong atau tidak memiliki teks yang dapat diekstrak.",
            sections=[],
        )

    sections: list[ParsedSection] = detect_sections(docx_blocks=blocks)
    return ParsedDocument(
        filename=path.name,
        file_type="docx",
        full_text=full_text,
        page_count=None,  # Never fabricate page numbers for DOCX
        is_scanned=False,
        parse_warning=None if sections else "Struktur bab tidak terdeteksi otomatis; gunakan pemetaan manual.",
        sections=sections,
    )


def parse_document_file(file_path: str | Path) -> ParsedDocument:
    """Dispatch document parsing for PDF or DOCX."""
    path = Path(file_path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        return parse_pdf_file(path)
    if ext == ".docx":
        return parse_docx_file(path)
    raise ValueError(f"Format dokumen '{ext}' tidak didukung. Gunakan PDF atau DOCX.")
