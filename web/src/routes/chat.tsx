import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useRef, useState } from "react";
import {
  AlertCircle,
  ArrowUpRight,
  BookOpenCheck,
  ChevronDown,
  FileText,
  RotateCcw,
  SendHorizontal,
  Sparkles,
} from "lucide-react";
import { PageHeader } from "@/components/AppShell";
import {
  fetchProjects,
  getStoredSelection,
  saveStoredSelection,
  sendAssistantChat,
  type AssistantCitation,
  type ProjectItem,
} from "@/lib/thesis-api";

export const Route = createFileRoute("/chat")({
  head: () => ({
    meta: [
      { title: "Tanya AI Skripsi — Thesis Consistency Checker" },
      {
        name: "description",
        content:
          "Asisten AI sadar-dokumen Thesis Consistency Checker dengan function calling LangGraph, ChromaDB, dan Google Gemini.",
      },
    ],
  }),
  component: ChatPage,
});

const QUICK_QUESTIONS = [
  "Apa rumusan masalah penelitian saya?",
  "Mengapa tujuan penelitian saya dianggap tidak konsisten?",
  "Tunjukkan bagian metodologi penelitian.",
  "Apa yang perlu saya revisi terlebih dahulu?",
] as const;

type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text?: string;
  citations?: AssistantCitation[];
  usedTools?: string[];
  pending?: boolean;
};

const INITIAL_MESSAGE: ChatMessage = {
  id: "welcome",
  role: "assistant",
  text: "Tanyakan isi skripsi, hasil ekstraksi profil penelitian, temuan ketidakkonsistenan, atau prioritas revisi Anda.",
};

