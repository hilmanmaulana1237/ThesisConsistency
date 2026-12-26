<div align="center">

<img src="assets/banner.png" alt="Thesis Consistency Checker — Autonomous Thesis Consistency Analyzer" width="100%" />

<br />

<a href="#live-deployment--pwa">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&duration=3000&pause=1000&color=A78BFA&center=true&vCenter=true&width=780&height=54&lines=Thesis+Consistency+Checker%3A+Keep+Your+Research+Consistent;Autonomous+NLP+Agent+%7C+LangGraph+%2B+MiniLM+%2B+Gemini;9+Pemeriksaan+Konsistensi+(C01-C09)+Berbasis+Bukti;Progressive+Web+App+(PWA)+%26+Google+Colab+Ready" alt="Typing SVG" />
</a>

<br /><br />

![Release](https://img.shields.io/badge/Release-v1.0.0-8B5CF6?style=for-the-badge&logo=github&logoColor=white)
![Deployed](https://img.shields.io/badge/Deployed-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge&logo=opensourceinitiative&logoColor=white)
![PWA](https://img.shields.io/badge/PWA-Installable-5A0FC8?style=for-the-badge&logo=pwa&logoColor=white)
![React](https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TanStack](https://img.shields.io/badge/TanStack_Start-272861?style=for-the-badge&logo=reactrouter&logoColor=white)
![Tailwind](https://img.shields.io/badge/Tailwind_v4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-12_Nodes-6366F1?style=for-the-badge)
![Gemini](https://img.shields.io/badge/Google_Gemini-3.5_Flash_Lite-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)

<br />

[**Developer**](#developer--pembimbing) &nbsp;•&nbsp;
[**Latar Belakang**](#business-understanding) &nbsp;•&nbsp;
[**Fitur & C01–C09**](#fitur--matriks-konsistensi) &nbsp;•&nbsp;
[**Arsitektur**](#software-architecture) &nbsp;•&nbsp;
[**Evaluasi**](#evaluasi--pengujian) &nbsp;•&nbsp;
[**Live App**](#live-deployment--pwa) &nbsp;•&nbsp;
[**Google Colab**](#jalankan-penuh-via-google-colab-uas-edition) &nbsp;•&nbsp;
[**Cara Menjalankan**](#menjalankan-secara-lokal) &nbsp;•&nbsp;
[**Open Source**](#open-source--kontribusi)

<br />

<a href="https://thesisconsistency.vercel.app/">
  <img src="https://img.shields.io/badge/Live_App-Buka_di_Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white" alt="Buka Aplikasi Live di Vercel" />
</a>
&nbsp;&nbsp;
<a href="https://colab.research.google.com/drive/1z9UpXtcANavkA-hiDJCCQ-tVS6wZ-9kv?usp=sharing">
  <img src="https://img.shields.io/badge/Google_Colab-Buka_Demo_Langsung-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white" alt="Coba Demo di Google Colab" />
</a>

</div>

<br />

# Developer & Pembimbing

![Author](https://img.shields.io/badge/Developer-Hilman%20Maulana-6366F1)
![Course](https://img.shields.io/badge/Mata%20Kuliah-Natural%20Language%20Processing%20(UAS)-272861)

<div align="center">

<table>
  <tr>
    <td align="center" valign="top" width="260">
      <img src="assets/hilman.png" width="136" alt="Hilman Maulana" />
      <br />
      <sup><b>Hilman Maulana</b></sup>
      <br />
      <img src="https://img.shields.io/badge/NIM-1237050020-272861" alt="1237050020" />
      <br />
      <sub><i>Creator &amp; Lead Developer</i></sub>
    </td>
  </tr>
</table>

<br />

[Teknik Informatika](http://if.uinsgd.ac.id/) · [UIN Sunan Gunung Djati Bandung](https://uinsgd.ac.id/)

<br />

### Dosen Pembimbing / Pengampu

<img src="assets/dian-saadillah-maylawati.png" width="136" alt="Dian Sa'adillah Maylawati, S.Kom., M.T., Ph.D." />

<br />

**Ibu Dian Sa'adillah Maylawati, S.Kom., M.T., Ph.D.**

<a href="https://scholar.google.com/citations?hl=en&user=0yCYlb4AAAAJ">
  <img src="https://img.shields.io/badge/Google_Scholar-Dian_Sa'adillah_Maylawati%2C_S.Kom.%2C_M.T.%2C_Ph.D.-4285F4?style=flat&logo=googlescholar&logoColor=white" alt="Google Scholar — Dian Sa'adillah Maylawati, S.Kom., M.T., Ph.D." />
</a>

</div>

---

# Business Understanding

![Schedule](https://img.shields.io/badge/Schedule-Desember%202026-10B981)
![Domain](https://img.shields.io/badge/Domain-Higher%20Education%20%2F%20Academic%20NLP-6366F1)

## Latar Belakang Masalah

Mahasiswa tingkat akhir yang menyusun skripsi atau Tugas Akhir sering mengalami **ketidakkonsistenan logis internal** antarbagian penelitian yang tidak disadari—misalnya rumusan masalah yang tidak seluruhnya dijawab oleh tujuan penelitian, tujuan penelitian yang menyebut survei kuesioner sementara metodologi menggunakan *web scraping*, atau kesimpulan yang belum menjawab seluruh tujuan pada Bab I.

**Thesis Consistency Checker** hadir sebagai **Autonomous NLP Agent** dengan antarmuka **Progressive Web App (PWA)** yang secara otonom membaca dokumen skripsi (`.pdf` / `.docx`), mengekstrak struktur bab dan profil penelitian, mengambil bukti relevan dari **ChromaDB** menggunakan embedding lokal **Multilingual MiniLM**, melakukan analisis konsistensi melalui alur **LangGraph** + **Google Gemini API**, memvalidasi kutipan bukti agar bebas halusinasi, dan menyusun daftar tugas revisi yang dapat dilacak.

> **Batasan Penting:** Thesis Consistency Checker berfokus pada **konsistensi logis internal antarbagian dalam satu dokumen**, **bukan** pendeteksi plagiarisme, bukan penilai kebenaran ilmiah eksternal, dan tidak mengubah isi dokumen skripsi mahasiswa secara otomatis.

## Identifikasi Masalah

1. **Ketidakselarasan Lintas Bab**: Sulit menjaga kesesuaian judul, latar belakang, rumusan masalah, tujuan, batasan, metodologi, teknik analisis, hasil, dan kesimpulan di dokumen puluhan halaman.
2. **Format Kampus Beragam**: Dokumen skripsi/proposal memiliki variasi heading, halaman sampul, Daftar Isi (`...`), Daftar Tabel, dan Daftar Pustaka yang sering membingungkan parser biasa.
3. **Risiko Halusinasi LLM Umum**: Chatbot biasa dapat menuduh ketidakkonsistenan tanpa bukti nyata atau hanya mengandalkan kemiripan kata (*cosine similarity*).
4. **Kebutuhan Akses Praktis**: Mahasiswa membutuhkan antarmuka *mobile-first* yang dapat diinstal sebagai **PWA** maupun notebook **Google Colab** untuk eksperimen cepat.

---

# Fitur & Matriks Konsistensi

![Checks](https://img.shields.io/badge/Consistency_Checks-C01_to_C09-8B5CF6)
![Embedding](https://img.shields.io/badge/Local_Embedding-Multilingual_MiniLM_(384d)-009688)

## Fitur Utama Aplikasi PWA

1. **Dashboard (`/`)**: Menampilkan statistik aktual dari SQLite (jumlah proyek, dokumen, tugas revisi aktif, serta ringkasan audit terakhir) dan pintasan cepat 2×2.
2. **Proyek Skripsi (`/projects`)**: Membuat dan menghapus proyek, mengelola versi dokumen (`v1`, `v2`, ...), serta memantau riwayat audit.
3. **Analisis Dokumen (`/analysis`)**: Unggah PDF/DOCX atau muat dokumen demo sintetis; deteksi bab dan halaman otomatis (mengabaikan Daftar Isi, tabel, serta inisial penulis), deteksi PDF hasil *scan* tanpa *text layer*, ekstraksi **Profil Penelitian JSON** (24 field), dan eksekusi audit LangGraph 12 node.
4. **Laporan Konsistensi (`/report`)**: Ringkasan status (`CONSISTENT`, `NEEDS_REVIEW`, `INCONSISTENT`, `INSUFFICIENT_EVIDENCE`), filter status, penampil kutipan bukti Bagian A & Bagian B, alasan temuan, rekomendasi, serta ekspor ke **Markdown** dan **JSON**.
5. **Pelacak Revisi (`/revisions`)**: Mengubah temuan bermasalah menjadi daftar pekerjaan revisi interaktif (`pending`, `in_progress`, `completed`) dengan bilah progres.
6. **Tanya AI Skripsi (`/chat`)**: Asisten sadar-dokumen berbahasa Indonesia menggunakan **Gemini Function Calling** ke tools resmi Thesis Consistency Checker (`get_research_profile`, `retrieve_section_evidence`, `get_consistency_report`, `compare_sections`).

## Matriks 9 Pemeriksaan Konsistensi (`C01`–`C09`)

| ID | Bagian A | Bagian B | Fokus Pemeriksaan |
| :--- | :--- | :--- | :--- |
| `C01` | Judul | Batasan Masalah | Apakah ruang lingkup sesuai judul penelitian? |
| `C02` | Latar Belakang | Rumusan Masalah | Apakah masalah didukung argumen latar belakang? |
| `C03` | Rumusan Masalah | Tujuan Penelitian | Apakah setiap pertanyaan memiliki tujuan yang sesuai? |
| `C04` | Tujuan Penelitian | Metodologi | Apakah metode mampu mencapai seluruh tujuan? |
| `C05` | Batasan Masalah | Metodologi | Apakah metodologi tetap berada dalam batasan penelitian? |
| `C06` | Variabel Penelitian | Instrumen Penelitian | Apakah variabel dapat diukur oleh instrumen yang dijelaskan? |
| `C07` | Pengumpulan Data | Analisis Data | Apakah data yang dikumpulkan sesuai teknik analisis? |
| `C08` | Tujuan Penelitian | Hasil Penelitian | Apakah hasil menjawab tujuan? *(khusus jika Bab IV tersedia)* |
| `C09` | Tujuan Penelitian | Kesimpulan | Apakah kesimpulan menjawab tujuan? *(khusus jika Bab V tersedia)* |

---

# Software Architecture

![Tech Stack](https://img.shields.io/badge/Tech-React%2019%20%7C%20TanStack%20Start%20%7C%20FastAPI%20%7C%20LangGraph%20%7C%20ChromaDB%20%7C%20Gemini-6366F1)

```mermaid
flowchart LR
    U["PWA Browser (Dashboard, Proyek, Analisis, Laporan, Revisi, Tanya AI)"] -->|"Same-Origin /api/*"| W["TanStack Start Proxy + Service Worker (sw.js)"]
    W -->|"HTTP /v1/*"| A["FastAPI Backend (api/server.py)"]
    A --> G["LangGraph Workflow (12 Node)"]
    G --> P["Parser PDF/DOCX (PyMuPDF & python-docx)"]
    G --> C["ChromaDB + Multilingual MiniLM (Lokal)"]
    G --> L["Google Gemini API (gemini-3.5-flash-lite + Pydantic JSON)"]
    G --> V["Evidence Validator (Verifikasi Kutipan Verbatim)"]
    V --> S["SQLite (SQLAlchemy ORM)"]
```

- **Frontend PWA (`web/`)**: React 19, TypeScript, TanStack Start/Router, Tailwind CSS v4, Service Worker (`public/sw.js`), Web App Manifest (`public/manifest.webmanifest`).
- **Backend & Agent (`api/`, `agents/`, `core/`, `tools/`)**: Python `3.13`, FastAPI, Uvicorn, LangGraph (`StateGraph` 12 node), PyMuPDF, `python-docx`, Pydantic v2, SQLAlchemy + SQLite.
- **Model AI & Retrieval (`models/`, `vectorstore/`)**:
  - LLM Reasoning & Function Calling: **Google Gemini** (`gemini-3.5-flash-lite` via SDK resmi `google-genai`).
  - Embedding Lokal & Vector Store: **`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`** (384 dimensi) + **ChromaDB** persisten terisolasi per `project_id` dan `document_id`.

---

# Evaluasi & Pengujian

![Python Tests](https://img.shields.io/badge/Pytest-10%2F10_Passed-10B981)
![Web Tests](https://img.shields.io/badge/Vitest-4%2F4_Passed-10B981)
![Lint & Typecheck](https://img.shields.io/badge/ESLint_%26_TSC-0_Errors-10B981)

| Pengujian / Verifikasi | Hasil Terverifikasi |
| :--- | :--- |
| **Backend Python (`pytest -v`)** | **10/10 PASS** (`test_document_parser.py`, `test_consistency_engine.py`, `test_evidence_validator.py`, `test_agent_workflow.py` termasuk uji proposal PDF nyata 44 halaman) |
| **Frontend PWA (`lint`, `typecheck`, `vitest`, `build`)** | `eslint` **0 error** · `tsc --noEmit` **0 error** · `vitest` **4/4 PASS** · produksi Nitro build lulus |
| **Uji Live Skripsi Inkonsisten (`skripsi_inkonsisten_sentimen.docx`)** | `COMPLETED` · 9 pemeriksaan (`C03`, `C04`, `C08`, `C09` terdeteksi `INCONSISTENT`), 8 tugas revisi terbuat, Assistant memanggil tools resmi |
| **Uji Live Skripsi Konsisten (`skripsi_konsisten_sentimen.docx`)** | `COMPLETED` · 9/9 pemeriksaan berstatus `CONSISTENT`, 0 tugas revisi |
| **Uji Browser Live Chrome (`Draft_HilmanMaulana.pdf`, 44 hlm)** | 40/40 request HTTP 200 · 0 JS console error · 12 node LangGraph selesai · 112 chunk terindeks · 7/7 pemeriksaan Bab I–III berstatus `CONSISTENT` |

---

# Live Deployment & PWA

Aplikasi web **Thesis Consistency Checker** telah di-deploy dan dapat diakses langsung secara online:

- **Live Web App (Vercel)**: [**https://thesisconsistency.vercel.app/**](https://thesisconsistency.vercel.app/)
- Dapat langsung dibuka melalui browser desktop maupun mobile, serta dipasang sebagai **Progressive Web App (PWA)** melalui opsi **Install App / Add to Home Screen**.

---

# Jalankan Penuh via Google Colab (UAS Edition)

Ingin menjalankan **sistem penuh Thesis Consistency Checker** langsung di Google Colab dengan **upload file `.pdf` / `.docx` Anda sendiri** tanpa instalasi lokal? Gunakan notebook lengkap berikut:

- **Open In Colab (Dari Repo GitHub)**: [**Buka Notebook Penuh di Google Colab**](https://colab.research.google.com/github/hilmanmaulana1237/ThesisConsistency/blob/main/notebooks/Thesis_Consistency_Checker_Colab.ipynb)
- **Live Google Colab Link**: [**Buka Link Google Colab**](https://colab.research.google.com/drive/1z9UpXtcANavkA-hiDJCCQ-tVS6wZ-9kv?usp=sharing)
- **File Notebook Lokal**: [notebooks/Thesis_Consistency_Checker_Colab.ipynb](notebooks/Thesis_Consistency_Checker_Colab.ipynb)
- Menjalankan **repositori penuh** dalam 9 langkah terstruktur: *clone* repo & install dependensi (`opentelemetry` pin aman) → konfigurasi `GEMINI_API_KEY`, SQLite, & MiniLM ChromaDB → **upload `.pdf`/`.docx`** + layout-aware parser & Profil Penelitian JSON → koreksi pemetaan bab manual → eksekusi **LangGraph 12 node (`C01`–`C09`)** → kartu laporan berbasis bukti & unduh Markdown/JSON → pelacak tugas revisi interaktif → **Tanya AI Function Calling** → verifikasi `pytest`.
- **Tips Google Colab**: Simpan `GEMINI_API_KEY` pada menu **Secrets (ikon kunci)** di sidebar kiri Colab agar lebih aman.

---

# Menjalankan Secara Lokal

### 1. Persiapan Environment & API Key

```powershell
git clone <url-repositori-anda>
cd "UAS NLP"
Copy-Item .env.example .env
```

Isi `GEMINI_API_KEY` dan `GEMINI_CHAT_MODEL=gemini-3.5-flash-lite` di file `.env`. Anda dapat memperoleh API key gratis/berbayar melalui [Google AI Studio](https://aistudio.google.com/).

### 2. Setup Backend Python & Data Demo

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe data\demo\generate_demo_theses.py
```

### 3. Setup Frontend PWA (`web/`)

```powershell
cd web
npm install
npm run build
cd ..
```

### 4. Jalankan Aplikasi (2 Terminal)

```powershell
# Terminal 1 — Backend FastAPI + LangGraph (port 8000)
.\.venv\Scripts\python.exe app.py

# Terminal 2 — Frontend PWA (port 3000)
cd web
node .output/server/index.mjs
```

Buka **`http://127.0.0.1:3000`** di Chrome/Edge, lalu klik ikon **Install** pada bilah alamat untuk memasang **Thesis Consistency Checker** sebagai aplikasi **PWA**.

### 5. Menjalankan Pengujian Otomatis

```powershell
# Backend tests
.\.venv\Scripts\python.exe -m pytest -v

# Frontend checks & tests
cd web
npm run lint
npm run typecheck
npm run test
```

---

# Open Source & Kontribusi

Proyek ini bersifat **Open Source** di bawah lisensi [**MIT License**](LICENSE). Kontribusi dari komunitas akademik, mahasiswa, maupun pengembang sangat terbuka!

- Baca panduan lengkap di [**CONTRIBUTING.md**](CONTRIBUTING.md).
- Laporkan bug atau usulkan fitur melalui [Issue Templates](.github/ISSUE_TEMPLATE/).
- Cek struktur modul inti:
  - [`agents/`](agents/) — orkestrasi LangGraph 12 node & asisten function calling
  - [`core/`](core/) — parser PDF/DOCX, ekstraktor bab otomatis, engine konsistensi, validator bukti, generator laporan
  - [`models/`](models/) — klien Gemini terpusat, MiniLM embedding lokal, skema Pydantic
  - [`database/`](database/) & [`vectorstore/`](vectorstore/) — SQLite ORM & ChromaDB
  - [`web/`](web/) — Progressive Web App (React + TanStack Start + Tailwind v4 + Service Worker)

---

# Privasi & Batasan Sistem

- **Privasi & Kontrol Biaya**: Dokumen diparsing secara lokal terlebih dahulu; hanya ringkasan terstruktur dan potongan bukti relevan dari ChromaDB yang dikirim ke Google Gemini API.
- **Keamanan Kredensial**: `GEMINI_API_KEY` hanya disimpan pada `.env` backend, tidak dikirim ke browser, dan tidak disimpan di SQLite.
- **Keterbatasan**: Memerlukan koneksi internet untuk inferensi Gemini API; PDF hasil *scan* gambar tanpa *text layer* membutuhkan proses OCR eksternal terlebih dahulu; seluruh temuan bersifat indikasi untuk ditinjau mahasiswa.

---

<div align="center">

_Dikembangkan secara open-source oleh **Hilman Maulana** (`1237050020`) sebagai proyek **Natural Language Processing** di bawah bimbingan **Ibu Dian Sa'adillah Maylawati, S.Kom., M.T., Ph.D.** — Teknik Informatika, UIN Sunan Gunung Djati Bandung (2026)._

</div>
