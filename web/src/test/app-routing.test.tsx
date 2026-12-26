import { render, screen } from "@testing-library/react";
import fs from "node:fs";
import path from "node:path";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AnalysisPage } from "@/routes/analysis";
import { ChatPage } from "@/routes/chat";
import { DashboardPage } from "@/routes/index";
import { ProjectsPage } from "@/routes/projects";
import { ReportPage } from "@/routes/report";
import { RevisionsPage } from "@/routes/revisions";

vi.mock("@tanstack/react-router", async () => {
  const actual =
    await vi.importActual<typeof import("@tanstack/react-router")>("@tanstack/react-router");
  return {
    ...actual,
    Link: ({
      children,
      to,
      ...rest
    }: {
      children: React.ReactNode;
      to: string;
      [k: string]: unknown;
    }) => (
      <a href={to} {...rest}>
        {children}
      </a>
    ),
    useNavigate: () => vi.fn(),
    useRouterState: () => "/",
  };
});

describe("Thesis Consistency Checker PWA Pages & Assets", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input);
        if (url.includes("/api/dashboard")) {
          return new Response(
            JSON.stringify({
              project_count: 2,
              document_count: 3,
              open_revisions: 4,
              total_revisions: 6,
              latest_run: null,
            }),
            { status: 200, headers: { "Content-Type": "application/json" } },
          );
        }
        if (url.includes("/api/projects")) {
          return new Response(JSON.stringify({ projects: [] }), {
            status: 200,
            headers: { "Content-Type": "application/json" },
          });
        }
        if (url.includes("/api/demos")) {
          return new Response(JSON.stringify({ demos: [] }), {
            status: 200,
            headers: { "Content-Type": "application/json" },
          });
        }
        if (url.includes("/api/reports/latest")) {
          return new Response(JSON.stringify({ report: null }), {
            status: 200,
            headers: { "Content-Type": "application/json" },
          });
        }
        if (url.includes("/api/revisions")) {
          return new Response(JSON.stringify({ tasks: [] }), {
            status: 200,
            headers: { "Content-Type": "application/json" },
          });
        }
        return new Response("{}", { status: 200 });
      }),
    );
  });

  it("renders Dashboard with real SQLite summary metrics", async () => {
    render(<DashboardPage />);
    expect(screen.getByText("Thesis Consistency")).toBeInTheDocument();
    expect(await screen.findByText("Proyek")).toBeInTheDocument();
    expect(await screen.findByText("2")).toBeInTheDocument();
    expect(screen.getByText("Analisis Skripsi")).toBeInTheDocument();
  });

  it("renders Projects page form", async () => {
    render(<ProjectsPage />);
    expect(screen.getByText("Proyek Skripsi")).toBeInTheDocument();
    expect(screen.getByText("Buat Proyek Skripsi Baru")).toBeInTheDocument();
    expect(await screen.findByText(/Belum ada proyek skripsi/i)).toBeInTheDocument();
  });

  it("renders Analysis, Report, Revisions, and Chat pages", async () => {
    const a = render(<AnalysisPage />);
    expect(screen.getByText("Analisis Dokumen")).toBeInTheDocument();
    expect(await screen.findByText(/Muat Dokumen Demo Sintetis/i)).toBeInTheDocument();
    a.unmount();

    const r = render(<ReportPage />);
    expect(screen.getByText("Laporan Konsistensi")).toBeInTheDocument();
    expect(await screen.findByText(/Belum ada laporan audit/i)).toBeInTheDocument();
    r.unmount();

    const rev = render(<RevisionsPage />);
    expect(screen.getByText("Pelacak Revisi")).toBeInTheDocument();
    expect(await screen.findByText(/Progres Revisi Skripsi/i)).toBeInTheDocument();
    rev.unmount();

    const c = render(<ChatPage />);
    expect(screen.getByText("Tanya AI Skripsi")).toBeInTheDocument();
    expect(await screen.findByText(/Apa rumusan masalah penelitian saya/i)).toBeInTheDocument();
    c.unmount();
  });

  it("provides valid PWA manifest and service worker", () => {
    const manifestPath = path.resolve(process.cwd(), "public/manifest.webmanifest");
    const swPath = path.resolve(process.cwd(), "public/sw.js");
    expect(fs.existsSync(manifestPath)).toBe(true);
    expect(fs.existsSync(swPath)).toBe(true);
    const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8")) as {
      name: string;
      display: string;
      icons: unknown[];
    };
    expect(manifest.name).toContain("Thesis Consistency Checker");
    expect(manifest.display).toBe("standalone");
    expect(manifest.icons.length).toBeGreaterThanOrEqual(2);
  });
});
