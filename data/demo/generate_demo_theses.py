from __future__ import annotations

from pathlib import Path

import docx
import fitz

DEMO_DIR = Path(__file__).resolve().parent


def _build_docx(filename: str, blocks: list[tuple[str, str | None]]) -> Path:
    doc = docx.Document()
    for text, style in blocks:
        if style:
            doc.add_heading(text, level=1 if style == "Heading 1" else 2)
        else:
            doc.add_paragraph(text)
    out = DEMO_DIR / filename
    doc.save(str(out))
    return out


def _build_pdf_from_pages(filename: str, pages_text: list[str]) -> Path:
    pdf = fitz.open()
    for page_text in pages_text:
        page = pdf.new_page(width=595, height=842)
        rect = fitz.Rect(50, 50, 545, 792)
        page.insert_textbox(rect, page_text, fontsize=11, fontname="helv")
    out = DEMO_DIR / filename
    pdf.save(str(out))
    pdf.close()
    return out


def generate_all_demo_documents() -> list[Path]:
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []

    # 1. Skripsi Inkonsisten (sesuai contoh BLUEPRINT.md bagian 1.3 & 8)
    inconsistent_blocks: list[tuple[str, str | None]] = [
        ("Judul: Analisis Sentimen Pengguna Aplikasi E-Commerce Menggunakan Algoritma Naive Bayes", "Heading 1"),
        ("BAB I PENDAHULUAN", "Heading 1"),
        ("1.1 Latar Belakang", "Heading 2"),
        (
            "Perkembangan aplikasi e-commerce di Indonesia mendorong jutaan pengguna menyampaikan opini melalui ulasan digital. "
            "Namun jumlah ulasan yang besar menyulitkan pengembang memahami kecenderungan sentimen positif maupun negatif secara manual. "
            "Oleh karena itu diperlukan pendekatan klasifikasi otomatis berbasis pemrosesan bahasa alami untuk memetakan opini pengguna.",
            None,
        ),
        ("1.2 Rumusan Masalah", "Heading 2"),
        (
            "1. Bagaimana sentimen pengguna terhadap layanan aplikasi e-commerce berdasarkan ulasan pengguna?\n"
            "2. Bagaimana tingkat akurasi algoritma Naive Bayes dalam mengklasifikasikan sentimen ulasan aplikasi?",
            None,
        ),
        ("1.3 Tujuan Penelitian", "Heading 2"),
        (
            "1. Mengukur tingkat kepuasan pengguna melalui survei kuesioner langsung kepada responden.\n"
            "2. Mengevaluasi performa algoritma Naive Bayes pada data sentimen pengguna.",
            None,
        ),
        ("1.4 Batasan Masalah", "Heading 2"),
        (
            "Penelitian ini dibatasi pada ulasan berbahasa Indonesia aplikasi e-commerce X di Google Play Store periode Januari hingga Juni 2026 "
            "dengan dua kelas sentimen yaitu positif dan negatif.",
            None,
        ),
        ("BAB II TINJAUAN PUSTAKA", "Heading 1"),
        ("2.1 Landasan Teori", "Heading 2"),
        (
            "Analisis sentimen merupakan cabang Natural Language Processing yang mengidentifikasi polaritas opini dalam teks. "
            "Naive Bayes Classifier menggunakan teorema Bayes dengan asumsi independensi fitur kata (TF-IDF).",
            None,
        ),
        ("BAB III METODOLOGI PENELITIAN", "Heading 1"),
        ("3.1 Metode Penelitian", "Heading 2"),
        (
            "Penelitian ini menggunakan pendekatan kuantitatif eksperimental dengan mengumpulkan review pengguna dari Google Play Store "
            "secara otomatis menggunakan teknik web scraping.",
            None,
        ),
        ("3.2 Variabel Penelitian", "Heading 2"),
        ("Variabel bebas adalah teks ulasan pengguna setelah preprocessing TF-IDF, dan variabel terikat adalah label sentimen positif atau negatif.", None),
        ("3.3 Instrumen Penelitian", "Heading 2"),
        ("Instrumen yang digunakan adalah skrip Python scraper ulasan Google Play Store dan pipeline klasifikasi scikit-learn.", None),
        ("3.4 Teknik Pengumpulan Data", "Heading 2"),
        ("Data dikumpulkan melalui scraping 5.000 ulasan aplikasi pada Google Play Store tanpa menyebarkan kuesioner survei.", None),
        ("3.5 Teknik Analisis Data", "Heading 2"),
        ("Tahapan analisis meliputi case folding, tokenizing, stopword removal, pembobotan TF-IDF, dan klasifikasi sentimen menggunakan Naive Bayes.", None),
        ("BAB IV HASIL DAN PEMBAHASAN", "Heading 1"),
        ("4.1 Hasil Penelitian", "Heading 2"),
        (
            "Model Naive Bayes memperoleh akurasi sebesar 86,4% pada data uji ulasan Google Play Store dengan dominasi sentimen positif sebesar 62%.",
            None,
        ),
        ("BAB V PENUTUP", "Heading 1"),
        ("5.1 Kesimpulan", "Heading 2"),
        (
            "Algoritma Naive Bayes berhasil mencapai akurasi 86,4% pada klasifikasi ulasan Google Play Store. "
            "Kesimpulan ini belum membahas hasil pengukuran kepuasan melalui survei responden.",
            None,
        ),
    ]
    created.append(_build_docx("skripsi_inkonsisten_sentimen.docx", inconsistent_blocks))
    created.append(
        _build_pdf_from_pages(
            "skripsi_inkonsisten_sentimen.pdf",
            [
                "\n".join(t for t, _ in inconsistent_blocks[:11]),
                "\n".join(t for t, _ in inconsistent_blocks[11:19]),
                "\n".join(t for t, _ in inconsistent_blocks[19:]),
            ],
        )
    )

    # 2. Skripsi Konsisten
    consistent_blocks: list[tuple[str, str | None]] = [
        ("Judul: Analisis Sentimen Ulasan Aplikasi E-Commerce di Google Play Store Menggunakan Naive Bayes", "Heading 1"),
        ("BAB I PENDAHULUAN", "Heading 1"),
        ("1.1 Latar Belakang", "Heading 2"),
        (
            "Ulasan pengguna di Google Play Store mencerminkan pengalaman nyata pengguna terhadap aplikasi e-commerce. "
            "Volume ulasan yang mencapai ribuan komentar per minggu membutuhkan klasifikasi sentimen otomatis agar tim produk dapat mengidentifikasi keluhan.",
            None,
        ),
        ("1.2 Rumusan Masalah", "Heading 2"),
        (
            "1. Bagaimana distribusi sentimen positif dan negatif pada ulasan aplikasi e-commerce di Google Play Store?\n"
            "2. Berapa tingkat akurasi algoritma Naive Bayes dalam mengklasifikasikan sentimen ulasan tersebut?",
            None,
        ),
        ("1.3 Tujuan Penelitian", "Heading 2"),
        (
            "1. Memetakan distribusi sentimen positif dan negatif berdasarkan ulasan pengguna di Google Play Store.\n"
            "2. Mengukur tingkat akurasi algoritma Naive Bayes pada klasifikasi sentimen ulasan Google Play Store.",
            None,
        ),
        ("1.4 Batasan Masalah", "Heading 2"),
        (
            "Data penelitian terbatas pada 5.000 ulasan berbahasa Indonesia di Google Play Store untuk aplikasi e-commerce X dengan label positif dan negatif.",
            None,
        ),
        ("BAB II TINJAUAN PUSTAKA", "Heading 1"),
        ("2.1 Landasan Teori", "Heading 2"),
        ("Analisis sentimen menggunakan TF-IDF dan Multinomial Naive Bayes untuk mengklasifikasikan teks ulasan berbahasa Indonesia.", None),
        ("BAB III METODOLOGI PENELITIAN", "Heading 1"),
        ("3.1 Metode Penelitian", "Heading 2"),
        ("Penelitian kuantitatif eksperimental ini mengumpulkan ulasan aplikasi e-commerce dari Google Play Store dan mengklasifikasikannya dengan Naive Bayes.", None),
        ("3.2 Variabel Penelitian", "Heading 2"),
        ("Variabel bebas berupa fitur teks TF-IDF ulasan Google Play Store dan variabel terikat berupa kelas sentimen positif/negatif.", None),
        ("3.3 Instrumen Penelitian", "Heading 2"),
        ("Instrumen penelitian terdiri atas modul python google-play-scraper, kamus stopword Sastrawi, dan MultinomialNB scikit-learn.", None),
        ("3.4 Teknik Pengumpulan Data", "Heading 2"),
        ("Pengumpulan data dilakukan dengan mengambil 5.000 ulasan berbahasa Indonesia dari Google Play Store melalui skrip scraper.", None),
        ("3.5 Teknik Analisis Data", "Heading 2"),
        ("Data teks dibersihkan, diubah ke vektor TF-IDF, dibagi 80:20, lalu dianalisis dengan algoritma Naive Bayes dan confusion matrix.", None),
        ("BAB IV HASIL DAN PEMBAHASAN", "Heading 1"),
        ("4.1 Hasil Penelitian", "Heading 2"),
        (
            "Distribusi ulasan menunjukkan 64% sentimen positif dan 36% sentimen negatif. "
            "Evaluasi model Multinomial Naive Bayes menghasilkan akurasi 88,2%, precision 0,87, dan recall 0,89.",
            None,
        ),
        ("BAB V PENUTUP", "Heading 1"),
        ("5.1 Kesimpulan", "Heading 2"),
        (
            "1. Ulasan pengguna aplikasi e-commerce di Google Play Store didominasi sentimen positif sebesar 64% dan negatif 36%.\n"
            "2. Algoritma Naive Bayes mencapai akurasi 88,2% dalam mengklasifikasikan sentimen ulasan tersebut.",
            None,
        ),
    ]
    created.append(_build_docx("skripsi_konsisten_sentimen.docx", consistent_blocks))

    # 3. Proposal Tanpa Bab IV dan Bab V
    proposal_blocks = inconsistent_blocks[:22]
    created.append(_build_docx("proposal_tanpa_bab4_5.docx", proposal_blocks))

    # 4. Dokumen dengan format heading non-standar (tanpa BAB I / II / III)
    nonstandard_blocks: list[tuple[str, str | None]] = [
        ("Judul Penelitian: Sistem Rekomendasi Buku Perpustakaan Berbasis Content-Based Filtering", None),
        ("Latar Belakang", None),
        ("Mahasiswa sering kesulitan menemukan buku referensi yang relevan di katalog perpustakaan digital karena jumlah koleksi sangat besar.", None),
        ("Rumusan Masalah", None),
        ("Bagaimana merancang sistem rekomendasi buku berbasis kemiripan sinopsis menggunakan TF-IDF dan cosine similarity?", None),
        ("Tujuan Penelitian", None),
        ("Membangun dan mengevaluasi sistem rekomendasi buku berbasis TF-IDF dan cosine similarity.", None),
        ("Batasan Masalah", None),
        ("Koleksi dibatasi pada 1.200 judul buku Teknik Informatika berbahasa Indonesia.", None),
        ("Metode Penelitian", None),
        ("Penelitian ini menerapkan ekstraksi fitur TF-IDF pada sinopsis buku dan menghitung cosine similarity antar dokumen buku.", None),
        ("Teknik Pengumpulan Data", None),
        ("Data katalog dan sinopsis 1.200 buku diambil dari database perpustakaan kampus.", None),
        ("Teknik Analisis Data", None),
        ("Evaluasi sistem rekomendasi menggunakan Precision@5 dan Recall@5 terhadap data relevansi pustakawan.", None),
    ]
    created.append(_build_docx("skripsi_heading_nonstandar.docx", nonstandard_blocks))

    # 5. Rumusan masalah tidak terjawab oleh tujuan
    unanswered_rq_blocks: list[tuple[str, str | None]] = [
        ("Judul: Prediksi Kelulusan Tepat Waktu Mahasiswa Menggunakan Random Forest", "Heading 1"),
        ("BAB I PENDAHULUAN", "Heading 1"),
        ("1.1 Latar Belakang", "Heading 2"),
        ("Ketepatan waktu kelulusan mahasiswa menjadi indikator penting mutu program studi.", None),
        ("1.2 Rumusan Masalah", "Heading 2"),
        (
            "1. Faktor akademik apa saja yang paling berpengaruh terhadap kelulusan tepat waktu?\n"
            "2. Bagaimana performa algoritma Random Forest dalam memprediksi kelulusan tepat waktu?\n"
            "3. Bagaimana rancangan antarmuka web untuk menampilkan hasil prediksi kepada dosen wali?",
            None,
        ),
        ("1.3 Tujuan Penelitian", "Heading 2"),
        ("1. Mengukur akurasi algoritma Random Forest dalam memprediksi kelulusan mahasiswa.", None),
        ("1.4 Batasan Masalah", "Heading 2"),
        ("Dataset menggunakan data IPK dan SKS semester 1–4 mahasiswa angkatan 2021–2023.", None),
        ("BAB III METODOLOGI PENELITIAN", "Heading 1"),
        ("3.1 Metode Penelitian", "Heading 2"),
        ("Model klasifikasi dilatih menggunakan Random Forest pada data akademik semester 1 hingga 4.", None),
    ]
    created.append(_build_docx("skripsi_rumusan_tak_terjawab.docx", unanswered_rq_blocks))

    return created


if __name__ == "__main__":
    files = generate_all_demo_documents()
    for f in files:
        print(f"Generated: {f}")
