from __future__ import annotations

import re

from models.schemas import ParsedSection

# Ordered rules for classifying confirmed headings into canonical thesis sections.
SECTION_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("abstrak", re.compile(r"^\s*(?:abstrak|abstract)\b", re.IGNORECASE)),
    ("latar_belakang", re.compile(r"\b(?:latar\s+belakang(?:\s+masalah)?|background)\b", re.IGNORECASE)),
    ("identifikasi_masalah", re.compile(r"\b(?:identifikasi\s+masalah|problem\s+identification)\b", re.IGNORECASE)),
    ("rumusan_masalah", re.compile(r"\b(?:rumusan\s+masalah|perumusan\s+masalah|pertanyaan\s+penelitian|research\s+questions?)\b", re.IGNORECASE)),
    ("tujuan_penelitian", re.compile(r"\b(?:tujuan\s+penelitian|maksud\s+dan\s+tujuan|research\s+objectives?)\b", re.IGNORECASE)),
    ("batasan_masalah", re.compile(r"\b(?:batasan\s+masalah|ruang\s+lingkup(?:\s+penelitian)?|cakupan\s+masalah|research\s+scope)\b", re.IGNORECASE)),
    ("landasan_teori", re.compile(r"\b(?:tinjauan\s+pustaka|kajian\s+literatur|landasan\s+teori|kajian\s+pustaka|kajian\s+teori|kerangka\s+teori|penelitian\s+terdahulu|dasar\s+teori|literature\s+review)\b", re.IGNORECASE)),
    ("variabel_penelitian", re.compile(r"\b(?:variabel\s+penelitian|definisi\s+operasional|research\s+variables?)\b", re.IGNORECASE)),
    ("instrumen_penelitian", re.compile(r"\b(?:instrumen\s+penelitian|alat\s+ukur|kuesioner|research\s+instruments?)\b", re.IGNORECASE)),
    ("pengumpulan_data", re.compile(r"\b(?:teknik\s+pengumpulan\s+data|metode\s+pengumpulan\s+data|data\s+yang\s+dibutuhkan|data\s+collection)\b", re.IGNORECASE)),
    ("analisis_data", re.compile(r"\b(?:teknik\s+analisis\s+data|metode\s+analisis|pengolahan\s+data|data\s+analysis)\b", re.IGNORECASE)),
    ("metodologi", re.compile(r"\b(?:metodologi(?:\s+penelitian)?|metode\s+penelitian|desain\s+penelitian|rancangan\s+penelitian|research\s+methodology)\b", re.IGNORECASE)),
    ("hasil_penelitian", re.compile(r"\b(?:hasil\s+(?:dan\s+)?pembahasan|hasil\s+penelitian|temuan\s+penelitian|analisis\s+hasil|results?\s+and\s+discussion)\b", re.IGNORECASE)),
    ("kesimpulan", re.compile(r"\b(?:kesimpulan(?:\s+dan\s+saran)?|simpulan(?:\s+dan\s+saran)?|penutup|conclusions?)\b", re.IGNORECASE)),
]

