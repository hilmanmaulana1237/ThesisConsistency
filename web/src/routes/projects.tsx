import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { ArrowUpRight, FileText, FolderKanban, Plus, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { PageHeader } from "@/components/AppShell";
import { FadeUp } from "@/components/Motion";
import {
  createProject,
  deleteProject,
  fetchProjects,
  saveStoredSelection,
  type ProjectItem,
} from "@/lib/thesis-api";

export const Route = createFileRoute("/projects")({
  head: () => ({
    meta: [
      { title: "Proyek Skripsi — Thesis Consistency Checker" },
      {
        name: "description",
        content: "Buat dan kelola proyek skripsi, versi dokumen, serta histori audit konsistensi.",
      },
    ],
  }),
  component: ProjectsPage,
});

export function ProjectsPage() {
  const navigate = useNavigate();
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");

  const load = async () => {
    setLoading(true);
    try {
      const res = await fetchProjects();
      setProjects(res.projects);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Gagal memuat proyek.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || creating) {
      toast.error("Masukkan judul proyek skripsi.");
      return;
    }
    setCreating(true);
    try {
      const res = await createProject(title.trim(), description.trim());
      setProjects((prev) => [res.project, ...prev]);
      saveStoredSelection(res.project.id, "");
      setTitle("");
      setDescription("");
      toast.success("Proyek skripsi berhasil dibuat.");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Gagal membuat proyek.");
    } finally {
      setCreating(false);
    }
  };

  const handleDelete = async (projectId: string, projectTitle: string) => {
    try {
      await deleteProject(projectId);
      setProjects((prev) => prev.filter((p) => p.id !== projectId));
      toast.success(`Proyek "${projectTitle}" dihapus.`);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Gagal menghapus proyek.");
    }
  };

  const openDocument = (projectId: string, documentId: string, target: "/analysis" | "/report") => {
    saveStoredSelection(projectId, documentId);
    void navigate({ to: target });
  };

  return (
    <div className="pb-8">
      <PageHeader
        title="Proyek Skripsi"
        sub="Kelola proyek, versi dokumen PDF/DOCX, dan riwayat analisis"
        badge={`${projects.length} Proyek`}
      />

      <div className="space-y-4 p-4">
        <FadeUp index={0}>
          <form
            data-tour="projects-create"
            onSubmit={handleCreate}
            className="surface-card space-y-3 rounded-3xl p-4 sm:p-5"
          >
            <div className="flex items-center gap-2">
              <span className="grid h-8 w-8 place-items-center rounded-xl bg-secondary text-primary">
                <FolderKanban className="h-4 w-4" />
              </span>
              <h2 className="font-display text-base font-bold text-foreground">
                Buat Proyek Skripsi Baru
              </h2>
            </div>

            <label htmlFor="project-title" className="block">
              <span className="text-xs font-semibold text-foreground">Judul Proyek</span>
              <input
                id="project-title"
                name="projectTitle"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Mis. Prediksi Kelulusan Mahasiswa"
                className="mt-1 w-full rounded-xl border bg-background px-3 py-2 text-sm outline-none focus:border-primary"
              />
            </label>

            <label htmlFor="project-desc" className="block">
              <span className="text-xs font-semibold text-foreground">Catatan / Deskripsi</span>
              <textarea
                id="project-desc"
                name="projectDescription"
                rows={2}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Opsional: nama pembimbing, bab yang direvisi..."
                className="mt-1 w-full resize-none rounded-xl border bg-background px-3 py-2 text-xs outline-none focus:border-primary"
              />
            </label>

            <button
              type="submit"
              disabled={creating || !title.trim()}
              className="inline-flex min-h-[42px] w-full items-center justify-center gap-1.5 rounded-xl bg-primary px-4 py-2 text-xs font-bold text-primary-foreground shadow-sm transition hover:bg-primary/90 disabled:opacity-50"
            >
              <Plus className="h-4 w-4" />
              {creating ? "Menyimpan..." : "Simpan Proyek"}
            </button>
          </form>
        </FadeUp>

        <FadeUp index={1} className="space-y-3">
          {loading ? (
            <div className="surface-card rounded-2xl p-5 text-center text-xs text-muted-foreground">
              Memuat daftar proyek dari SQLite...
            </div>
          ) : projects.length === 0 ? (
            <div className="surface-card rounded-2xl border-dashed p-5 text-center text-xs text-muted-foreground">
              Belum ada proyek skripsi. Buat proyek pertama di atas untuk mulai mengunggah dokumen.
            </div>
          ) : (
            projects.map((proj) => (
              <article key={proj.id} className="surface-card space-y-3 rounded-3xl p-4 sm:p-5">
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <h3 className="font-display text-base font-bold text-foreground">
                      {proj.title}
                    </h3>
                    {proj.description && (
                      <p className="mt-0.5 text-xs text-muted-foreground">{proj.description}</p>
                    )}
                  </div>
                  <button
                    type="button"
                    aria-label={`Hapus proyek ${proj.title}`}
                    onClick={() => handleDelete(proj.id, proj.title)}
                    className="rounded-xl p-2 text-muted-foreground transition hover:bg-red-50 hover:text-destructive"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>

                {proj.documents.length > 0 ? (
                  <div className="space-y-2">
                    <p className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
                      Versi Dokumen ({proj.documents.length})
                    </p>
                    {proj.documents.map((doc) => (
                      <div
                        key={doc.id}
                        className="space-y-2 rounded-2xl border bg-background/70 p-3 text-xs"
                      >
                        <div className="min-w-0">
                          <p className="flex items-center gap-1.5 truncate font-semibold text-foreground">
                            <FileText className="h-3.5 w-3.5 shrink-0 text-primary" />
                            <span className="truncate">{doc.filename}</span>
                          </p>
                          <div className="mt-1 flex flex-wrap items-center gap-1.5 text-[10px] text-muted-foreground">
                            <span>
                              v{doc.version} · {doc.file_type.toUpperCase()}
                              {doc.page_count ? ` · ${doc.page_count} hlm` : ""}
                            </span>
                            {doc.latest_analysis_status && (
                              <span className="rounded-full bg-secondary px-2 py-0.5 font-bold text-primary">
                                Audit: {doc.latest_analysis_status}
                              </span>
                            )}
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <button
                            type="button"
                            onClick={() => openDocument(proj.id, doc.id, "/analysis")}
                            className="min-h-[34px] flex-1 rounded-xl bg-secondary px-3 py-1.5 text-[11px] font-bold text-primary hover:bg-primary hover:text-primary-foreground"
                          >
                            Analisis
                          </button>
                          {doc.latest_analysis_id && (
                            <button
                              type="button"
                              onClick={() => openDocument(proj.id, doc.id, "/report")}
                              className="min-h-[34px] flex-1 rounded-xl border bg-card px-3 py-1.5 text-[11px] font-semibold text-foreground hover:bg-secondary"
                            >
                              Laporan
                            </button>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <button
                    type="button"
                    onClick={() => openDocument(proj.id, "", "/analysis")}
                    className="inline-flex w-full items-center justify-center gap-1.5 rounded-xl bg-secondary px-3 py-2 text-xs font-bold text-primary hover:bg-primary hover:text-primary-foreground"
                  >
                    Unggah Dokumen Pertama
                    <ArrowUpRight className="h-3.5 w-3.5" />
                  </button>
                )}
              </article>
            ))
          )}
        </FadeUp>
      </div>
    </div>
  );
}
