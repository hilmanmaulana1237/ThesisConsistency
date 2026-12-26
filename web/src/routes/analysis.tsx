import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import {
  AlertTriangle,
  ArrowUpRight,
  CheckCircle2,
  FileSearch,
  FileUp,
  Layers,
  Play,
  Sparkles,
} from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { PageHeader } from "@/components/AppShell";
import { FadeUp, SmoothProgress } from "@/components/Motion";
import {
  createProject,
  fetchDemos,
  fetchDocumentDetail,
  fetchProjects,
  getStoredSelection,
  loadDemoThesis,
  runDocumentAnalysis,
  saveStoredSelection,
  updateSectionMapping,
  uploadThesisFile,
  type DemoOption,
  type DocumentDetail,
  type ProjectItem,
} from "@/lib/thesis-api";

export const Route = createFileRoute("/analysis")({
  head: () => ({
    meta: [
      { title: "Analisis Dokumen — Thesis Consistency Checker" },
      {
        name: "description",
        content:
          "Unggah dokumen PDF atau DOCX, konfirmasi struktur bab dan profil penelitian, lalu jalankan audit konsistensi LangGraph.",
      },
    ],
  }),
  component: AnalysisPage,
});

export function AnalysisPage() {
  const navigate = useNavigate();
  const [tab, setTab] = useState<"upload" | "structure">("upload");
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [demos, setDemos] = useState<DemoOption[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState("");
  const [selectedDocId, setSelectedDocId] = useState("");
  const [docDetail, setDocDetail] = useState<DocumentDetail | null>(null);
  const [busyAction, setBusyAction] = useState<string | null>(null);
  const [auditLogs, setAuditLogs] = useState<string[]>([]);
  const [auditProgress, setAuditProgress] = useState(0);
  const [showManualMapping, setShowManualMapping] = useState(false);
  const [showAllSections, setShowAllSections] = useState(false);

  const refreshProjects = async () => {
    const [projRes, demoRes] = await Promise.all([fetchProjects(), fetchDemos()]);
    setProjects(projRes.projects);
    setDemos(demoRes.demos);

    const stored = getStoredSelection();
    const chosenProj =
      projRes.projects.find((p) => p.id === stored.projectId) ?? projRes.projects[0];
    if (chosenProj) {
      setSelectedProjectId(chosenProj.id);
      const chosenDoc =
        chosenProj.documents.find((d) => d.id === stored.documentId) ?? chosenProj.documents[0];
      if (chosenDoc) {
        setSelectedDocId(chosenDoc.id);
      }
    }
  };

  useEffect(() => {
    void refreshProjects().catch((err) => {
      toast.error(err instanceof Error ? err.message : "Gagal memuat proyek.");
    });
  }, []);

  useEffect(() => {
    if (!selectedDocId) {
      setDocDetail(null);
      return;
    }
    fetchDocumentDetail(selectedDocId)
      .then((detail) => setDocDetail(detail))
      .catch(() => setDocDetail(null));
  }, [selectedDocId]);

  const ensureProject = async (): Promise<string> => {
    if (selectedProjectId) return selectedProjectId;
    const created = await createProject(
      "Proyek Skripsi Utama",
      "Dibuat otomatis saat mengunggah dokumen analisis.",
    );
    setProjects((prev) => [created.project, ...prev]);
    setSelectedProjectId(created.project.id);
    return created.project.id;
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBusyAction("upload");
    try {
      const projId = await ensureProject();
      const res = await uploadThesisFile(projId, file);
      saveStoredSelection(projId, res.document_id);
      setSelectedDocId(res.document_id);
      await refreshProjects();
      const detail = await fetchDocumentDetail(res.document_id);
      setDocDetail(detail);
      if (res.is_scanned) {
        toast.warning(res.parse_warning || "PDF hasil scan membutuhkan OCR.");
      } else {
        toast.success(`Berhasil memparsing ${res.sections.length} bagian dari ${res.filename}.`);
        setTab("structure");
      }
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Gagal mengunggah dokumen.");
    } finally {
      setBusyAction(null);
      e.target.value = "";
    }
  };

  const handleLoadDemo = async (demoKey: string) => {
    setBusyAction(`demo:${demoKey}`);
    try {
      const projId = await ensureProject();
      const res = await loadDemoThesis(projId, demoKey);
      saveStoredSelection(projId, res.document_id);
      setSelectedDocId(res.document_id);
      await refreshProjects();
      const detail = await fetchDocumentDetail(res.document_id);
      setDocDetail(detail);
      toast.success(`Dokumen demo "${res.filename}" berhasil diparsing.`);
      setTab("structure");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Gagal memuat dokumen demo.");
    } finally {
      setBusyAction(null);
    }
  };

  const handleMappingChange = async (sectionId: string, newSectionName: string) => {
    try {
      await updateSectionMapping(sectionId, newSectionName);
      if (selectedDocId) {
        const detail = await fetchDocumentDetail(selectedDocId);
        setDocDetail(detail);
      }
      toast.success("Pemetaan bagian diperbarui.");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Gagal memperbarui pemetaan.");
    }
  };

  const handleRunAudit = async () => {
    if (!selectedDocId) {
      toast.error("Unggah atau pilih dokumen skripsi terlebih dahulu.");
      return;
    }
    setBusyAction("analyze");
    setAuditProgress(25);
    setAuditLogs(["Menjalankan workflow LangGraph (12 node)..."]);
    const timer = window.setInterval(() => {
      setAuditProgress((p) => (p < 88 ? p + 7 : p));
    }, 900);

    try {
      const res = await runDocumentAnalysis(selectedDocId);
      setAuditProgress(100);
      setAuditLogs(res.step_logs ?? []);
      toast.success(`Audit selesai! Ditemukan ${res.findings.length} hasil pemeriksaan.`);
    } catch (err) {
      setAuditProgress(0);
      toast.error(err instanceof Error ? err.message : "Audit konsistensi gagal dijalankan.");
    } finally {
      window.clearInterval(timer);
      setBusyAction(null);
    }
  };

  const activeProject = projects.find((p) => p.id === selectedProjectId);

  return (
    <div className="pb-8">
      <PageHeader
        title="Analisis Dokumen"
        sub="Parser PDF/DOCX, ekstraksi profil penelitian, & audit LangGraph"
        badge={
          docDetail
            ? `v${docDetail.version} · ${docDetail.sections.length} bagian`
            : "Siap Analisis"
        }
      />

      <div className="space-y-4 p-4">
        <div className="grid grid-cols-2 gap-2 rounded-2xl border bg-card p-1 shadow-sm">
          <button
            type="button"
            onClick={() => setTab("upload")}
            className={`min-h-[40px] rounded-xl px-3 py-2 text-xs font-bold transition ${
              tab === "upload"
                ? "bg-primary text-primary-foreground shadow-sm"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            Unggah &amp; Demo
          </button>
          <button
            type="button"
            onClick={() => setTab("structure")}
            className={`min-h-[40px] rounded-xl px-3 py-2 text-xs font-bold transition ${
              tab === "structure"
                ? "bg-primary text-primary-foreground shadow-sm"
                : "text-muted-foreground hover:text-foreground"
            }`}
          >
            Struktur &amp; Audit
          </button>
        </div>

        {tab === "upload" ? (
          <FadeUp index={0} className="space-y-4">
            <section
              data-tour="analysis-upload"
              className="surface-card space-y-3 rounded-3xl p-4 sm:p-5"
            >
              <label className="block">
                <span className="text-xs font-semibold text-foreground">Pilih Proyek Aktif</span>
                <select
                  aria-label="Pilih proyek skripsi"
                  value={selectedProjectId}
                  onChange={(e) => {
                    const pid = e.target.value;
                    setSelectedProjectId(pid);
                    const p = projects.find((x) => x.id === pid);
                    const firstDoc = p?.documents[0]?.id ?? "";
                    setSelectedDocId(firstDoc);
                    saveStoredSelection(pid, firstDoc);
                  }}
                  className="mt-1.5 w-full rounded-xl border bg-background px-3 py-2.5 text-xs font-semibold outline-none focus:border-primary"
                >
                  <option value="">+ Buat proyek baru otomatis saat unggah</option>
                  {projects.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.title} ({p.documents.length} dok)
                    </option>
                  ))}
                </select>
              </label>

              {activeProject && activeProject.documents.length > 0 && (
                <label className="block">
                  <span className="text-xs font-semibold text-foreground">Dokumen Tersimpan</span>
                  <select
                    aria-label="Pilih dokumen tersimpan"
                    value={selectedDocId}
                    onChange={(e) => {
                      setSelectedDocId(e.target.value);
                      saveStoredSelection(selectedProjectId, e.target.value);
                    }}
                    className="mt-1.5 w-full rounded-xl border bg-background px-3 py-2.5 text-xs font-semibold outline-none focus:border-primary"
                  >
                    {activeProject.documents.map((d) => (
                      <option key={d.id} value={d.id}>
                        v{d.version} — {d.filename}
                      </option>
                    ))}
                  </select>
                </label>
              )}

              <label className="flex cursor-pointer flex-col items-center justify-center gap-2 rounded-2xl border-2 border-dashed border-primary/35 bg-secondary/45 p-5 text-center transition hover:border-primary hover:bg-secondary/70">
                <span className="grid h-10 w-10 place-items-center rounded-2xl bg-primary text-primary-foreground shadow-sm">
                  <FileUp className="h-5 w-5" />
                </span>
                <div>
                  <p className="text-xs font-bold text-foreground">
                    {busyAction === "upload"
                      ? "Sedang mengekstrak dokumen & profil..."
                      : "Unggah Dokumen Skripsi (.PDF atau .DOCX)"}
                  </p>
                  <p className="mt-0.5 text-[11px] text-muted-foreground">
                    Ekstraksi teks, deteksi bab, indexing ChromaDB, &amp; profil Gemini
                  </p>
                </div>
                <input
                  type="file"
                  accept=".pdf,.docx"
                  disabled={busyAction !== null}
                  onChange={handleFileUpload}
                  className="sr-only"
                />
              </label>
            </section>

            <section className="surface-card space-y-2.5 rounded-3xl p-4 sm:p-5">
              <div className="flex items-center gap-2">
                <span className="grid h-8 w-8 place-items-center rounded-xl bg-secondary text-primary">
                  <Sparkles className="h-4 w-4" />
                </span>
                <div>
                  <h2 className="font-display text-base font-bold text-foreground">
                    Muat Dokumen Demo Sintetis
                  </h2>
                  <p className="text-[11px] text-muted-foreground">
                    Skenario uji konsisten, inkonsisten, proposal Bab I–III, &amp; heading
                    non-standar
                  </p>
                </div>
              </div>

              <div className="space-y-2">
                {demos.map((demo) => (
                  <button
                    key={demo.key}
                    type="button"
                    disabled={busyAction !== null}
                    onClick={() => handleLoadDemo(demo.key)}
                    className="surface-card interactive-card flex w-full items-center justify-between gap-3 rounded-2xl p-3 text-left disabled:opacity-50"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-xs font-bold text-foreground">{demo.label}</p>
                      <p className="mt-0.5 text-[11px] text-muted-foreground">{demo.description}</p>
                    </div>
                    <span className="shrink-0 rounded-xl bg-secondary px-2.5 py-1 text-[11px] font-bold text-primary">
                      {busyAction === `demo:${demo.key}` ? "Memuat..." : "Muat"}
                    </span>
                  </button>
                ))}
              </div>
            </section>
          </FadeUp>
        ) : (
          <FadeUp index={0} className="space-y-4">
            {!docDetail ? (
              <div className="surface-card rounded-2xl border-dashed p-5 text-center text-xs text-muted-foreground">
                Belum ada dokumen aktif. Pilih atau unggah dokumen di tab{" "}
                <button
                  type="button"
                  onClick={() => setTab("upload")}
                  className="font-bold text-primary hover:underline"
                >
                  Unggah &amp; Demo
                </button>
                .
              </div>
            ) : (
              <>
                {docDetail.is_scanned && (
                  <div className="flex items-start gap-2.5 rounded-2xl border border-amber-300 bg-amber-50 p-3.5 text-xs text-amber-950">
                    <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
                    <p>{docDetail.parse_warning}</p>
                  </div>
                )}

                <section className="rounded-3xl bg-hero p-5 text-primary-foreground shadow-soft">
                  <div className="flex items-center justify-between gap-2 text-xs text-primary-foreground/85">
                    <span className="inline-flex items-center gap-1.5 font-semibold">
                      <FileSearch className="h-4 w-4 text-accent" />
                      Autonomous Consistency Agent
                    </span>
                    <span className="rounded-full bg-primary-foreground/15 px-2.5 py-0.5 text-[10px] font-semibold">
                      v{docDetail.version}
                    </span>
                  </div>

                  <p className="mt-2 truncate font-display text-lg font-bold">
                    {docDetail.filename}
                  </p>
                  <p className="mt-1 text-[11px] text-primary-foreground/80">
                    {docDetail.sections.length} bagian terdeteksi ·{" "}
                    {docDetail.page_count ? `${docDetail.page_count} halaman PDF` : "Format DOCX"}
                  </p>

                  {auditProgress > 0 && (
                    <div className="mt-3 space-y-1.5">
                      <SmoothProgress
                        percent={auditProgress}
                        trackClassName="bg-primary-foreground/20"
                        barClassName="bg-accent"
                      />
                      <p className="text-[10px] text-primary-foreground/85">
                        {busyAction === "analyze"
                          ? "Agent sedang mengeksekusi node LangGraph..."
                          : "Proses audit selesai."}
                      </p>
                    </div>
                  )}

                  <div className="mt-3.5 flex flex-wrap gap-2">
                    <button
                      type="button"
                      disabled={busyAction !== null || docDetail.is_scanned}
                      onClick={handleRunAudit}
                      className="inline-flex min-h-[42px] flex-1 items-center justify-center gap-1.5 rounded-2xl bg-accent px-4 py-2 text-xs font-bold text-accent-foreground shadow-sm transition hover:opacity-95 disabled:opacity-50"
                    >
                      <Play className="h-3.5 w-3.5" />
                      {busyAction === "analyze" ? "Menganalisis..." : "Jalankan Audit Konsistensi"}
                    </button>
                    <button
                      type="button"
                      onClick={() => void navigate({ to: "/report" })}
                      className="inline-flex min-h-[42px] items-center justify-center gap-1 rounded-2xl border border-primary-foreground/25 bg-primary-foreground/10 px-3.5 py-2 text-xs font-semibold text-primary-foreground hover:bg-primary-foreground/20"
                    >
                      Laporan
                      <ArrowUpRight className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </section>

                {auditLogs.length > 0 && (
                  <section className="surface-card space-y-2 rounded-3xl p-4">
                    <h3 className="font-display text-sm font-bold text-foreground">
                      Jejak Eksekusi LangGraph
                    </h3>
                    <ul className="space-y-1 text-[11px] text-muted-foreground">
                      {auditLogs.map((log, idx) => (
                        <li key={idx} className="flex items-start gap-1.5">
                          <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-600" />
                          <span>{log}</span>
                        </li>
                      ))}
                    </ul>
                  </section>
                )}

                {docDetail.research_profile && (
                  <section className="surface-card space-y-2.5 rounded-3xl p-4 sm:p-5">
                    <h3 className="font-display text-base font-bold text-foreground">
                      Profil Penelitian Terekstrak (JSON)
                    </h3>
                    <div className="space-y-3 rounded-2xl border bg-background/70 p-3.5 text-xs">
                      <div>
                        <p className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">
                          Judul Penelitian
                        </p>
                        <p className="mt-0.5 font-semibold text-foreground">
                          {docDetail.research_profile.research_title || "—"}
                        </p>
                      </div>
                      <div>
                        <p className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">
                          Rumusan Masalah
                        </p>
                        {docDetail.research_profile.research_questions.length > 0 ? (
                          <ol className="mt-1 list-decimal space-y-1 pl-4 leading-relaxed text-foreground">
                            {docDetail.research_profile.research_questions.map((q, idx) => (
                              <li key={idx}>{q}</li>
                            ))}
                          </ol>
                        ) : (
                          <p className="mt-0.5">—</p>
                        )}
                      </div>
                      <div>
                        <p className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">
                          Tujuan Penelitian
                        </p>
                        {docDetail.research_profile.research_objectives.length > 0 ? (
                          <ol className="mt-1 list-decimal space-y-1 pl-4 leading-relaxed text-foreground">
                            {docDetail.research_profile.research_objectives.map((o, idx) => (
                              <li key={idx}>{o}</li>
                            ))}
                          </ol>
                        ) : (
                          <p className="mt-0.5">—</p>
                        )}
                      </div>
                      <div className="grid grid-cols-1 gap-2 border-t pt-2.5">
                        <div>
                          <span className="font-semibold text-muted-foreground">Metode: </span>
                          <span className="text-foreground">
                            {docDetail.research_profile.research_method || "—"}
                          </span>
                        </div>
                        <div>
                          <span className="font-semibold text-muted-foreground">
                            Pengumpulan Data:{" "}
                          </span>
                          <span className="text-foreground">
                            {docDetail.research_profile.data_collection_techniques.join(", ") ||
                              "—"}
                          </span>
                        </div>
                        <div>
                          <span className="font-semibold text-muted-foreground">
                            Analisis Data:{" "}
                          </span>
                          <span className="text-foreground">
                            {docDetail.research_profile.data_analysis_techniques.join(", ") || "—"}
                          </span>
                        </div>
                      </div>
                    </div>
                  </section>
                )}

                <section className="surface-card space-y-3 rounded-3xl p-4 sm:p-5">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex min-w-0 items-center gap-2.5">
                      <span className="grid h-8 w-8 shrink-0 place-items-center rounded-xl bg-secondary text-primary">
                        <Layers className="h-4 w-4" />
                      </span>
                      <div className="min-w-0">
                        <h3 className="font-display text-base font-bold leading-snug text-foreground">
                          Struktur Bab Otomatis
                        </h3>
                        <p className="text-[11px] text-muted-foreground">
                          {docDetail.sections.length} bagian terdeteksi otomatis
                        </p>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => setShowManualMapping((prev) => !prev)}
                      className="shrink-0 rounded-xl border bg-card px-2.5 py-1 text-[10px] font-semibold text-muted-foreground transition hover:text-foreground"
                    >
                      {showManualMapping ? "Tutup Edit" : "Edit"}
                    </button>
                  </div>

                  {(() => {
                    const visibleList = docDetail.sections.filter(
                      (sec) => sec.section_name !== "lainnya" || showManualMapping,
                    );
                    const displayed = showAllSections ? visibleList : visibleList.slice(0, 6);
                    return (
                      <>
                        <div className="space-y-2">
                          {displayed.map((sec) => (
                            <div
                              key={sec.id}
                              className="rounded-2xl border bg-background/65 p-3 text-xs"
                            >
                              <div className="flex flex-wrap items-center justify-between gap-2">
                                <p className="min-w-0 flex-1 truncate font-bold text-foreground">
                                  {sec.heading}
                                </p>
                                <div className="flex shrink-0 items-center gap-1.5">
                                  <span className="rounded-full bg-secondary px-2 py-0.5 text-[10px] font-bold text-primary">
                                    {sec.section_name}
                                  </span>
                                  {sec.page_number && (
                                    <span className="rounded-full border bg-card px-2 py-0.5 text-[10px] font-semibold text-muted-foreground">
                                      Hal. {sec.page_number}
                                    </span>
                                  )}
                                </div>
                              </div>
                              <p className="mt-1 line-clamp-2 break-words text-[11px] text-muted-foreground">
                                {sec.content}
                              </p>
                              {showManualMapping && (
                                <select
                                  aria-label={`Mapping bagian ${sec.heading}`}
                                  value={sec.section_name}
                                  onChange={(e) => handleMappingChange(sec.id, e.target.value)}
                                  className="mt-2 w-full rounded-xl border bg-card px-2.5 py-1.5 text-[11px] font-semibold text-foreground outline-none focus:border-primary"
                                >
                                  {docDetail.canonical_sections.map((cname) => (
                                    <option key={cname} value={cname}>
                                      {cname}
                                    </option>
                                  ))}
                                </select>
                              )}
                            </div>
                          ))}
                        </div>

                        {visibleList.length > 6 && (
                          <button
                            type="button"
                            onClick={() => setShowAllSections((prev) => !prev)}
                            className="inline-flex min-h-[38px] w-full items-center justify-center rounded-xl bg-secondary px-3 py-2 text-xs font-bold text-primary transition hover:bg-primary hover:text-primary-foreground"
                          >
                            {showAllSections
                              ? "Ringkas daftar bagian"
                              : `Lihat semua bagian (${visibleList.length})`}
                          </button>
                        )}
                      </>
                    );
                  })()}

                  <Link
                    to="/chat"
                    className="inline-flex min-h-[40px] w-full items-center justify-center gap-1.5 rounded-xl border bg-card px-3 py-2 text-xs font-semibold text-foreground hover:bg-secondary"
                  >
                    Diskusikan Dokumen di Tanya AI
                    <ArrowUpRight className="h-3.5 w-3.5 text-primary" />
                  </Link>
                </section>
              </>
            )}
          </FadeUp>
        )}
      </div>
    </div>
  );
}