CHAPTER_RE = re.compile(
    r"^\s*(?:BAB\s+(?:[IVX]+|\d+)|BAGIAN\s+(?:[IVX]+|\d+)|CHAPTER\s+\d+)\b.*$",
    re.IGNORECASE,
)
# Only numeric subheadings (e.g. "1.1 Latar Belakang", "2.2.5 XGBoost", "3.1.2 Tujuan") — never author initials like "N. Fadillah".
NUMERIC_SUBHEADING_RE = re.compile(
    r"^\s*\d+(?:\.\d+){1,3}\s+[A-Za-zÀ-ÿ].{2,110}$"
)
FRONT_MATTER_RE = re.compile(
    r"^\s*(?:lembar\s+pengesahan|daftar\s+isi|daftar\s+gambar|daftar\s+tabel|daftar\s+lampiran|kata\s+pengantar|daftar\s+pustaka|referensi|bibliography)\b",
    re.IGNORECASE,
)
STANDALONE_MAJOR_HEADING_RE = re.compile(
    r"^\s*(?:judul(?:\s+penelitian)?|abstrak|abstract|pendahuluan|latar\s+belakang(?:\s+masalah)?|identifikasi\s+masalah|rumusan\s+masalah|tujuan\s+penelitian|batasan\s+masalah|ruang\s+lingkup(?:\s+penelitian)?|tinjauan\s+pustaka|kajian\s+literatur|landasan\s+teori|metodologi(?:\s+penelitian)?|metode\s+penelitian|variabel\s+penelitian|instrumen\s+penelitian|teknik\s+pengumpulan\s+data|teknik\s+analisis\s+data|hasil\s+(?:dan\s+)?pembahasan|hasil\s+penelitian|kesimpulan(?:\s+dan\s+saran)?|penutup|daftar\s+pustaka)\s*$",
    re.IGNORECASE,
)
TOC_LEADER_RE = re.compile(r"\.{3,}|…|\s\d+\s*$")
CAPTION_RE = re.compile(r"^\s*(?:tabel|gambar|bagan|lampiran)\s+\d+(?:\.\d+)?\b", re.IGNORECASE)
TITLE_LABEL_RE = re.compile(r"^\s*(?:judul(?:\s+penelitian)?)\s*[:\-]\s*(.+)$", re.IGNORECASE)


def _is_toc_or_list_line(line: str) -> bool:
    """Detect Table of Contents, List of Figures/Tables lines with dot leaders or trailing page numbers."""
    stripped = line.strip()
    if "..." in stripped or "…" in stripped:
        return True
    # E.g. "1.1 Latar Belakang 1" or "METODOLOGI PENELITIAN 21"
    if re.search(r"\s{2,}\d{1,3}\s*$", stripped):
        return True
    if re.match(r"^(?:\d+(?:\.\d+){1,3}|BAB\s+[IVX\d]+)\s+.+\s+\d{1,3}\s*$", stripped, re.IGNORECASE):
        return True
    return False


def classify_heading(heading_text: str, current_chapter_section: str = "lainnya") -> str:
    """Map a confirmed heading string into a canonical thesis section key."""
    cleaned = " ".join(heading_text.split())
    if FRONT_MATTER_RE.match(cleaned):
        return "lainnya"

    # Inside BAB II (landasan_teori), keep sub-sections (2.2.4, 2.2.9, etc.) under landasan_teori
    if current_chapter_section == "landasan_teori" and re.match(r"^\s*2\.\d+", cleaned):
        return "landasan_teori"

    # Inside BAB III (metodologi), keep modeling/CRISP-DM subsections accurate without hijacking Bab I tujuan
    if current_chapter_section == "metodologi" and re.match(r"^\s*3\.\d+", cleaned):
        if re.search(r"\b(?:data\s+yang\s+dibutuhkan|pengumpulan\s+data|sumber\s+data)\b", cleaned, re.I):
            return "pengumpulan_data"
        if re.search(r"\b(?:pembersihan|pembentukan\s+fitur|analisis\s+data|evaluasi)\b", cleaned, re.I):
            return "analisis_data"
        return "metodologi"

    for canonical, pattern in SECTION_RULES:
        if pattern.search(cleaned):
            return canonical

    if re.search(r"\b(?:pendahuluan|introduction)\b", cleaned, re.IGNORECASE):
        return "latar_belakang"
    if re.search(r"\b(?:bab\s*(?:ii|2))\b", cleaned, re.IGNORECASE):
        return "landasan_teori"
    if re.search(r"\b(?:bab\s*(?:iii|3))\b", cleaned, re.IGNORECASE):
        return "metodologi"
    if re.search(r"\b(?:bab\s*(?:iv|4))\b", cleaned, re.IGNORECASE):
        return "hasil_penelitian"
    if re.search(r"\b(?:bab\s*(?:v|5))\b", cleaned, re.IGNORECASE):
        return "kesimpulan"
    return "lainnya"


