# Panduan Kontribusi Open Source — Thesis Consistency Checker

Terima kasih telah tertarik berkontribusi pada **Thesis Consistency Checker**! Proyek ini dirilis sebagai proyek open source di bawah lisensi **MIT** agar dapat dipelajari, dimodifikasi, dan dikembangkan lebih lanjut oleh mahasiswa, dosen, maupun pengembang NLP.

## Cara Berkontribusi

1. **Fork** repositori ini dan buat branch baru dari `main`:
   ```bash
   git checkout -b feat/nama-fitur-anda
   ```
2. **Setup Environment Lokal**:
   - Backend Python (`3.11+`):
     ```bash
     python -m venv .venv
     # Aktifkan .venv lalu:
     pip install -r requirements.txt
     cp .env.example .env
     ```
     Isi `GEMINI_API_KEY` Anda di `.env` (jangan pernah commit `.env` ke Git).
   - Frontend PWA (`web/`):
     ```bash
     cd web
     npm install
     ```
3. **Pastikan Pengujian Lolos Sebelum Pull Request**:
   - Backend: `pytest -v`
   - Frontend: `cd web && npm run lint && npm run typecheck && npm run test && npm run build`
4. **Kirim Pull Request** dengan deskripsi perubahan yang jelas, termasuk kasus uji baru jika menambah aturan konsistensi atau parser dokumen.

## Ide Pengembangan Lanjutan (Backlog Open Source)
- Dukungan OCR otomatis (mis. Tesseract / PaddleOCR) untuk PDF hasil scan tanpa *text layer*.
- Ekspor laporan audit konsistensi langsung ke format PDF.
- Penambahan aturan heuristik domain khusus (hukum, kedokteran, tarbiyah, teknik).
- Perbandingan antarversi dokumen (`v1` vs `v2`) secara visual di halaman Laporan.
