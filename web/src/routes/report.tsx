import { createFileRoute, Link } from "@tanstack/react-router";
import {
  AlertCircle,
  AlertTriangle,
  CheckCircle2,
  ChevronDown,
  ClipboardCheck,
  Download,
  HelpCircle,
  ListChecks,
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { toast } from "sonner";
import { PageHeader } from "@/components/AppShell";
import { AuditStatusGrid } from "@/components/AuditStatusGrid";
import { FadeUp } from "@/components/Motion";
import {
  fetchLatestReport,
  getStoredSelection,
  type ConsistencyReportPayload,
  type ConsistencyStatus,
} from "@/lib/thesis-api";

export const Route = createFileRoute("/report")({
  head: () => ({
    meta: [
      { title: "Laporan Konsistensi — Thesis Consistency Checker" },
      {
        name: "description",
        content:
          "Lihat seluruh temuan konsistensi skripsi berbasis bukti dokumen, tingkat prioritas, rekomendasi, serta ekspor Markdown dan JSON.",
      },
    ],
  }),
  component: ReportPage,
});

const STATUS_FILTERS: Array<ConsistencyStatus | "ALL"> = [
  "ALL",
  "INCONSISTENT",
  "NEEDS_REVIEW",
  "CONSISTENT",
  "INSUFFICIENT_EVIDENCE",
];

const FILTER_LABELS: Record<ConsistencyStatus | "ALL", string> = {
  ALL: "Semua",
  INCONSISTENT: "Tidak Selaras",
  NEEDS_REVIEW: "Tinjau",
  CONSISTENT: "Konsisten",
  INSUFFICIENT_EVIDENCE: "Kurang Bukti",
};

const STATUS_STYLE: Record<
  ConsistencyStatus,
  { label: string; badge: string; icon: typeof CheckCircle2 }
> = {
  CONSISTENT: {
    label: "Konsisten",
    badge: "border-emerald-200 bg-emerald-50 text-emerald-800",
    icon: CheckCircle2,
  },
  NEEDS_REVIEW: {
    label: "Perlu Ditinjau",
    badge: "border-amber-300 bg-amber-50 text-amber-900",
    icon: AlertTriangle,
  },
  INCONSISTENT: {
    label: "Tidak Selaras",
    badge: "border-red-300 bg-red-50 text-red-900",
    icon: AlertCircle,
  },
  INSUFFICIENT_EVIDENCE: {
    label: "Bukti Kurang",
    badge: "border-slate-300 bg-slate-50 text-slate-800",
    icon: HelpCircle,
  },
};

export function ReportPage() {
  const [report, setReport] = useState<ConsistencyReportPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState<ConsistencyStatus | "ALL">("ALL");
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});

  useEffect(() => {
    const stored = getStoredSelection();
    fetchLatestReport(stored.documentId || undefined)
      .then((res) => setReport(res.report))
      .catch((err) => {
        toast.error(err instanceof Error ? err.message : "Gagal memuat laporan.");
      })
      .finally(() => setLoading(false));
  }, []);

  const filteredFindings = useMemo(() => {
    if (!report) return [];
    if (statusFilter === "ALL") return report.findings;
    return report.findings.filter((f) => f.status === statusFilter);
  }, [report, statusFilter]);

  const toggle = (id: string) => setExpanded((prev) => ({ ...prev, [id]: !prev[id] }));

  return (
    <div className="pb-8">
      <PageHeader
        title="Laporan Konsistensi"
        sub="Temuan berbasis bukti kutipan dokumen, alasan, dan rekomendasi perbaikan"
        badge={report ? `${report.summary.total_findings} Temuan` : "Audit Report"}
      />

      <div className="space-y-4 p-4">
        {loading ? (
          <div className="surface-card rounded-2xl p-5 text-center text-xs text-muted-foreground">
            Memuat laporan konsistensi dari database...
          </div>
        ) : !report ? (
          <div className="surface-card rounded-2xl border-dashed p-5 text-center text-xs text-muted-foreground">
            Belum ada laporan audit. Jalankan analisis terlebih dahulu di halaman{" "}
            <Link to="/analysis" className="font-bold text-primary hover:underline">
              Analisis Dokumen
            </Link>
            .
          </div>
        ) : (
          <>
            <FadeUp index={0}>
              <section className="surface-card space-y-3 rounded-3xl p-4 sm:p-5">
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <span className="inline-flex items-center gap-1 rounded-full bg-secondary px-2.5 py-0.5 text-[10px] font-bold text-primary">
                      <ClipboardCheck className="h-3 w-3" />
                      {report.project.title}
                    </span>
                    <h2 className="mt-1.5 truncate font-display text-base font-bold text-foreground">
                      {report.document.filename} (v{report.document.version})
                    </h2>
                    <p className="mt-0.5 text-[11px] text-muted-foreground">
                      Model: {report.analysis.model_name}
                    </p>
                  </div>
                </div>

                <AuditStatusGrid counts={report.summary.status_counts} />

                <div className="flex flex-wrap gap-2">
                  <a
                    href={`/api/reports/${report.analysis.analysis_id}/export?fmt=markdown`}
                    className="inline-flex min-h-[38px] flex-1 items-center justify-center gap-1.5 rounded-xl bg-primary px-3 py-2 text-xs font-bold text-primary-foreground hover:bg-primary/90"
                  >
                    <Download className="h-3.5 w-3.5" />
                    Ekspor Markdown
                  </a>
                  <a
                    href={`/api/reports/${report.analysis.analysis_id}/export?fmt=json`}
                    className="inline-flex min-h-[38px] items-center justify-center gap-1.5 rounded-xl border bg-card px-3 py-2 text-xs font-semibold text-foreground hover:bg-secondary"
                  >
                    <Download className="h-3.5 w-3.5 text-primary" />
                    JSON
                  </a>
                  <Link
                    to="/revisions"
                    className="inline-flex min-h-[38px] items-center justify-center gap-1.5 rounded-xl bg-secondary px-3 py-2 text-xs font-bold text-primary hover:bg-primary hover:text-primary-foreground"
                  >
                    <ListChecks className="h-3.5 w-3.5" />
                    Revisi
                  </Link>
                </div>
              </section>
            </FadeUp>

            <FadeUp index={1}>
              <div className="flex flex-wrap gap-1.5">
                {STATUS_FILTERS.map((st) => (
                  <button
                    key={st}
                    type="button"
                    onClick={() => setStatusFilter(st)}
                    className={`rounded-full px-2.5 py-1 text-[11px] font-semibold transition ${
                      statusFilter === st
                        ? "bg-primary text-primary-foreground shadow-sm"
                        : "surface-card text-muted-foreground hover:text-foreground"
                    }`}
                  >
                    {FILTER_LABELS[st]}
                  </button>
                ))}
              </div>
            </FadeUp>

            <FadeUp index={2} className="space-y-3">
              {filteredFindings.length === 0 ? (
                <div className="surface-card rounded-2xl border-dashed p-5 text-center text-xs text-muted-foreground">
                  Tidak ada temuan dengan status ini.
                </div>
              ) : (
                filteredFindings.map((item) => {
                  const style = STATUS_STYLE[item.status] ?? STATUS_STYLE.INSUFFICIENT_EVIDENCE;
                  const StatusIcon = style.icon;
                  const key = item.finding_id || item.finding_code || item.title;
                  const isOpen = Boolean(expanded[key]);

                  return (
                    <article key={key} className="surface-card space-y-2.5 rounded-3xl p-4 sm:p-5">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span
                          className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[10px] font-bold ${style.badge}`}
                        >
                          <StatusIcon className="h-3 w-3" />
                          {style.label}
                        </span>
                        <span className="rounded-full bg-secondary px-2.5 py-0.5 text-[10px] font-bold text-primary">
                          {item.finding_id} · Prioritas {item.severity}
                        </span>
                      </div>

                      <p className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">
                        {item.category}
                      </p>
                      <h3 className="font-display text-base font-bold text-foreground">
                        {item.title}
                      </h3>
                      <p className="text-xs leading-relaxed text-muted-foreground">
                        {item.explanation}
                      </p>

                      <div className="rounded-2xl border bg-background/70">
                        <button
                          type="button"
                          aria-expanded={isOpen}
                          onClick={() => toggle(key)}
                          className="flex w-full items-center justify-between gap-2 px-3 py-2 text-left text-[11px] font-bold text-foreground"
                        >
                          <span>Lihat Bukti Kutipan Dokumen</span>
                          <ChevronDown
                            className={`h-3.5 w-3.5 shrink-0 transition-transform ${
                              isOpen ? "rotate-180" : ""
                            }`}
                          />
                        </button>
                        {isOpen && (
                          <div className="space-y-2 border-t px-3 py-2.5 text-xs">
                            <div>
                              <p className="font-bold text-primary">
                                {item.section_a.name}
                                {item.section_a.location ? ` (${item.section_a.location})` : ""}
                              </p>
                              <p className="mt-0.5 italic text-muted-foreground">
                                “{item.section_a.evidence || "Tidak tersedia"}”
                              </p>
                            </div>
                            <div>
                              <p className="font-bold text-primary">
                                {item.section_b.name}
                                {item.section_b.location ? ` (${item.section_b.location})` : ""}
                              </p>
                              <p className="mt-0.5 italic text-muted-foreground">
                                “{item.section_b.evidence || "Tidak tersedia"}”
                              </p>
                            </div>
                          </div>
                        )}
                      </div>

                      <div className="rounded-2xl bg-secondary/55 p-3 text-xs">
                        <p className="font-bold text-primary">Rekomendasi Perbaikan</p>
                        <p className="mt-0.5 leading-relaxed text-foreground">
                          {item.recommendation}
                        </p>
                      </div>
                    </article>
                  );
                })
              )}
            </FadeUp>
          </>
        )}
      </div>
    </div>
  );
}
