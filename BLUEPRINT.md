# **1. Blueprint proyek**

## **Identitas proyek**

| Komponen            | Spesifikasi                           |
| ------------------- | ------------------------------------- |
| Nama                | Thesis Consistency Checker            |
| Nama produk         | THESIS CONSISTENCY CHECKER                        |
| Jenis               | Autonomous NLP Agent                  |
| Domain              | Higher Education / Academic Research  |
| Target pengguna     | Mahasiswa yang mengerjakan skripsi/TA |
| Bahasa utama        | Indonesia                             |
| Bahasa implementasi | Python                                |
| Model utama         | Qwen3 4B (lokal)                      |
| Model embedding     | paraphrase-multilingual-MiniLM-L12-v2 |
| Agent orchestration | LangGraph                             |
| Interface           | Streamlit                             |
| Penyimpanan         | SQLite + ChromaDB                     |

Nama produk yang saya sarankan adalah **THESIS CONSISTENCY CHECKER — Autonomous Thesis Consistency Analyzer**.

## **1.1 Tujuan utama**

Membangun NLP Agent yang mampu menganalisis konsistensi internal dokumen skripsi mahasiswa dengan membandingkan keterkaitan antarbagian penelitian.

Sistem harus mampu mengidentifikasi apakah:

- Judul penelitian sesuai dengan rumusan masalah.
- Latar belakang mendukung rumusan masalah.
- Rumusan masalah sesuai dengan tujuan penelitian.
- Tujuan penelitian sesuai dengan metode penelitian.
- Metode penelitian sesuai dengan jenis data dan teknik analisis.
- Hasil dan kesimpulan menjawab tujuan penelitian (untuk skripsi yang sudah memiliki Bab IV dan V).

**Penting:** sistem ini bukan pemeriksa kebenaran ilmiah dan bukan pendeteksi plagiarisme. Fokusnya adalah konsistensi logis antarbagian dalam satu dokumen. Agent tidak boleh menganggap hasil similarity sebagai bukti bahwa dua bagian konsisten atau tidak konsisten.

## **1.2 Fitur yang wajib dibuat**

Saya sarankan hanya lima fitur utama agar implementasinya selesai, tetapi tetap terlihat sebagai produk NLP Agent yang serius.

