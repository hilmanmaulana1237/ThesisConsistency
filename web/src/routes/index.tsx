import { createFileRoute, Link } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  ClipboardCheck,
  Compass,
  FileSearch,
  FolderKanban,
  ListChecks,
  MessageCircle,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { AuditStatusGrid } from "@/components/AuditStatusGrid";
import { startGuidedTour } from "@/components/GuidedTour";
import { FadeUp } from "@/components/Motion";
import { fetchDashboard, type DashboardSummary } from "@/lib/thesis-api";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Thesis Consistency Checker — Pemeriksa Konsistensi Skripsi" },
      {
        name: "description",
        content:
          "Dashboard Thesis Consistency Checker: pantau proyek skripsi, dokumen terunggah, hasil audit konsistensi terakhir, dan tugas revisi.",
      },
    ],
  }),
  component: DashboardPage,
});

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    fetchDashboard()
      .then((data) => {
        if (active) {
          setSummary(data);
          setError(null);
        }
      })
      .catch((err: unknown) => {
        if (active) {
          setError(err instanceof Error ? err.message : "Gagal memuat data dashboard.");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const latest = summary?.latest_run ?? null;
  const counts = latest?.finding_counts;

  return (
    <div className="pb-8">
      <header className="relative overflow-hidden rounded-b-[1.75rem] bg-hero px-5 pb-9 pt-6 text-primary-foreground shadow-soft">
        <div aria-hidden="true" className="pattern absolute inset-0 opacity-40" />
        <div
          aria-hidden="true"
          className="animate-float-slow pointer-events-none absolute -right-12 -top-12 h-44 w-44 rounded-full bg-accent/25 blur-3xl"
        />
        <div className="relative">
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <span className="grid h-10 w-10 place-items-center rounded-2xl bg-primary-foreground/15 backdrop-blur-sm">
                <ShieldCheck className="h-5 w-5 text-accent" />
              </span>
              <div>
                <p className="text-[11px] font-medium text-primary-foreground/80">
                  Pemeriksa Konsistensi Skripsi
                </p>
                <h1 className="font-display text-xl font-bold tracking-tight">
                  Thesis Consistency
                </h1>
              </div>
            </div>
            <button
              type="button"
              onClick={startGuidedTour}
              title="Ulangi panduan interaktif aplikasi"
              className="inline-flex min-h-[38px] items-center gap-1.5 rounded-2xl border border-primary-foreground/20 bg-primary-foreground/10 px-3 py-1.5 text-xs font-semibold text-primary-foreground backdrop-blur-sm transition hover:bg-primary-foreground/20"
            >
              <Compass className="h-4 w-4 text-accent" />
              Panduan
            </button>
          </div>

          <div
            data-tour="home-summary"
            className="mt-5 rounded-3xl border border-primary-foreground/15 bg-primary-foreground/10 p-4 backdrop-blur-md"
          >
            <div className="flex items-center justify-between gap-2 text-[11px] text-primary-foreground/85">
              <span>Ringkasan Audit Konsistensi</span>
              <span className="inline-flex items-center gap-1 rounded-full bg-primary-foreground/15 px-2.5 py-0.5 font-semibold text-primary-foreground">
                <Sparkles className="h-3 w-3 text-accent" />
                {loading ? "Memuat..." : "SQLite Live"}
              </span>
            </div>

            <div className="mt-3 grid grid-cols-3 gap-2">
              <div className="rounded-2xl bg-primary-foreground/10 px-3 py-2 text-center">
                <p className="font-display text-xl font-bold">
                  {loading ? "—" : (summary?.project_count ?? 0)}
                </p>
                <p className="text-[10px] text-primary-foreground/80">Proyek</p>
              </div>
              <div className="rounded-2xl bg-primary-foreground/10 px-3 py-2 text-center">
                <p className="font-display text-xl font-bold">
                  {loading ? "—" : (summary?.document_count ?? 0)}
                </p>
                <p className="text-[10px] text-primary-foreground/80">Dokumen</p>
              </div>
              <div className="rounded-2xl bg-primary-foreground/10 px-3 py-2 text-center">
                <p className="font-display text-xl font-bold">
                  {loading ? "—" : (summary?.open_revisions ?? 0)}
                </p>
                <p className="text-[10px] text-primary-foreground/80">Revisi Aktif</p>
              </div>
            </div>

            <p className="mt-3 text-[11px] leading-relaxed text-primary-foreground/85">
              {error
                ? error
                : latest
                  ? `Audit terakhir: ${latest.filename} (${latest.total_findings} pemeriksaan · ${counts?.INCONSISTENT ?? 0} inkonsisten, ${counts?.NEEDS_REVIEW ?? 0} perlu ditinjau).`
                  : "Belum ada dokumen yang diaudit. Buat proyek skripsi dan unggah PDF/DOCX untuk memulai analisis otonom."}
            </p>

            <div className="mt-3.5 flex flex-wrap items-center gap-2">
              <Link
                to="/analysis"
                className="inline-flex min-h-[44px] flex-1 items-center justify-center gap-2 rounded-2xl bg-accent px-4 py-2.5 text-sm font-bold text-accent-foreground shadow-sm transition hover:opacity-95 active:scale-[0.99]"
              >
                <FileSearch className="h-4 w-4" />
                Analisis Skripsi
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/chat"
                className="inline-flex min-h-[44px] items-center justify-center gap-1.5 rounded-2xl border border-primary-foreground/25 bg-primary-foreground/10 px-3.5 py-2.5 text-xs font-semibold text-primary-foreground transition hover:bg-primary-foreground/20"
              >
                <MessageCircle className="h-3.5 w-3.5" />
                Tanya AI
              </Link>
            </div>
          </div>
        </div>
      </header>

      {/* Quick Actions Grid 2x2 */}
      <div className="relative -mt-4 grid grid-cols-2 gap-2.5 px-4">
        <Link
          to="/projects"
          className="surface-card interactive-card group flex flex-col justify-between rounded-2xl p-3.5 sm:p-4"
        >
          <div className="flex items-center justify-between">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-secondary text-primary transition-transform duration-300 group-hover:scale-110">
              <FolderKanban className="h-4 w-4 sm:h-5 sm:w-5" />
            </span>
            <ArrowUpRight className="h-4 w-4 text-muted-foreground transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
          </div>
          <div className="mt-2.5">
            <p className="text-sm font-bold leading-tight">Proyek Skripsi</p>
            <p className="mt-0.5 text-[11px] text-muted-foreground">Versi &amp; histori audit</p>
          </div>
        </Link>

        <Link
          to="/analysis"
          className="surface-card interactive-card group flex flex-col justify-between rounded-2xl p-3.5 sm:p-4"
        >
          <div className="flex items-center justify-between">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-secondary text-primary transition-transform duration-300 group-hover:scale-110">
              <FileSearch className="h-4 w-4 sm:h-5 sm:w-5" />
            </span>
            <ArrowUpRight className="h-4 w-4 text-muted-foreground transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
          </div>
          <div className="mt-2.5">
            <p className="text-sm font-bold leading-tight">Analisis Dokumen</p>
            <p className="mt-0.5 text-[11px] text-muted-foreground">Parser &amp; LangGraph</p>
          </div>
        </Link>

        <Link
          to="/report"
          className="interactive-card group flex flex-col justify-between rounded-2xl border border-accent/70 bg-accent p-3.5 text-accent-foreground shadow-soft sm:p-4"
        >
          <div className="flex items-center justify-between">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-card/65 transition-transform duration-300 group-hover:scale-110">
              <ClipboardCheck className="h-4 w-4 sm:h-5 sm:w-5" />
            </span>
            <ArrowUpRight className="h-4 w-4 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
          </div>
          <div className="mt-2.5">
            <p className="text-sm font-bold leading-tight">Laporan Audit</p>
            <p className="mt-0.5 text-[11px] opacity-85">Temuan &amp; kutipan bukti</p>
          </div>
        </Link>

        <Link
          to="/revisions"
          className="surface-card interactive-card group flex flex-col justify-between rounded-2xl p-3.5 sm:p-4"
        >
          <div className="flex items-center justify-between">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-secondary text-primary transition-transform duration-300 group-hover:scale-110">
              <ListChecks className="h-4 w-4 sm:h-5 sm:w-5" />
            </span>
            <ArrowUpRight className="h-4 w-4 text-muted-foreground transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
          </div>
          <div className="mt-2.5">
            <p className="text-sm font-bold leading-tight">Daftar Revisi</p>
            <p className="mt-0.5 text-[11px] text-muted-foreground">
              {summary ? `${summary.open_revisions} tugas aktif` : "Pelacak pekerjaan"}
            </p>
          </div>
        </Link>
      </div>

      <div className="space-y-4 px-4 pt-5">
        <FadeUp index={0}>
          <section aria-labelledby="audit-latest-heading">
            <div className="mb-2.5 flex items-center justify-between">
              <h2 id="audit-latest-heading" className="font-display text-lg font-bold">
                Status Audit Terakhir
              </h2>
              <Link
                to="/report"
                className="inline-flex items-center gap-1 text-xs font-semibold text-primary hover:underline"
              >
                Buka laporan
                <ArrowUpRight className="h-3.5 w-3.5" />
              </Link>
            </div>

            {latest ? (
              <Link
                to="/report"
                className="surface-card interactive-card block space-y-2.5 rounded-2xl p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="inline-block rounded-full bg-secondary px-2.5 py-0.5 text-[10px] font-bold text-primary">
                    {latest.project_title || "Proyek Skripsi"}
                  </span>
                  <span className="text-[11px] font-semibold text-muted-foreground">
                    {latest.model_name}
                  </span>
                </div>
                <p className="truncate text-sm font-bold text-foreground">{latest.filename}</p>
                <AuditStatusGrid counts={counts} />
              </Link>
            ) : (
              <div className="surface-card rounded-2xl border-dashed p-5 text-center text-xs text-muted-foreground">
                Belum ada riwayat pemeriksaan. Unggah dokumen atau coba data demo di halaman{" "}
                <Link to="/analysis" className="font-bold text-primary hover:underline">
                  Analisis
                </Link>
                .
              </div>
            )}
          </section>
        </FadeUp>

        <FadeUp index={1}>
          <section className="surface-card rounded-3xl p-4 sm:p-5">
            <div className="flex items-start gap-3">
              <span className="mt-0.5 grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-secondary text-primary">
                <ShieldCheck className="h-4 w-4" />
              </span>
              <div className="min-w-0 space-y-1.5">
                <h2 className="font-display text-base font-bold text-foreground">
                  Cakupan Analisis &amp; Privasi API
                </h2>
                <p className="text-xs leading-relaxed text-muted-foreground">
                  Thesis Consistency Checker memeriksa konsistensi logis internal (C01–C09)
                  antarbagian skripsi menggunakan <strong>LangGraph</strong>, embedding lokal{" "}
                  <strong>Multilingual MiniLM + ChromaDB</strong>, dan{" "}
                  <strong>Google Gemini</strong>. Dokumen diparsing secara lokal; hanya potongan
                  bukti relevan yang dikirim ke layanan Gemini. Sistem ini bukan pemeriksa
                  plagiarisme maupun pengubah dokumen otomatis.
                </p>
              </div>
            </div>
          </section>
        </FadeUp>
      </div>
    </div>
  );
}