def is_likely_heading(line: str, is_layout_heading: bool = False) -> bool:
    stripped = line.strip()
    if not stripped or len(stripped) > 130:
        return False
    if _is_toc_or_list_line(stripped):
        return False
    if CAPTION_RE.match(stripped):
        return False
    # Ignore citation lines like "[1] ..." or author initials "A. Passos"
    if re.match(r"^\s*\[\d+\]", stripped):
        return False
    if FRONT_MATTER_RE.match(stripped):
        return True
    if CHAPTER_RE.match(stripped):
        return True
    if NUMERIC_SUBHEADING_RE.match(stripped):
        # Avoid matching plain sentences starting with decimal/year numbers like "2026 ..."
        if re.match(r"^\s*\d{4}\b", stripped):
            return False
        # Avoid ending with period (sentences) unless it looks like a short heading
        if stripped.endswith(".") and len(stripped.split()) > 6:
            return False
        return True
    if STANDALONE_MAJOR_HEADING_RE.match(stripped):
        return True
    # Only allow DOCX/font-larger layout headings if they match explicit standalone headings
    if is_layout_heading and len(stripped.split()) <= 7 and not stripped.endswith("."):
        if STANDALONE_MAJOR_HEADING_RE.match(stripped):
            return True
    return False


def _extract_title_candidate(lines: list[str]) -> str | None:
    for line in lines[:25]:
        m = TITLE_LABEL_RE.match(line)
        if m:
            return m.group(1).strip()

    # Merge multi-line cover page title (common in Indonesian university thesis/proposal PDFs)
    title_parts: list[str] = []
    started = False
    cover_lines = [" ".join(l.split()).strip() for l in lines[:25] if l.strip()]
    for idx, cleaned in enumerate(cover_lines):
        if re.match(r"^(?:proposal\s+tugas\s+akhir|skripsi|tugas\s+akhir|usulan\s+penelitian)\b", cleaned, re.I):
            continue
        if re.search(r"^(?:oleh|disusun\s+oleh|nim\.?|npm\.?|program\s+studi|jurusan|fakultas|universitas|uin|lembar\s+pengesahan|daftar\s+isi)\b", cleaned, re.I):
            if started:
                break
            continue
        if CHAPTER_RE.match(cleaned) or _is_toc_or_list_line(cleaned):
            break

        # Stop right before author name if the next line starts with NIM/NPM
        if started and idx + 1 < len(cover_lines) and re.match(r"^(?:nim|npm)\.?\b", cover_lines[idx + 1], re.I):
            break

        # Uppercase title lines on cover page
        if len(cleaned) >= 4 and cleaned == cleaned.upper() and any(c.isalpha() for c in cleaned):
            title_parts.append(cleaned)
            started = True
        elif not started and 15 <= len(cleaned) <= 220 and classify_heading(cleaned) == "lainnya":
            return cleaned
        elif started:
            break

    if title_parts:
        return " ".join(title_parts)
    return None


def _clean_pdf_line_joins(lines: list[str]) -> str:
    """Clean PDF hyphenation artifacts like 'menggu-\\nnakan' into smooth readable Indonesian prose."""
    joined = "\n".join(lines)
    joined = re.sub(r"([A-Za-zÀ-ÿ])-\s*\n\s*([A-Za-zÀ-ÿ])", r"\1\2", joined)
    return joined.strip()


