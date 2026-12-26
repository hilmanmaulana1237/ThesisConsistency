import { createFileRoute, Link } from "@tanstack/react-router";
import { CheckCircle2, Clock, ListChecks, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { PageHeader } from "@/components/AppShell";
import { FadeUp, SmoothProgress } from "@/components/Motion";
import {
  deleteRevisionTask,
  fetchRevisions,
  getStoredSelection,
  updateRevisionStatus,
  type RevisionStatus,
  type RevisionTaskItem,
} from "@/lib/thesis-api";

export const Route = createFileRoute("/revisions")({
  head: () => ({
    meta: [
      { title: "Pelacak Revisi — Thesis Consistency Checker" },
      {
        name: "description",
        content: "Kelola daftar pekerjaan revisi skripsi hasil temuan audit konsistensi.",
      },
    ],
  }),
  component: RevisionsPage,
});

const STATUS_OPTIONS: Array<{ value: RevisionStatus; label: string }> = [
  { value: "pending", label: "Pending" },
  { value: "in_progress", label: "Dikerjakan" },
  { value: "completed", label: "Selesai" },
];

export function RevisionsPage() {
  const [tasks, setTasks] = useState<RevisionTaskItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const stored = getStoredSelection();
    fetchRevisions(stored.projectId || undefined)
      .then((res) => setTasks(res.tasks))
      .catch((err) => {
        toast.error(err instanceof Error ? err.message : "Gagal memuat daftar revisi.");
      })
      .finally(() => setLoading(false));
  }, []);

  const completedCount = tasks.filter((t) => t.status === "completed").length;
  const percent = tasks.length > 0 ? Math.round((completedCount / tasks.length) * 100) : 0;

  const handleStatusChange = async (taskId: string, nextStatus: RevisionStatus) => {
    try {
      await updateRevisionStatus(taskId, nextStatus);
      setTasks((prev) => prev.map((t) => (t.id === taskId ? { ...t, status: nextStatus } : t)));
      toast.success("Status tugas revisi diperbarui.");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Gagal memperbarui status.");
    }
  };

  const handleDelete = async (taskId: string) => {
    try {
      await deleteRevisionTask(taskId);
      setTasks((prev) => prev.filter((t) => t.id !== taskId));
      toast.success("Tugas revisi dihapus.");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Gagal menghapus tugas.");
    }
  };

  return (
    <div className="pb-8">
      <PageHeader
        title="Pelacak Revisi"
        sub="Daftar pekerjaan perbaikan yang dihasilkan dari temuan audit"
        badge={`${completedCount}/${tasks.length} Selesai`}
      />

      <div className="space-y-4 p-4">
        <FadeUp index={0}>
          <section className="surface-card space-y-3 rounded-3xl p-4 sm:p-5">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="grid h-8 w-8 place-items-center rounded-xl bg-secondary text-primary">
                  <ListChecks className="h-4 w-4" />
                </span>
                <div>
                  <h2 className="font-display text-base font-bold text-foreground">
                    Progres Revisi Skripsi
                  </h2>
                  <p className="text-[11px] text-muted-foreground">
                    {completedCount} dari {tasks.length} tugas ditandai selesai
                  </p>
                </div>
              </div>
              <span className="rounded-full bg-secondary px-2.5 py-1 text-xs font-bold text-primary">
                {percent}%
              </span>
            </div>
            <SmoothProgress percent={percent} />
          </section>
        </FadeUp>

        <FadeUp index={1} className="space-y-3">
          {loading ? (
            <div className="surface-card rounded-2xl p-5 text-center text-xs text-muted-foreground">
              Memuat tugas revisi...
            </div>
          ) : tasks.length === 0 ? (
            <div className="surface-card space-y-2.5 rounded-2xl border-dashed p-5 text-center text-xs text-muted-foreground">
              <p>
                Belum ada tugas revisi. Jalankan audit pada dokumen di{" "}
                <Link to="/analysis" className="font-bold text-primary hover:underline">
                  Analisis Dokumen
                </Link>{" "}
                agar agent menyusun rencana revisi secara otomatis.
              </p>
              <Link
                to="/report"
                className="inline-flex min-h-[36px] items-center justify-center rounded-xl bg-secondary px-3.5 py-1.5 text-xs font-bold text-primary hover:bg-primary hover:text-primary-foreground"
              >
                Kembali ke Laporan Audit
              </Link>
            </div>
          ) : (
            tasks.map((task) => (
              <article key={task.id} className="surface-card space-y-2.5 rounded-3xl p-4">
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <span className="inline-flex items-center gap-1 rounded-full bg-secondary px-2 py-0.5 text-[10px] font-bold text-primary">
                      {task.finding_code} · {task.finding_severity}
                    </span>
                    <h3 className="mt-1 text-sm font-bold text-foreground">{task.task_title}</h3>
                    {task.task_description && (
                      <p className="mt-0.5 text-xs leading-relaxed text-muted-foreground">
                        {task.task_description}
                      </p>
                    )}
                    {task.finding_title && (
                      <p className="mt-1 text-[10px] font-medium text-muted-foreground">
                        Sumber temuan: {task.finding_title}
                      </p>
                    )}
                  </div>
                  <button
                    type="button"
                    aria-label={`Hapus tugas ${task.task_title}`}
                    onClick={() => handleDelete(task.id)}
                    className="rounded-xl p-1.5 text-muted-foreground transition hover:bg-red-50 hover:text-destructive"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>

                <div className="grid grid-cols-3 gap-1.5 pt-1">
                  {STATUS_OPTIONS.map((opt) => {
                    const active = task.status === opt.value;
                    return (
                      <button
                        key={opt.value}
                        type="button"
                        onClick={() => handleStatusChange(task.id, opt.value)}
                        className={`inline-flex min-h-[34px] items-center justify-center gap-1 rounded-xl border px-2 py-1 text-[11px] font-bold transition ${
                          active
                            ? "border-primary bg-primary text-primary-foreground shadow-sm"
                            : "bg-background/70 text-muted-foreground hover:text-foreground"
                        }`}
                      >
                        {opt.value === "completed" ? (
                          <CheckCircle2 className="h-3 w-3" />
                        ) : (
                          <Clock className="h-3 w-3" />
                        )}
                        {opt.label}
                      </button>
                    );
                  })}
                </div>
              </article>
            ))
          )}
        </FadeUp>
      </div>
    </div>
  );
}
