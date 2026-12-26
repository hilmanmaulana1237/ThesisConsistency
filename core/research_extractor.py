from __future__ import annotations

from models.llm import GeminiLLMService, get_llm_service
from models.schemas import ParsedSection, ResearchProfile

EXTRACTION_SYSTEM_INSTRUCTION = """Anda adalah asisten ekstraksi struktur penelitian akademik berbahasa Indonesia.
Tugas Anda mengekstrak profil penelitian dari teks skripsi ke JSON sesuai schema.

ATURAN KETAT:
1. Gunakan HANYA informasi yang benar-benar tertulis dalam teks dokumen.
2. DILARANG mengarang atau menebak informasi yang tidak ada.
3. Jika suatu field tidak ditemukan di dokumen, isi dengan null (untuk string) atau [] (untuk array).
4. Pertahankan istilah kunci dan rumusan asli mahasiswa secara ringkas dan akurat.
"""


def _build_section_digest(sections: list[ParsedSection], max_total_chars: int = 18000) -> str:
    """Assemble prioritized section excerpts within a safe context budget."""
    priority_order = (
        "judul",
        "abstrak",
        "latar_belakang",
        "identifikasi_masalah",
        "rumusan_masalah",
        "tujuan_penelitian",
        "batasan_masalah",
        "landasan_teori",
        "metodologi",
        "variabel_penelitian",
        "instrumen_penelitian",
        "pengumpulan_data",
        "analisis_data",
        "hasil_penelitian",
        "kesimpulan",
        "lainnya",
    )
    order_rank = {name: idx for idx, name in enumerate(priority_order)}
    sorted_secs = sorted(sections, key=lambda s: (order_rank.get(s.section_name, 99), s.section_order))

    parts: list[str] = []
    used_chars = 0
    for sec in sorted_secs:
        per_sec_cap = 2200 if sec.section_name != "landasan_teori" else 1400
        snippet = sec.content[:per_sec_cap].strip()
        page_info = f" | Hal. {sec.page_number}" if sec.page_number else ""
        block = f"[{sec.section_name.upper()} — {sec.heading}{page_info}]\n{snippet}\n"
        if used_chars + len(block) > max_total_chars:
            remaining = max_total_chars - used_chars
            if remaining > 200:
                parts.append(block[:remaining])
            break
        parts.append(block)
        used_chars += len(block)
    return "\n".join(parts)


def extract_research_profile(
    sections: list[ParsedSection],
    llm_service: GeminiLLMService | None = None,
) -> ResearchProfile:
    """Extract structured ResearchProfile JSON from parsed thesis sections using Gemini."""
    if not sections:
        return ResearchProfile()

    service = llm_service or get_llm_service()
    digest = _build_section_digest(sections)
    prompt = (
        "Ekstrak informasi penelitian berikut dari potongan terstruktur dokumen skripsi di bawah ini.\n\n"
        f"{digest}\n\n"
        "Kembalikan JSON sesuai schema ResearchProfile."
    )
    return service.generate_structured(
        prompt=prompt,
        response_schema=ResearchProfile,
        system_instruction=EXTRACTION_SYSTEM_INSTRUCTION,
        temperature=0.05,
    )