def detect_sections(
    pages: list[tuple[int, str]] | None = None,
    docx_blocks: list[tuple[str, bool, str]] | None = None,
    annotated_lines: list[tuple[str, bool, int | None]] | None = None,
) -> list[ParsedSection]:
    """Detect thesis chapters and sections automatically from PDF layout lines, pages, or DOCX blocks."""
    raw_lines: list[tuple[str, bool, int | None]] = []

    if annotated_lines is not None:
        raw_lines = list(annotated_lines)
    elif pages is not None:
        for page_num, page_text in pages:
            for line in page_text.splitlines():
                stripped = line.strip()
                if stripped:
                    raw_lines.append((stripped, False, page_num))
    elif docx_blocks is not None:
        for text, is_heading_style, _ in docx_blocks:
            lines = text.splitlines()
            if is_heading_style and len(lines) == 1:
                raw_lines.append((lines[0].strip(), True, None))
            else:
                for line in lines:
                    stripped = line.strip()
                    if stripped:
                        raw_lines.append((stripped, False, None))

    if not raw_lines:
        return []

    sections: list[ParsedSection] = []
    title_candidate = _extract_title_candidate([t for t, _, _ in raw_lines])
    if title_candidate:
        first_page = raw_lines[0][2]
        sections.append(
            ParsedSection(
                section_name="judul",
                heading="Judul Penelitian",
                chapter="Halaman Judul",
                content=title_candidate,
                page_number=first_page,
                section_order=0,
            )
        )

    current_chapter = ""
    current_chapter_section = "lainnya"
    current_heading = "Bagian Awal"
    current_section_name = "lainnya"
    current_page: int | None = raw_lines[0][2]
    in_ignored_list_block = False
    buffer: list[str] = []

    def flush_current() -> None:
        text_body = _clean_pdf_line_joins(buffer)
        if not text_body:
            return
        if current_section_name == "lainnya" and len(text_body) < 30:
            return
        sections.append(
            ParsedSection(
                section_name=current_section_name,
                heading=current_heading,
                chapter=current_chapter or current_heading,
                content=text_body,
                page_number=current_page,
                section_order=len(sections),
            )
        )

    idx = 0
    n_lines = len(raw_lines)
    while idx < n_lines:
        line, is_layout_heading, page_num = raw_lines[idx]

        # Skip standalone page footers/numbers like "1", "ii", "iii"
        if re.fullmatch(r"(?:\d{1,3}|[ivx]{1,5})", line, re.IGNORECASE):
            idx += 1
            continue

        # Handle Front/Back matter blocks (Daftar Isi, Daftar Tabel, Daftar Gambar, Daftar Pustaka)
        if FRONT_MATTER_RE.match(line) and not _is_toc_or_list_line(line):
            flush_current()
            buffer.clear()
            current_heading = line
            current_section_name = "lainnya"
            current_page = page_num
            in_ignored_list_block = True
            idx += 1
            continue

        # Check standalone "BAB I" followed on next line by "PENDAHULUAN" (common in LaTeX/Word)
        if CHAPTER_RE.match(line) and not _is_toc_or_list_line(line):
            next_is_toc = (
                in_ignored_list_block
                and idx + 1 < n_lines
                and _is_toc_or_list_line(raw_lines[idx + 1][0].strip())
            )
            if next_is_toc:
                buffer.append(line)
                idx += 1
                continue
            combined_chapter = line
            if idx + 1 < n_lines:
                next_line = raw_lines[idx + 1][0].strip()
                if (
                    next_line
                    and len(next_line.split()) <= 6
                    and not _is_toc_or_list_line(next_line)
                    and not NUMERIC_SUBHEADING_RE.match(next_line)
                    and (next_line == next_line.upper() or STANDALONE_MAJOR_HEADING_RE.match(next_line))
                ):
                    combined_chapter = f"{line} — {next_line}"
                    idx += 1

            flush_current()
            buffer.clear()
            in_ignored_list_block = False
            current_chapter = combined_chapter
            current_heading = combined_chapter
            current_chapter_section = classify_heading(combined_chapter)
            current_section_name = current_chapter_section
            current_page = page_num
            idx += 1
            continue

        # Inside Daftar Isi / Daftar Gambar / Daftar Tabel / Daftar Pustaka, ignore sub-headings until next BAB
        if in_ignored_list_block:
            buffer.append(line)
            idx += 1
            continue

        if is_likely_heading(line, is_layout_heading=is_layout_heading):
            flush_current()
            buffer.clear()
            current_heading = line
            classified = classify_heading(line, current_chapter_section=current_chapter_section)
            if classified != "lainnya":
                current_section_name = classified
            elif current_chapter_section != "lainnya":
                current_section_name = current_chapter_section
            else:
                current_section_name = "lainnya"
            current_page = page_num
            idx += 1
            continue

        buffer.append(line)
        idx += 1

    flush_current()
    return sections