export function ChatPage() {
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [projectId, setProjectId] = useState("");
  const [documentId, setDocumentId] = useState("");
  const [msgs, setMsgs] = useState<ChatMessage[]>([INITIAL_MESSAGE]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [expandedCitations, setExpandedCitations] = useState<Record<string, boolean>>({});
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetchProjects()
      .then((res) => {
        setProjects(res.projects);
        const stored = getStoredSelection();
        const chosenProj = res.projects.find((p) => p.id === stored.projectId) ?? res.projects[0];
        if (chosenProj) {
          setProjectId(chosenProj.id);
          const chosenDoc =
            chosenProj.documents.find((d) => d.id === stored.documentId) ?? chosenProj.documents[0];
          if (chosenDoc) {
            setDocumentId(chosenDoc.id);
          }
        }
      })
      .catch(() => undefined);
  }, []);

  useEffect(() => {
    if (msgs.length > 1 || Boolean(errorMsg)) {
      endRef.current?.scrollIntoView?.({ behavior: "smooth" });
    }
  }, [msgs, errorMsg]);

  const resetChat = () => {
    setErrorMsg(null);
    setExpandedCitations({});
    setMsgs([INITIAL_MESSAGE]);
  };

  const sendQuestion = async (rawText: string) => {
    const trimmed = rawText.trim();
    if (!trimmed || busy) return;

    if (!projectId || !documentId) {
      setErrorMsg("Pilih atau unggah dokumen skripsi di halaman Analisis terlebih dahulu.");
      return;
    }

    const history = msgs
      .filter((m) => m.id !== "welcome" && !m.pending && m.text)
      .slice(-6)
      .map((m) => ({ role: m.role, content: m.text ?? "" }));

    const assistantId = crypto.randomUUID();
    setMsgs((prev) => [
      ...prev,
      { id: crypto.randomUUID(), role: "user", text: trimmed },
      { id: assistantId, role: "assistant", pending: true },
    ]);
    setInput("");
    setErrorMsg(null);
    setBusy(true);

    try {
      const res = await sendAssistantChat({
        project_id: projectId,
        document_id: documentId,
        question: trimmed,
        history,
      });

      setMsgs((prev) =>
        prev.map((m) =>
          m.id === assistantId
            ? {
                id: assistantId,
                role: "assistant",
                text: res.answer,
                citations: res.citations,
                usedTools: res.used_tools,
                pending: false,
              }
            : m,
        ),
      );
    } catch (err) {
      setMsgs((prev) => prev.filter((m) => m.id !== assistantId));
      setErrorMsg(
        err instanceof Error
          ? err.message
          : "Gagal menghubungi asisten AI Thesis Consistency Checker.",
      );
    } finally {
      setBusy(false);
    }
  };

  const activeProject = projects.find((p) => p.id === projectId);

  return (
    <div className="flex min-h-[calc(100vh-8.5rem)] flex-col pb-44">
      <PageHeader
        title="Tanya AI Skripsi"
        sub="Asisten sadar-dokumen berbasis ChromaDB, SQLite, & Gemini Function Calling"
        badge="Document-Aware"
      />

      <div className="mx-4 mt-3 flex flex-wrap items-center justify-between gap-2 rounded-2xl border bg-card px-3 py-2 text-[11px] text-secondary-foreground shadow-sm">
        <div className="flex min-w-0 flex-1 items-center gap-2">
          <BookOpenCheck className="h-3.5 w-3.5 shrink-0 text-primary" />
          <select
            aria-label="Dokumen aktif untuk Tanya AI"
            value={documentId}
            onChange={(e) => {
              const docId = e.target.value;
              setDocumentId(docId);
              saveStoredSelection(projectId, docId);
            }}
            className="min-w-0 flex-1 truncate rounded-lg bg-transparent py-0.5 text-[11px] font-semibold text-foreground outline-none"
          >
            {!activeProject || activeProject.documents.length === 0 ? (
              <option value="">Belum ada dokumen di proyek aktif</option>
            ) : (
              activeProject.documents.map((d) => (
                <option key={d.id} value={d.id}>
                  v{d.version} — {d.filename}
                </option>
              ))
            )}
          </select>
        </div>

        {msgs.length > 1 && (
          <button
            type="button"
            onClick={resetChat}
            className="inline-flex min-h-[30px] shrink-0 items-center gap-1 rounded-full border bg-card px-2.5 py-1 text-[11px] font-semibold text-foreground shadow-sm transition hover:bg-secondary"
          >
            <RotateCcw className="h-3 w-3" />
            Chat baru
          </button>
        )}
      </div>

      <div className="flex-1 space-y-3.5 p-4">
        {msgs.map((m) => {
          const isUser = m.role === "user";
          return (
            <div
              key={m.id}
              className={`animate-fade-up ${
                isUser ? "flex justify-end" : "flex items-start gap-2.5"
              }`}
            >
              {!isUser && (
                <span className="mt-1 grid h-8 w-8 shrink-0 place-items-center rounded-xl bg-primary text-primary-foreground shadow-sm">
                  <Sparkles className="h-4 w-4" />
                </span>
              )}

              <div
                className={
                  isUser
                    ? "max-w-[82%] break-words rounded-2xl rounded-br-md bg-primary px-4 py-2.5 text-sm leading-relaxed text-primary-foreground shadow-sm"
                    : "surface-card min-w-0 flex-1 space-y-2.5 break-words rounded-2xl rounded-tl-md px-4 py-3 text-sm leading-relaxed"
                }
              >
                {isUser ? (
                  <p className="whitespace-pre-line">{m.text}</p>
                ) : m.pending ? (
                  <div className="flex items-center gap-1.5 py-1" aria-label="Menyusun jawaban">
                    <span className="animate-dot-1 h-2 w-2 rounded-full bg-primary" />
                    <span className="animate-dot-2 h-2 w-2 rounded-full bg-primary" />
                    <span className="animate-dot-3 h-2 w-2 rounded-full bg-primary" />
                  </div>
                ) : (
                  <>
                    <p className="whitespace-pre-line">{m.text}</p>

                    {m.usedTools && m.usedTools.length > 0 && (
                      <div className="flex flex-wrap gap-1 pt-1">
                        {Array.from(new Set(m.usedTools)).map((tool) => (
                          <span
                            key={tool}
                            className="rounded-full bg-secondary px-2 py-0.5 text-[10px] font-semibold text-primary"
                          >
                            Tool: {tool}
                          </span>
                        ))}
                      </div>
                    )}

                    {m.citations && m.citations.length > 0 && (
                      <div className="space-y-1.5 border-t pt-2.5">
                        <p className="text-[11px] font-semibold uppercase tracking-[0.08em] text-muted-foreground">
                          Bukti Dokumen Terambil
                        </p>
                        {m.citations.map((c, idx) => {
                          const key = `${m.id}:${idx}`;
                          const isOpen = Boolean(expandedCitations[key]);
                          return (
                            <div key={key} className="rounded-xl border bg-background/60">
                              <button
                                type="button"
                                aria-expanded={isOpen}
                                onClick={() =>
                                  setExpandedCitations((prev) => ({ ...prev, [key]: !prev[key] }))
                                }
                                className="flex w-full items-center justify-between gap-2 px-3 py-2 text-left text-[11px] font-semibold text-foreground"
                              >
                                <span className="flex min-w-0 items-center gap-1.5 truncate">
                                  <FileText className="h-3 w-3 shrink-0 text-primary" />
                                  <span className="truncate">
                                    {c.chapter || c.section}
                                    {c.page_number ? ` · Hal. ${c.page_number}` : ""}
                                  </span>
                                </span>
                                <ChevronDown
                                  className={`h-3.5 w-3.5 shrink-0 transition-transform ${
                                    isOpen ? "rotate-180" : ""
                                  }`}
                                />
                              </button>
                              {isOpen && (
                                <p className="border-t px-3 py-2 text-xs italic leading-relaxed text-muted-foreground">
                                  “{c.quote}”
                                </p>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </>
                )}
              </div>
            </div>
          );
        })}

        {errorMsg && (
          <div
            role="alert"
            className="animate-fade-up flex items-start gap-2 rounded-2xl border border-destructive/40 bg-red-50/90 p-3.5 text-xs text-red-950"
          >
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-destructive" />
            <p className="font-semibold">{errorMsg}</p>
          </div>
        )}

        {msgs.length === 1 && !errorMsg && (
          <div className="space-y-2 pt-1">
            <p className="text-[11px] font-semibold uppercase tracking-[0.12em] text-muted-foreground">
              Pertanyaan Cepat
            </p>
            <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
              {QUICK_QUESTIONS.map((q) => (
                <button
                  key={q}
                  type="button"
                  disabled={busy}
                  onClick={() => {
                    window.dispatchEvent(
                      new CustomEvent("thesis-consistency-tour-tried", { detail: "chat-input" }),
                    );
                    void sendQuestion(q);
                  }}
                  className="surface-card interactive-card flex min-h-[52px] items-center justify-between gap-2 rounded-2xl p-3 text-left text-xs font-semibold text-foreground transition hover:border-primary/40 disabled:opacity-50"
                >
                  <span className="leading-snug">{q}</span>
                  <ArrowUpRight className="h-3.5 w-3.5 shrink-0 text-primary" />
                </button>
              ))}
            </div>
          </div>
        )}

        <div ref={endRef} className="h-2 scroll-mb-40" />
      </div>

      <div
        data-tour="chat-input"
        className="fixed bottom-[calc(7.2rem+env(safe-area-inset-bottom))] left-1/2 z-20 w-[calc(100%-1.5rem)] max-w-[416px] -translate-x-1/2 space-y-1.5"
      >
        <p className="px-1 text-center text-[10px] font-medium text-muted-foreground">
          Jawaban bersumber dari dokumen aktif &amp; hasil audit konsistensi skripsi.
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void sendQuestion(input);
          }}
          className="surface-card flex items-center gap-2 rounded-2xl border bg-card/95 p-1.5 pl-3.5 shadow-soft backdrop-blur-md"
        >
          <input
            aria-label="Pertanyaan tentang skripsi"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            maxLength={1500}
            placeholder="Tanyakan isi atau temuan skripsi Anda…"
            className="min-w-0 flex-1 bg-transparent py-2 text-sm outline-none placeholder:text-muted-foreground"
          />
          <button
            type="submit"
            disabled={busy || !input.trim()}
            aria-label="Kirim pertanyaan"
            className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-primary text-primary-foreground shadow-sm transition active:scale-95 disabled:opacity-40"
          >
            <SendHorizontal className="h-4 w-4" />
          </button>
        </form>
      </div>
    </div>
  );
}