[Noevex.AI — The Science of Rank](https://images.openai.com/static-rsc-4/PnQEGtol74GTpQJCRBiZngV28R_fCu2pi4m2O3OfMJSJb2NZS8HhIvv-xEYhZu5rXd-gvz_YNDbyCsJr1S0cgvXl1MA9NF6MjWhHW4WBvCRqAEYDbPO-h9MujeFcyAS4yD8o3cYprsbQejVxjCktivi_-2EgwDd7_VLmS2sTdV8?purpose=inline)

**Fitur 1 — Thesis Document Parser**

Mengunggah dokumen PDF atau DOCX.

Sistem mengekstrak teks, mengenali struktur bab dan subbab, menyimpan nomor halaman jika tersedia, dan mengidentifikasi bagian penelitian.

[Martha IA - Redige ton memoire en moins d'une journee](https://images.openai.com/static-rsc-4/ZonG3u5cscyWniPt7PK569H2QQjTQ32nXCSKZRfIJ4M8kanjuSs0r6iINZAlr-oC2RE5Jf3paHQ93ZLzfA7ekF_HoLezrgfU0uicZMHyUsJtDB5NiNh5AqR_3o_L8vuDTEJ7J7mK16-1pMyvrw6MCQVysXUPkg2m8anJoQjVFOk?purpose=inline)

**Fitur 2 — Research Structure Extraction**

Agent mengekstrak informasi penelitian menjadi struktur terorganisasi:

- Judul penelitian.
- Latar belakang.
- Identifikasi masalah.
- Rumusan masalah.
- Tujuan penelitian.
- Batasan masalah.
- Landasan teori.
- Metodologi.
- Teknik pengumpulan data.
- Teknik analisis data.

[AI RFP Response Software: 10x Faster Responses](https://images.openai.com/static-rsc-4/4ZfxkeCiod8E1KvpgmrGZPjbEA1fnz069H6iYg0B6Xcj5RkP_A9aE1tpZRAI0dwvLlc32gN0Y6bwtMhneq7wiSkyXC_BXy95HhqMfx_cEcnSjubbX1c9q-sZUw25o8ZEEokFXBSB5L20WrUVvvwDnmPtrgrAPwl8hnbI2CW_AiI?purpose=inline)

**Fitur 3 — Autonomous Consistency Analysis**

Ini adalah fitur inti.

Agent menentukan pasangan bagian yang perlu diperiksa, mengambil bukti dari dokumen, melakukan analisis, lalu memberikan status konsistensi.

[Document Audit System | SolidReturn](https://images.openai.com/static-rsc-4/6IuNOOp47JdBBO58S3bxbwlx8VNiMm8ysVBiIKL3I0lLOGdBChrFefWqYpKftWJ4ukpht7krAne2S-xtB6o4Mk0OYTsNp5RCfl6mcpk-PEVImaie-uMFZIi1tC269OYykzj0Yd9tqcdAJgiNPK4o717lI2nEgHeA0akbwrPCdHU?purpose=inline)

**Fitur 4 — Evidence-Based Analysis Report**

Setiap temuan wajib memiliki:

- Bagian yang bermasalah.
- Kutipan bukti dari dokumen.
- Alasan ketidaksesuaian.
- Tingkat prioritas.
- Rekomendasi perbaikan.

[Pamer.in | DigiTA: Sistem Digital untuk Proses Bimbingan TA (Tugas AKhir)  yang Efisien berbasis Web](https://images.openai.com/static-rsc-4/wuT3Wydx4i6sPRYUef_5vEMjoz63CKufvp0HYtZSAhXMLStuFkIiJVrX__7e_eHwmXMBO_ewAexBdUKxsCLb1D07eqSbQ7ng2yfL4xD8z-82JZgvJoKFJXGZdPrR14FG1_xq3F7jl6ndU-MdppC3fS79NsXuCTGUYcdvkWXWtz4?purpose=inline)

**Fitur 5 — Revision Action Planner**

Agent mengubah temuan analisis menjadi daftar pekerjaan revisi yang bisa ditandai selesai, ditunda, atau ditinjau ulang.

## **1.3 Contoh cara kerja sistem**

Misalnya mahasiswa mengunggah skripsi berikut:

**Judul:**

"Analisis Sentimen Pengguna Aplikasi E-Commerce Menggunakan Algoritma Naive Bayes."

Di dalam dokumennya terdapat:

| Bagian            | Isi                                                  |
| ----------------- | ---------------------------------------------------- |
| Rumusan masalah   | Bagaimana sentimen pengguna terhadap aplikasi?       |
| Tujuan penelitian | Mengukur tingkat kepuasan pengguna melalui survei.   |
| Metode            | Mengumpulkan review pengguna dari Google Play Store. |
| Analisis          | Klasifikasi sentimen menggunakan Naive Bayes.        |

Agent menemukan potensi ketidaksesuaian antara tujuan dan metode.

**Contoh hasil audit**

Perlu ditinjau

**Temuan CONS-001**

KATEGORI: OBJECTIVE–METHODOLOGY ALIGNMENT

**Masalah yang ditemukan**

Tujuan penelitian menyebutkan pengukuran kepuasan pengguna melalui survei, sedangkan metode penelitian menjelaskan pengambilan ulasan pengguna dari Google Play Store dan klasifikasi sentimen.

**Bukti dokumen**

- Bab I – Tujuan Penelitian: "Mengukur tingkat kepuasan pengguna melalui survei."
- Bab III – Metode Penelitian: "Mengumpulkan review pengguna dari Google Play Store."

**Mengapa perlu ditinjau?**

Pengukuran kepuasan melalui survei dan analisis sentimen dari ulasan pengguna merupakan pendekatan pengumpulan data yang berbeda. Dokumen perlu menjelaskan apakah keduanya digunakan atau salah satunya merupakan metode utama.

**Rekomendasi**

Sesuaikan rumusan tujuan dengan metode yang benar-benar digunakan atau lengkapi metodologi apabila survei memang menjadi bagian penelitian.

Temuan adalah indikasi untuk ditinjau, bukan keputusan final bahwa penelitian salah.

Ini contoh yang bagus untuk presentasi karena dosen bisa melihat bahwa sistem tidak sekadar merangkum dokumen, tetapi menghubungkan dua bagian penelitian dan mengemukakan alasan serta bukti.

# **2. Arsitektur teknis sistem**

Arsitektur yang saya rekomendasikan adalah kombinasi NLP model, retrieval, rule-based validation, dan agent orchestration.

**Streamlit User Interface**

Upload dokumen · Audit · Laporan · Chat · Revisi

**Thesis Consistency Checker Agent — LangGraph**

Planner · Tool selection · State management · Review workflow

**Qwen3 4B**

Reasoning, extraction, analysis, report

**Multilingual MiniLM**

Embeddings dan semantic retrieval

**Analysis Tools**

Rules, comparison, validation

**Document Parser**

PDF, DOCX, headings, page mapping

**SQLite**

Projects, findings, revisions

**ChromaDB**

Document chunks dan embeddings

## **2.1 Pretrained model yang digunakan**

Saya memilih dua model dengan fungsi berbeda.

| Model                                                         | Fungsi                                                                                                                  |
| ------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `qwen3:4b`                                                    | Model bahasa utama untuk memahami instruksi, mengekstrak informasi, menganalisis keselarasan, dan menyusun rekomendasi. |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Mengubah teks menjadi embedding untuk mencari bagian dokumen yang relevan.                                              |

Qwen3 4B tersedia melalui Ollama dengan ukuran quantized Q4_K_M sekitar 2,6 GB. Model Qwen3 mendukung kemampuan multilingual dan penggunaan tools.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://ollama.com\&sz=32)

ollama.com+1



MiniLM multilingual menghasilkan embedding 384 dimensi dan dilatih untuk mendukung 50 lebih bahasa, termasuk bahasa Indonesia.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://huggingface.co\&sz=32)

Hugging Face+1



Untuk format output yang konsisten, gunakan structured output JSON dengan validasi Pydantic. Ollama mendukung JSON Schema pada parameter `format`.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://docs.ollama.com\&sz=32)

Ollama



**Cara menjalankannya:**

```bash
ollama pull qwen3:4b
ollama run qwen3:4b
```

Model embedding akan diunduh otomatis dari Hugging Face pada penggunaan pertama, lalu bisa disimpan di cache lokal.

## **2.2 Workflow agent**

Berikut workflow yang perlu diimplementasikan menggunakan LangGraph.

\#chatgpt-mermaid-\_r_p3\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_p3\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_p3\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_p3\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_p3\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p3\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_p3\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_p3\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_p3\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_p3\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_p3\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_p3\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p3\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p3\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_p3\_ p{margin:0;}#chatgpt-mermaid-\_r_p3\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p3\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p3\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p3\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_p3\_ .label text,#chatgpt-mermaid-\_r_p3\_ span{fill:rgb(237, 237, 237);color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p3\_ .node rect,#chatgpt-mermaid-\_r_p3\_ .node circle,#chatgpt-mermaid-\_r_p3\_ .node ellipse,#chatgpt-mermaid-\_r_p3\_ .node polygon,#chatgpt-mermaid-\_r_p3\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_p3\_ .rough-node .label text,#chatgpt-mermaid-\_r_p3\_ .node .label text,#chatgpt-mermaid-\_r_p3\_ .image-shape .label,#chatgpt-mermaid-\_r_p3\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_p3\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_p3\_ .rough-node .label,#chatgpt-mermaid-\_r_p3\_ .node .label,#chatgpt-mermaid-\_r_p3\_ .image-shape .label,#chatgpt-mermaid-\_r_p3\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_p3\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_p3\_ .root .anchor path{fill:rgb(175, 175, 175)!important;stroke-width:0;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p3\_ .arrowheadPath{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p3\_ .edgePath .path{stroke:rgb(175, 175, 175);stroke-width:1px;}#chatgpt-mermaid-\_r_p3\_ .flowchart-link{stroke:rgb(175, 175, 175);fill:none;}#chatgpt-mermaid-\_r_p3\_ .edgeLabel{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_p3\_ .edgeLabel p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_p3\_ .edgeLabel rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_p3\_ .labelBkg{background-color:rgba(0, 0, 0, 0.5);}#chatgpt-mermaid-\_r_p3\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_p3\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p3\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p3\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(48, 48, 48);border:1px solid rgba(255, 255, 255, 0.15);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_p3\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p3\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_p3\_ .icon-shape,#chatgpt-mermaid-\_r_p3\_ .image-shape{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_p3\_ .icon-shape p,#chatgpt-mermaid-\_r_p3\_ .image-shape p{background-color:rgb(0, 0, 0);padding:2px;}#chatgpt-mermaid-\_r_p3\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_p3\_ .image-shape .label rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_p3\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_p3\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_p3\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_p3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_p3\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_p3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_p3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p3\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_p3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p3\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-\_r_p3\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-\_r_p3\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_p3\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_p3\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-\_r_p3\_ .node rect,#chatgpt-mermaid-\_r_p3\_ .node circle,#chatgpt-mermaid-\_r_p3\_ .node ellipse,#chatgpt-mermaid-\_r_p3\_ .node polygon,#chatgpt-mermaid-\_r_p3\_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_p3\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_p3\_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_p3\_ .edgePaths .flowchart-link{stroke:rgb(175, 175, 175);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_p3\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p3\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}StartUpload ThesisParse PDF or DOCXExtract Chapter StructureExtract Research ProfileProfile Complete?Ask User to Confirm SectionsBuild Consistency ChecklistRetrieve Relevant EvidenceRun Rule-Based ChecksLLM Consistency AnalysisValidate Evidence and FindingsEvidence Sufficient?Mark as Insufficient EvidenceGenerate FindingsGenerate Audit ReportCreate Revision TasksSave to DatabaseEndNoYesNoYes

LangGraph cocok karena memungkinkan workflow berbentuk graph, menggabungkan node deterministik dan node berbasis LLM, serta menyimpan state proses.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://docs.langchain.com\&sz=32)

Docs by LangChain



**Catatan penting:** jangan membuat lima agent terpisah hanya untuk terlihat canggih. Satu agent utama dengan beberapa tools yang terdefinisi jelas sudah cukup. LangGraph menjadi pengatur alurnya.

## **2.3 Daftar tools yang harus dimiliki agent**

| Tool                          | Fungsi                                      |
| ----------------------------- | ------------------------------------------- |
| `parse_thesis_document`       | Membaca dokumen                             |
| `extract_research_profile`    | Mengambil struktur dan informasi penelitian |
| `retrieve_section_evidence`   | Mengambil bukti relevan                     |
| `compare_title_scope`         | Membandingkan judul dan batasan             |
| `compare_problem_objective`   | Memeriksa rumusan masalah dan tujuan        |
| `compare_objective_method`    | Memeriksa tujuan dan metode                 |
| `compare_method_analysis`     | Memeriksa metode dan teknik analisis        |
| `validate_finding_evidence`   | Memastikan temuan memiliki bukti            |
| `create_revision_task`        | Membuat pekerjaan revisi                    |
| `generate_consistency_report` | Menyusun laporan akhir                      |

# **3. Detail pemeriksaan konsistensi**

Ini bagian paling penting dari keseluruhan proyek. AI coding assistant harus memahami bahwa sistem ini bukan hanya mencari kata-kata yang mirip.

Thesis Consistency Checker harus menganalisis hubungan semantik dan logis antarbagian.

## **3.1 Matriks pemeriksaan**

| ID  | Bagian A                | Bagian B             | Yang diperiksa                                                 |
| --- | ----------------------- | -------------------- | -------------------------------------------------------------- |
| C01 | Judul                   | Batasan masalah      | Apakah ruang lingkup sesuai judul?                             |
| C02 | Latar belakang          | Rumusan masalah      | Apakah masalah didukung latar belakang?                        |
| C03 | Rumusan masalah         | Tujuan penelitian    | Apakah setiap pertanyaan memiliki tujuan yang sesuai?          |
| C04 | Tujuan penelitian       | Metodologi           | Apakah metode bisa mencapai tujuan?                            |
| C05 | Batasan masalah         | Metodologi           | Apakah metode tetap dalam ruang lingkup?                       |
| C06 | Variabel penelitian     | Instrumen penelitian | Apakah variabel dapat diukur dengan instrumen yang dijelaskan? |
| C07 | Teknik pengumpulan data | Teknik analisis data | Apakah data yang dikumpulkan sesuai dengan analisis?           |
| C08 | Tujuan penelitian       | Hasil penelitian     | Apakah hasil menjawab tujuan?                                  |
| C09 | Tujuan penelitian       | Kesimpulan           | Apakah kesimpulan menjawab tujuan?                             |

C08 dan C09 hanya dijalankan jika dokumen memang berisi Bab IV dan Bab V.

Jangan membuat temuan jika salah satu bagian tidak tersedia. Berikan status `INSUFFICIENT_EVIDENCE`.

## **3.2 Status hasil pemeriksaan**

Gunakan empat status berikut:

| Status                  | Makna                                                     |
| ----------------------- | --------------------------------------------------------- |
| `CONSISTENT`            | Ditemukan keselarasan berdasarkan bukti dokumen.          |
| `NEEDS_REVIEW`          | Ada indikasi ketidakjelasan atau potensi ketidaksesuaian. |
| `INCONSISTENT`          | Ditemukan pertentangan yang didukung bukti kuat.          |
| `INSUFFICIENT_EVIDENCE` | Informasi tidak cukup untuk menilai.                      |

Jangan menyamakan informasi yang tidak disebutkan dengan informasi yang bertentangan.

## **3.3 Format hasil analisis**

Setiap temuan wajib menghasilkan struktur seperti ini:

```json
{
  "finding_id": "C04-001",
  "category": "OBJECTIVE_METHODOLOGY",
  "status": "NEEDS_REVIEW",
  "severity": "MEDIUM",
  "title": "Potensi ketidaksesuaian tujuan dan metode",
  "section_a": {
    "name": "Tujuan Penelitian",
    "location": "Bab I",
    "evidence": "Mengukur tingkat kepuasan pengguna melalui survei."
  },
  "section_b": {
    "name": "Metode Penelitian",
    "location": "Bab III",
    "evidence": "Mengumpulkan ulasan pengguna dari Google Play Store."
  },
  "explanation": "Kedua bagian menggunakan pendekatan pengumpulan data yang berbeda dan perlu diperjelas hubungannya.",
  "recommendation": "Perjelas apakah survei juga dilakukan atau sesuaikan tujuan penelitian.",
  "needs_user_confirmation": true
}
```

Gunakan JSON Schema/Pydantic agar model tidak menghasilkan struktur yang berubah-ubah.

## **3.4 Prinsip analisis yang wajib dipatuhi**

Ada beberapa batasan penting yang harus dimasukkan ke prompt agent:

1. Semua tuduhan ketidaksesuaian harus menyertakan dua bukti dari dokumen jika memang membandingkan dua bagian.
2. Jangan membuat kutipan, nomor halaman, subbab, atau informasi yang tidak ada.
3. Jika PDF tidak memiliki ekstraksi halaman yang akurat, jangan mengarang nomor halaman.
4. Jangan memutuskan bahwa dua bagian tidak konsisten hanya karena cosine similarity rendah.
5. Perbedaan istilah tidak otomatis berarti perbedaan makna.
6. Ketika bukti tidak cukup, minta konfirmasi pengguna atau tandai sebagai `INSUFFICIENT_EVIDENCE`.
7. Agent hanya memberikan rekomendasi. Perubahan isi skripsi harus disetujui mahasiswa.

# **4. Desain aplikasi dan database**

## **4.1 Halaman aplikasi**

Saya menyarankan Streamlit dengan enam menu.

**01. Dashboard**

Wajib

[WebXL - High-Performance Web Development](https://images.openai.com/static-rsc-4/2zXYQVUujTlxQXP2iVJ8rUo1TttKR58XBs7MgPREJTJ_VpQEEA_SUIy-vi2UEXCPIS3zHHULL7EL2XBa-N3NmG0Wswbb9o6Ck1zpJV1jk5jWEF4g0ghUIehzHBiqkiqlAj1KhxyclhOBeyhsbP-dyEvipfX7Wl-49ih1O5iN-ss?purpose=inline)

[web-xl.com](https://web-xl.com/case-studies/academic-research-portal?utm_source=chatgpt.com)

Menampilkan jumlah proyek, dokumen, hasil audit terakhir, dan revisi yang belum selesai.

**02. My Thesis Projects**

[Construction Documents by Denys M. 🇺🇦 on Dribbble](https://images.openai.com/static-rsc-4/7EOLDBteNbtai_IFof9gDhDRShy_shobhUM06-b2-_IzdbK4zDcvUoEfs3VwVRvVHu62y-0n2y3qtyWNKBdcBVec2wm416vIg0hSpFWauPsOnTP48HTOqn9J4c4R_xe6iNgjqyd05kYVNHugfPFQgOcjkE5W6mkODr0nSfEeXGA?purpose=inline)

[dribbble.com](https://dribbble.com/shots/15784444-Construction-Documents?utm_source=chatgpt.com)

Membuat dan mengelola proyek skripsi.

**03. Document Analysis**

[RAG in practice: A product manager’s guide | by Somnath Biswas | Medium](https://images.openai.com/static-rsc-4/801T0tczfFewQsb-imfj-h0B0acUI_b9RQKyv-8D6rZTgTMTpJHFFh24X_5V5owHs_0pmiwGO9_dwRJo0HhrmI-xEPQwK1FUCoQ6NBh6AIIEgR8IyqVpAWNSscIbgtGWbmrs_Shnu-Zfl2iUBbiNjzhOEsseFLf-tOSaS8-6TaA?purpose=inline)

[somnath-biswas.medium.com](https://somnath-biswas.medium.com/rag-in-practice-a-product-managers-guide-b9a432927dbd?utm_source=chatgpt.com)

Upload dokumen dan mengonfirmasi hasil ekstraksi struktur bab.

**04. Consistency Report**

[Scanara AI | Devpost](https://images.openai.com/static-rsc-4/Lp5QymJyhuvesFQoUrqm6Ybyd01KlVywAvPCJPxIVUH4RT-J0XT0Yb1L8b9rEPBlroKNitjQ4RfGb2leU7nMa8pN0Tw7bO8-wKdQ8cNpQaxb-QAhsGj1ycbYbA_9uzfTsYVWY2W4i0zXEHaA0D93i2ozDKdLILSpZtRqE4INDfc?purpose=inline)

[devpost.com](https://devpost.com/software/scanara-ai?utm_source=chatgpt.com)

Melihat seluruh temuan, bukti, kategori, status, dan rekomendasi.

**05. Revision Tracker**

[Easytask - Collaborative Task Management Dashboard by Product SAAS for Cansaas on Dribbble](https://images.openai.com/static-rsc-4/j7yvoBj10qn8u4s8BzYgGOUNoxO4Zlqxm0WodCxk9LMY2rqskAGN02u8BGT_ayRqDkuNUr0so0Axa2dbrzgSHm_jr6cb2mT60I6erIHgpc14D3OCzy2iHfRxaoQfibMcJH0_rf2p5N4y_1Tfs3oT3w_-pN3BWM7yhzko5xz99oI?purpose=inline)

[dribbble.com](https://dribbble.com/shots/26089780-Easytask-Collaborative-Task-Management-Dashboard?utm_source=chatgpt.com)

Mengelola pekerjaan revisi dari hasil audit.

**06. AI Assistant**

[Mastering Research Paper Comparison: The Ultimate Guide to Using ChatDOC](https://images.openai.com/static-rsc-4/5Jj7S7iezJ6wtbAyVj02i5hIirgv8gOIvqGjXjDQ7OELpkKy2zgxuj5kLVYYn_2BoIDpHaHOkr0ddBG1-gB3Pn2XtkXTAC2O6RoJQM6NX1M1MlBAR7dg5U4RcFe4th3s2h1AzQWVN8GFU7uXrGcwH8h8kW3JMWWdSKqXkvcIJNE?purpose=inline)

[chatdoc.com](https://chatdoc.com/blog/mastering-research-paper-comparison-the-ultimate-guide-to-using-chatdoc/?utm_source=chatgpt.com)

Berdiskusi tentang isi skripsi dan meminta penjelasan berdasarkan dokumen.

## **4.2 Struktur database**

Gunakan SQLite untuk menyimpan data terstruktur.

| Tabel            | Kolom utama                                                                                      |
| ---------------- | ------------------------------------------------------------------------------------------------ |
| `projects`       | id, title, description, created_at                                                               |
| `documents`      | id, project_id, filename, file_type, version, uploaded_at                                        |
| `sections`       | id, document_id, section_name, content, page_number                                              |
| `analysis_runs`  | id, document_id, model_name, status, created_at                                                  |
| `findings`       | id, analysis_id, finding_code, category, status, severity, evidence, explanation, recommendation |
| `revision_tasks` | id, finding_id, task_title, status, created_at                                                   |

Untuk ChromaDB, simpan potongan teks dokumen beserta metadata:

```python
{
    "project_id": "project_001",
    "document_id": "doc_001",
    "chapter": "BAB III",
    "section": "3.2 Metode Penelitian",
    "page": 35,
    "chunk_index": 12
}
```

Dengan begitu, agent dapat mengambil kembali bagian dokumen yang relevan dan menunjukkan sumber temuannya.

## **4.3 Struktur folder source code**

Minta AI coding assistant menggunakan struktur yang rapi seperti berikut:

```plaintext
Thesis Consistency Checker-ai/
│
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── README.md
│
├── agents/
│   ├── thesis_agent.py
│   ├── graph.py
│   ├── state.py
│   └── prompts.py
│
├── models/
│   ├── llm.py
│   ├── embedding.py
│   └── schemas.py
│
├── core/
│   ├── document_parser.py
│   ├── section_extractor.py
│   ├── research_extractor.py
│   ├── consistency_engine.py
│   ├── evidence_validator.py
│   └── report_generator.py
│
├── tools/
│   ├── document_tools.py
│   ├── analysis_tools.py
│   ├── retrieval_tools.py
│   └── revision_tools.py
│
├── database/
│   ├── db.py
│   ├── models.py
│   └── repositories.py
│
├── vectorstore/
│   └── chroma_store.py
│
├── pages/
│   ├── 01_dashboard.py
│   ├── 02_projects.py
│   ├── 03_document_analysis.py
│   ├── 04_consistency_report.py
│   ├── 05_revision_tracker.py
│   └── 06_ai_assistant.py
│
├── tests/
│   ├── test_document_parser.py
│   ├── test_consistency_engine.py
│   ├── test_evidence_validator.py
│   └── test_agent_workflow.py
│
├── data/
│   ├── demo/
│   └── uploads/
│
└── reports/
```

# **5. Standar keberhasilan dan pengujian**

Sistem jangan hanya dinilai dari tampilannya. Harus ada bukti bahwa fungsi NLP Agent benar-benar berjalan.

Berikut kriteria penerimaan proyek.

| Kriteria                       | Target                                  |
| ------------------------------ | --------------------------------------- |
| Upload PDF/DOCX                | Berhasil                                |
| Ekstraksi struktur             | Bisa mengenali bagian utama             |
| Ekstraksi informasi penelitian | Menghasilkan structured JSON            |
| Pemeriksaan 9 hubungan         | Sesuai ketersediaan bab                 |
| Evidence-based finding         | Setiap temuan dapat ditelusuri          |
| Revision task                  | Bisa dibuat dan disimpan                |
| Local pretrained model         | Berjalan tanpa API AI berbayar          |
| Database persistence           | Data tetap ada setelah aplikasi ditutup |
| Testing                        | Memiliki unit test dan skenario demo    |

Buat minimal 5 kasus uji:

- Skripsi dengan konsistensi yang baik.
- Skripsi dengan tujuan dan metodologi yang tidak selaras.
- Skripsi dengan rumusan masalah yang tidak terjawab oleh tujuan.
- Skripsi yang belum memiliki Bab IV dan Bab V.
- Dokumen yang format heading-nya tidak standar.

Gunakan dokumen sintetis atau dokumen dummy yang sudah disiapkan dengan jawaban yang diharapkan. Catat apakah hasil agent sesuai dengan label penguji manual.

Jangan mengklaim akurasi 95% hanya dari beberapa skenario demo. Lebih baik tampilkan hasil pengujian nyata, jumlah kasus yang berhasil terdeteksi, dan keterbatasannya.

# **6. Master prompt untuk AI Coding Assistant**

Bagian ini yang paling penting. Prompt berikut bisa kamu berikan ke Cursor, Claude Code, Codex, atau AI coding assistant lainnya.

Saya buat dengan instruksi agar AI tidak sekadar membuat tampilan, tetapi membangun aplikasi yang benar-benar bekerja, menggunakan pretrained model dan workflow agent.

# PROJECT DEVELOPMENT BLUEPRINT

## THESIS CONSISTENCY CHECKER — Autonomous Thesis Consistency Analyzer

Kamu bertindak sebagai Senior Python AI Engineer, NLP Engineer, AI Agent Architect, dan Full-Stack Developer.

Tugasmu adalah membangun aplikasi bernama **THESIS CONSISTENCY CHECKER**, yaitu Autonomous NLP Agent untuk memeriksa konsistensi internal dokumen skripsi atau Tugas Akhir mahasiswa.

Aplikasi ini merupakan implementasi tugas akademik NLP Agent. Oleh karena itu, sistem harus benar-benar menggunakan pretrained language model, NLP processing, semantic retrieval, dan agent workflow. Jangan hanya membuat chatbot biasa dengan antarmuka yang menarik.

---

## 1. PROJECT OBJECTIVE

Bangun sistem AI Agent yang membantu mahasiswa memeriksa keselarasan dan konsistensi logis antarbagian skripsi.

Sistem harus bisa:

1. Membaca dokumen skripsi PDF dan DOCX.
2. Mengenali struktur dan bagian penelitian.
3. Mengekstrak informasi penting dari setiap bab.
4. Menentukan bagian mana yang harus dibandingkan.
5. Mengambil bukti dari dokumen.
6. Menganalisis keselarasan antarbagian menggunakan pretrained LLM.
7. Menghasilkan temuan beserta bukti dan rekomendasi.
8. Membuat daftar pekerjaan revisi.
9. Menyimpan hasil analisis ke database.
10. Menjawab pertanyaan mahasiswa berdasarkan isi dokumen.

Fokus utama adalah **internal thesis consistency analysis**, bukan plagiarism checking, novelty checking, atau validasi kebenaran ilmiah.

## 2. TECHNOLOGY STACK

Gunakan teknologi berikut:

- Python 3.11+
- Streamlit untuk frontend.
- LangGraph untuk agent orchestration.
- Ollama sebagai local LLM runtime.
- Qwen3 4B (`qwen3:4b`) sebagai pretrained language model.
- Sentence Transformers untuk embedding.
- Model embedding: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.
- ChromaDB sebagai vector database.
- SQLite sebagai relational database.
- PyMuPDF untuk ekstraksi PDF.
- python-docx untuk ekstraksi DOCX.
- Pydantic untuk validasi structured output.
- SQLAlchemy untuk database ORM.
- Pytest untuk testing.

Tidak boleh menggunakan OpenAI API, Gemini API, Claude API, atau layanan AI berbayar lainnya.

Seluruh proses inferensi AI harus berjalan menggunakan model lokal melalui Ollama.

Buat konfigurasi model dan koneksi melalui file config agar model dapat diganti tanpa mengubah seluruh source code.

## 3. CORE APPLICATION FEATURES

### Feature A — Thesis Project Management

Mahasiswa dapat:

- Membuat proyek skripsi.
- Memberikan judul proyek.
- Mengunggah dokumen skripsi.
- Mengelola versi dokumen.
- Melihat histori analisis.
- Menghapus proyek.

### Feature B — Thesis Document Parser

Dukung PDF dan DOCX.

PDF:

- Ekstrak teks per halaman.
- Simpan nomor halaman.
- Identifikasi heading dan subheading.
- Pertahankan pemetaan lokasi sumber.

DOCX:

- Ekstrak heading berdasarkan paragraph styles.
- Ekstrak paragraf dan tabel.
- Simpan nama bab, subbab, dan urutan paragraf.
- Jangan membuat nomor halaman palsu karena ekstraksi DOCX tidak menjamin pemetaan halaman yang akurat.

Identifikasi struktur dokumen seperti:

- BAB I PENDAHULUAN
- BAB II TINJAUAN PUSTAKA
- BAB III METODOLOGI PENELITIAN
- BAB IV HASIL DAN PEMBAHASAN
- BAB V PENUTUP

Namun, jangan mengharuskan nama heading persis seperti contoh tersebut. Setiap universitas dapat mempunyai format berbeda.

Sediakan fitur manual section mapping apabila sistem gagal mengenali struktur.

Untuk PDF hasil scan yang tidak memiliki text layer, tampilkan peringatan bahwa dokumen membutuhkan OCR. Jangan menganggap dokumen kosong sebagai dokumen yang berhasil dianalisis.

### Feature C — Research Profile Extraction

Gunakan Qwen3 untuk mengekstrak informasi skripsi.

Hasil ekstraksi wajib menggunakan structured JSON.

Informasi yang diambil:

{\
"research_title": "",\
"research_topic": "",\
"research_object": "",\
"research_scope": "",\
"background": "",\
"research_gap": "",\
"problem_identification": [],\
"research_questions": [],\
"research_objectives": [],\
"research_boundaries": [],\
"theoretical_concepts": [],\
"research_approach": "",\
"research_method": "",\
"data_sources": [],\
"population": "",\
"sample": "",\
"sampling_technique": "",\
"data_collection_techniques": [],\
"research_instruments": [],\
"data_analysis_techniques": [],\
"research_variables": [],\
"expected_results": [],\
"research_results": [],\
"conclusions": []\
}

Jika data tidak ditemukan, gunakan null atau array kosong sesuai schema.

Dilarang mengarang informasi untuk melengkapi bagian yang kosong.

Simpan hasil ekstraksi sehingga dapat ditampilkan dan diperiksa oleh pengguna.

### Feature D — Autonomous Consistency Checker

Ini merupakan fitur inti dan prioritas tertinggi proyek.

Implementasikan pemeriksaan berikut:

C01: Title vs Research Scope

C02: Background vs Research Questions

C03: Research Questions vs Research Objectives

C04: Research Objectives vs Methodology

C05: Research Boundaries vs Methodology

C06: Research Variables vs Research Instruments

C07: Data Collection vs Data Analysis

C08: Research Objectives vs Research Results

C09: Research Objectives vs Conclusions

C08 dan C09 hanya dijalankan apabila dokumen memiliki bagian hasil dan kesimpulan.

Untuk setiap pemeriksaan, lakukan langkah berikut:

1. Agent menentukan pasangan informasi yang perlu dianalisis.
2. Retrieval tool mengambil potongan teks relevan.
3. Rule-based engine melakukan pemeriksaan dasar.
4. Qwen3 menganalisis kesesuaian makna dan logika.
5. Evidence validator memeriksa apakah setiap klaim memiliki bukti.
6. Agent menghasilkan temuan terstruktur.
7. Hasil disimpan ke SQLite.

Jangan menggunakan semantic similarity sebagai satu-satunya metode menentukan konsistensi.

Embedding hanya digunakan untuk membantu menemukan bagian relevan.

Gunakan kombinasi:

- Semantic retrieval.
- NLP-based extraction.
- LLM reasoning.
- Rule-based validation.
- Evidence validation.

Status pemeriksaan:

CONSISTENT:\
Ditemukan keselarasan berdasarkan bukti yang tersedia.

NEEDS_REVIEW:\
Terdapat indikasi ketidakjelasan atau potensi ketidaksesuaian.

INCONSISTENT:\
Terdapat pertentangan yang didukung bukti dokumen.

INSUFFICIENT_EVIDENCE:\
Informasi tidak cukup untuk memberikan penilaian.

Prioritas temuan:

HIGH, MEDIUM, LOW.

Setiap temuan harus mempunyai:

- Finding ID.
- Category.
- Status.
- Severity.
- Title.
- Section A.
- Evidence A.
- Section B.
- Evidence B.
- Explanation.
- Recommendation.
- Needs user confirmation.

Gunakan Pydantic untuk memvalidasi respons model.

### Feature E — Evidence-Based Audit Report

Buat laporan pemeriksaan yang mudah dipahami.

Laporan menampilkan:

- Informasi proyek.
- Informasi dokumen.
- Waktu pemeriksaan.
- Model yang digunakan.
- Ringkasan hasil pemeriksaan.
- Jumlah temuan berdasarkan status.
- Daftar temuan berdasarkan kategori.
- Bukti dari masing-masing bagian.
- Alasan temuan.
- Rekomendasi perbaikan.

Setiap bukti harus menunjukkan heading atau bab asal, kutipan teks, dan nomor halaman apabila dapat diketahui secara akurat.

Jangan membuat nomor halaman, kutipan, atau referensi yang tidak ditemukan.

Sediakan export laporan ke Markdown dan JSON.

### Feature F — Revision Action Planner

Berdasarkan temuan, agent harus mampu membuat revision tasks.

Contoh:

Finding: Tujuan penelitian tidak selaras dengan metodologi.

Revision tasks:

1. Review kembali tujuan penelitian.
2. Pastikan metode penelitian sesuai dengan tujuan.
3. Perjelas teknik pengumpulan data.
4. Jalankan audit ulang setelah revisi.

Pengguna dapat:

- Menandai task sebagai pending.
- Menandai task sebagai in progress.
- Menandai task sebagai completed.
- Menghapus task.
- Melihat sumber temuan yang menghasilkan task tersebut.

Jangan mengubah dokumen skripsi secara otomatis.

### Feature G — Document-Aware AI Assistant

Buat fitur percakapan dengan dokumen skripsi.

Contoh:

- Apa rumusan masalah penelitian saya?
- Mengapa tujuan penelitian saya dianggap tidak konsisten?
- Tunjukkan bagian metodologi penelitian.
- Apa yang perlu saya revisi terlebih dahulu?
- Jelaskan temuan C04-001.

Jawaban harus didasarkan pada informasi dari dokumen pengguna dan hasil analisis.

Apabila informasi tidak tersedia, sampaikan bahwa informasi tersebut tidak ditemukan.

---

## 4. AGENT ARCHITECTURE

Gunakan LangGraph untuk membangun workflow agent.

Buat state menggunakan TypedDict atau Pydantic state.

State minimal:

- project_id
- document_id
- document_text
- document_sections
- research_profile
- analysis_plan
- retrieved_evidence
- consistency_results
- findings
- revision_tasks
- execution_status

Buat workflow node:

1. document_parser_node
2. section_detection_node
3. research_profile_extraction_node
4. profile_validation_node
5. analysis_planner_node
6. evidence_retrieval_node
7. rule_based_checker_node
8. llm_consistency_analyzer_node
9. evidence_validation_node
10. finding_generator_node
11. revision_planner_node
12. persistence_node

Agent harus bisa memilih pemeriksaan berdasarkan ketersediaan bagian dokumen.

Jika bagian tertentu tidak tersedia, agent tidak boleh menjalankan pemeriksaan yang membutuhkan bagian tersebut.

Gunakan deterministic routing dan LLM-driven analysis secara terkontrol.

Jangan membuat workflow yang hanya memanggil LLM satu kali lalu menyebutnya autonomous agent.

Pastikan setiap node mempunyai tugas yang jelas.

---

## 5. NLP AND RETRIEVAL IMPLEMENTATION

Implementasikan document chunking.

Setiap chunk harus memiliki metadata:

- project_id
- document_id
- chapter
- section
- page_number
- chunk_index

Gunakan multilingual MiniLM untuk embedding.

Simpan embedding ke ChromaDB.

Implementasikan retrieval berdasarkan:

- Semantic relevance.
- Section filtering.
- Document filtering.
- Project filtering.

Pastikan hasil pencarian tidak mencampur dokumen dari proyek berbeda.

Gunakan context window secara efisien. Jangan memasukkan seluruh isi skripsi ke satu prompt LLM.

Ambil bukti berdasarkan pasangan bagian yang sedang dianalisis.

---

## 6. DATABASE DESIGN

Buat tabel SQLite:

projects:

- id
- title
- description
- created_at

documents:

- id
- project_id
- filename
- file_type
- version
- uploaded_at

sections:

- id
- document_id
- section_name
- heading
- content
- page_number

analysis_runs:

- id
- document_id
- model_name
- status
- created_at
- completed_at

findings:

- id
- analysis_id
- finding_code
- category
- status
- severity
- section_a
- evidence_a
- section_b
- evidence_b
- explanation
- recommendation
- created_at

revision_tasks:

- id
- finding_id
- task_title
- task_description
- status
- created_at
- updated_at

Gunakan foreign key dan relational integrity.

---

## 7. USER INTERFACE DESIGN

Buat antarmuka modern, profesional, dan minimalis.

Nama produk: THESIS CONSISTENCY CHECKER.

Tagline: Keep Your Research Consistent.

Gunakan bahasa Indonesia untuk UI.

Buat halaman:

1. Dashboard
2. My Thesis Projects
3. Document Analysis
4. Consistency Report
5. Revision Tracker
6. AI Assistant

Design requirements:

- Sidebar navigation.
- Modern dashboard.
- Consistent spacing.
- Clear typography.
- Responsive layout.
- Loading indicators.
- Empty states.
- Error states.
- Progress indicator saat analisis berjalan.
- Finding cards dengan status dan tingkat prioritas.
- Evidence viewer.
- Filter berdasarkan kategori dan status.

Jangan membuat dashboard hanya berisi statistik dummy.

Seluruh angka, temuan, dan progres wajib berasal dari database aktual.

---

## 8. DEMO DATA

Buat satu dokumen skripsi sintetis berbahasa Indonesia dengan lima bab.

Isi dokumen harus mempunyai beberapa inkonsistensi yang sengaja dibuat, misalnya:

- Judul membahas klasifikasi sentimen.
- Tujuan penelitian membahas tingkat kepuasan pengguna melalui survei.
- Metode menggunakan scraping ulasan aplikasi.
- Teknik analisis menggunakan Naive Bayes.
- Kesimpulan tidak menjawab seluruh tujuan.

Buat juga contoh dokumen yang konsisten untuk testing.

Simpan demo data di folder data/demo.

Dokumen demo harus cukup lengkap sehingga dapat digunakan untuk memperlihatkan proses ekstraksi, retrieval, analisis, dan report generation.

---

## 9. TESTING

Gunakan Pytest.

Buat minimal test untuk:

- PDF parser.
- DOCX parser.
- Heading detection.
- Research profile extraction.
- Missing-section handling.
- Consistency check.
- Evidence validation.
- Revision task creation.
- Database persistence.
- LangGraph execution.

Sertakan dokumen uji dengan hasil yang diharapkan berdasarkan penilaian manual.

Jangan membuat test yang hanya menguji bahwa fungsi tidak error. Uji juga apakah hasil pemeriksaannya sesuai dengan kasus yang dirancang.

---

## 10. PROJECT REQUIREMENTS

Prioritas implementasi:

P0 — HARUS BERFUNGSI:

- Local Qwen3 model.
- PDF/DOCX upload.
- Document parsing.
- Research profile extraction.
- Minimum lima consistency checks yang benar-benar berjalan.
- Evidence-based findings.
- Revision task creation.
- LangGraph workflow.
- SQLite persistence.

P1 — PENGEMBANGAN:

- Seluruh sembilan consistency checks.
- ChromaDB retrieval.
- AI Assistant.
- Report export.
- Version management.

P2 — OPTIONAL:

- Perbandingan antarversi dokumen.
- OCR scanned PDF.
- Export laporan PDF.
- Visualisasi perkembangan revisi.

Jangan mengorbankan fungsi utama demi menyelesaikan semua fitur sekaligus.

Pastikan seluruh komponen P0 benar-benar dapat dijalankan sebelum mengembangkan P1 dan P2.

---

## 11. README AND EXECUTION

Buat README.md dalam bahasa Indonesia yang menjelaskan:

1. Deskripsi aplikasi.
2. Tujuan proyek.
3. Fitur.
4. Arsitektur.
5. Pretrained model yang digunakan.
6. Penjelasan workflow agent.
7. Struktur folder.
8. Instalasi dependency.
9. Instalasi Ollama.
10. Download model.
11. Menjalankan aplikasi.
12. Menjalankan testing.
13. Demo penggunaan.
14. Batasan sistem.

Buat requirements.txt dan .env.example.

Aplikasi harus dapat dijalankan dengan:

streamlit run app.py

Pastikan ada penanganan error jika Ollama belum aktif atau model belum diunduh.

Sediakan pesan instruksi yang jelas kepada pengguna.

Jangan membuat API eksternal sebagai fallback otomatis.

---

## 12. DEVELOPMENT INSTRUCTIONS

Ikuti urutan berikut:

PHASE 1:\
Analisis kebutuhan, buat architecture, struktur folder, database schema, dan dependency.

PHASE 2:\
Implementasikan document parser dan penelitian profile extraction.

PHASE 3:\
Implementasikan pretrained model integration dan semantic retrieval.

PHASE 4:\
Implementasikan LangGraph agent workflow dan consistency analysis.

PHASE 5:\
Implementasikan findings, evidence validation, dan revision tracker.

PHASE 6:\
Implementasikan Streamlit UI.

PHASE 7:\
Implementasikan demo data, testing, error handling, dan README.

Setiap fase harus menghasilkan kode nyata yang terhubung dengan fase berikutnya.

Jangan berhenti pada pembuatan struktur folder atau pseudocode.

Jangan menggunakan mock AI response, hardcoded analysis result, atau fake progress untuk menggantikan inferensi model sesungguhnya.

Boleh menggunakan dummy data hanya untuk pengujian dan demo yang diberi label jelas.

Jika ada dependency atau API yang berubah, gunakan dokumentasi versi terbaru yang sesuai.

Sebelum menyatakan proyek selesai:

- Jalankan semua unit test yang tersedia.
- Jalankan aplikasi.
- Uji satu dokumen yang konsisten.
- Uji satu dokumen yang tidak konsisten.
- Periksa bahwa evidence benar-benar berasal dari dokumen.
- Periksa bahwa seluruh hasil tersimpan di database.

**FINAL EXPECTATION:**

Hasil akhir harus berupa aplikasi NLP Agent yang benar-benar berjalan secara lokal, menggunakan pretrained model, mempunyai proses reasoning dan tool execution yang jelas, mampu menganalisis konsistensi dokumen skripsi, dan menghasilkan laporan berbasis bukti.

Utamakan kualitas implementasi daripada banyaknya fitur.

Jangan mengklaim fitur selesai jika belum diuji dan belum berjalan.

# **7. Skenario presentasi maksimal 10 menit**

Saya juga sudah memikirkan alur demo yang cocok untuk menunjukkan kemampuan proyek ini kepada dosen.

## **Demo THESIS CONSISTENCY CHECKER**

Total durasi: 9 menit 30 detik

**00:00–01:00**

**Problem introduction**

Jelaskan masalah mahasiswa yang memiliki skripsi tetapi tidak menyadari adanya ketidakkonsistenan antarbagian.

**01:00–02:00**

**Upload thesis**

Unggah satu dokumen skripsi sintetis ke aplikasi.

**02:00–03:15**

**NLP extraction**

Tunjukkan hasil ekstraksi judul, rumusan masalah, tujuan, dan metodologi.

**03:15–05:30**

**Autonomous analysis**

Jalankan agent dan tunjukkan workflow: retrieval, tools, reasoning, dan validasi bukti.

**05:30–07:00**

**Consistency report**

Perlihatkan temuan, kutipan bukti, serta alasan mengapa dua bagian perlu ditinjau.

**07:00–08:00**

**Revision planner**

Tunjukkan agent membuat daftar revisi berdasarkan temuan.

**08:00–09:30**

**Technical explanation**

Jelaskan Qwen3, MiniLM, LangGraph, Python, serta pengujian sistem.

# **8. Hal yang membuat proyek ini kuat secara akademik**

Ada empat hal yang harus bisa kamu jelaskan ketika dosen bertanya:

**1. Di mana implementasi NLP-nya?**

Di proses ekstraksi informasi penelitian, pemahaman semantik, semantic retrieval, dan analisis teks menggunakan pretrained model.

**2. Di mana pretrained model-nya?**

Qwen3 4B digunakan untuk memahami dan menganalisis teks. Multilingual MiniLM digunakan untuk embedding dan retrieval.

**3. Mengapa ini disebut AI Agent?**

Karena sistem melakukan rangkaian tindakan berdasarkan kebutuhan analisis: memilih pemeriksaan, menggunakan tools, mengambil bukti, mengevaluasi hasil, menyimpan temuan, dan membuat pekerjaan revisi.

**4. Apa bedanya dengan chatbot biasa?**

Chatbot biasa memberikan jawaban berdasarkan pertanyaan. Thesis Consistency Checker melakukan analisis terhadap dokumen nyata, menghubungkan beberapa bagian, menunjukkan bukti, serta menjalankan tindakan melalui tools.

## **Rekomendasi terakhir saya**

Jangan langsung memerintahkan AI membangun enam halaman sekaligus tanpa memastikan core engine-nya berjalan.

Urutan yang paling aman:

1. Bangun document parser dan research profile extraction.
2. Pastikan Qwen3 benar-benar bisa menganalisis teks.
3. Buat minimal lima consistency checks.
4. Implementasikan workflow LangGraph.
5. Setelah berhasil, baru bangun UI dan dashboard.

**Target akhirnya:** saat kamu mengunggah sebuah skripsi, Thesis Consistency Checker bisa membaca isinya, memahami struktur penelitian, memilih bagian yang perlu dibandingkan, menemukan potensi ketidaksesuaian, menunjukkan kutipan aslinya, dan membuat daftar revisi.

Itulah demonstrasi NLP Agent yang jauh lebih meyakinkan daripada sekadar chatbot bertema skripsi.

# IMPORTANT ARCHITECTURE UPDATE — THESIS CONSISTENCY CHECKER

Update seluruh spesifikasi proyek THESIS CONSISTENCY CHECKER dengan ketentuan berikut.

## 1. LLM PROVIDER

Gunakan Google Gemini API sebagai satu-satunya provider LLM utama.

Model:
- Provider: Google Gemini API
- Model: Gemini 3.5 Flash
- Model ID: `gemini-3.5-flash`
- SDK: `google-genai`
- Python package: `google-genai`

Dilarang menggunakan:
- Qwen
- Ollama
- OpenAI API
- Anthropic API
- Gemini model lain sebagai fallback otomatis

Semua pemanggilan LLM harus menggunakan konfigurasi model dari environment variable.

## 2. ENVIRONMENT CONFIGURATION

Tambahkan:

GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash

Gunakan python-dotenv untuk membaca environment variables.

API key harus:
- Tidak ditulis langsung dalam source code.
- Tidak dikirim ke frontend.
- Tidak disimpan di SQLite.
- Tidak dimasukkan ke Git repository.
- Dicantumkan sebagai placeholder di `.env.example`.

## 3. GEMINI CLIENT

Buat file:

`models/llm.py`

File ini bertanggung jawab untuk:
- Inisialisasi Gemini client.
- Mengatur model.
- Mengirim prompt.
- Mengelola structured output.
- Menangani API errors.
- Menangani timeout.
- Menangani rate limits.
- Memvalidasi respons menggunakan Pydantic.

Gunakan SDK:

`from google import genai`

Jangan membuat inisialisasi Gemini berulang kali di setiap halaman Streamlit.

Gunakan satu centralized LLM service.

## 4. STRUCTURED OUTPUT

Seluruh proses berikut harus menghasilkan JSON terstruktur:

- Research Profile Extraction.
- Consistency Analysis.
- Evidence Validation.
- Revision Task Generation.

Gunakan Pydantic model sebagai schema.

Validasi respons Gemini sebelum disimpan ke database.

Jika JSON tidak valid:
1. Catat error.
2. Lakukan retry secara terbatas.
3. Jika tetap gagal, hentikan tahap tersebut.
4. Tampilkan error yang bisa dimengerti pengguna.

Jangan menyimpan respons JSON yang tidak tervalidasi sebagai hasil analisis final.

## 5. GEMINI FUNCTION CALLING

Implementasikan integrasi function calling Gemini dengan LangGraph.

Gemini dapat menentukan kapan membutuhkan tools tertentu.

Tools yang tersedia:

- parse_thesis_document
- get_research_profile
- retrieve_section_evidence
- compare_title_scope
- compare_problem_objective
- compare_objective_method
- compare_method_analysis
- validate_finding_evidence
- create_revision_task
- generate_consistency_report

Ketika Gemini mengusulkan pemanggilan tool:
1. Validasi nama tool.
2. Validasi argumen.
3. Eksekusi Python function yang terdaftar.
4. Kirim hasil tool kembali ke alur agent.
5. Lanjutkan analisis.

Jangan mengizinkan model mengeksekusi arbitrary Python code atau SQL secara bebas.

Semua fungsi harus mempunyai input schema dan output schema yang jelas.

## 6. EMBEDDING

Tetap gunakan model embedding lokal:

`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

Embedding digunakan untuk semantic retrieval melalui ChromaDB.

Gemini digunakan untuk memahami konteks dan menganalisis hubungan semantik.

Jangan mengganti fungsi embedding dengan LLM.

## 7. LANGGRAPH

LangGraph tetap digunakan sebagai agent orchestration layer.

Gunakan workflow:
- Document parsing.
- Research profile extraction.
- Profile validation.
- Analysis planning.
- Evidence retrieval.
- Rule-based checking.
- Gemini consistency analysis.
- Evidence validation.
- Finding generation.
- Revision planning.
- Persistence.

Gunakan Gemini sebagai reasoning engine dan LangGraph sebagai pengendali alur.

## 8. PRIVACY AND API COST CONTROL

Karena Gemini menggunakan API cloud:

- Dokumen diproses secara lokal terlebih dahulu.
- Gunakan ChromaDB untuk mengambil bagian teks yang relevan.
- Kirim konteks yang diperlukan saja ke Gemini.
- Jangan mengirim seluruh dokumen berulang kali apabila tidak diperlukan.
- Jangan menyimpan API key pada database.
- Berikan penjelasan kepada pengguna bahwa bagian dokumen yang dianalisis dikirim ke layanan Gemini.
- Sediakan batas jumlah retry dan penanganan kuota.

## 9. README UPDATE

README harus menjelaskan:
- Gemini 3.5 Flash sebagai pretrained LLM.
- Penggunaan Gemini API.
- Cara mendapatkan API key.
- Cara mengatur environment.
- Cara menjalankan aplikasi.
- Cara kerja LangGraph.
- Peran Gemini dalam consistency analysis.
- Peran MiniLM dalam embedding.
- Kebutuhan koneksi internet.
- Batasan dan keamanan penggunaan API.

## 10. FINAL REQUIREMENT

Jangan menggunakan Qwen, Ollama, atau local LLM.

Pertahankan seluruh fitur, database, UI, workflow, consistency checks, dan folder structure dari blueprint utama sebelumnya.

Yang diubah hanya integrasi LLM dan komponen pendukung yang diperlukan.

Pastikan sistem benar-benar menggunakan Gemini 3.5 Flash, bukan mocked response atau hardcoded output.

