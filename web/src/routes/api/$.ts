import { createFileRoute } from "@tanstack/react-router";

const BACKEND_BASE = (
  process.env["THESIS_CONSISTENCY_API_BASE_URL"]?.trim() || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

async function proxyToBackend(request: Request, splat: string): Promise<Response> {
  const url = new URL(request.url);
  const cleanSplat = splat.replace(/^\/+/, "");
  const targetPath = cleanSplat === "health" ? "/health" : `/v1/${cleanSplat}`;
  const targetUrl = `${BACKEND_BASE}${targetPath}${url.search}`;

  const headers = new Headers();
  const contentType = request.headers.get("content-type");
  if (contentType) {
    headers.set("content-type", contentType);
  }

  const init: RequestInit = {
    method: request.method,
    headers,
  };

  if (request.method !== "GET" && request.method !== "HEAD") {
    init.body = await request.arrayBuffer();
  }

  try {
    const upstream = await fetch(targetUrl, init);
    const outHeaders = new Headers();
    const outType = upstream.headers.get("content-type");
    if (outType) outHeaders.set("content-type", outType);
    const disp = upstream.headers.get("content-disposition");
    if (disp) outHeaders.set("content-disposition", disp);
    outHeaders.set("cache-control", "no-store");

    return new Response(upstream.body, {
      status: upstream.status,
      headers: outHeaders,
    });
  } catch {
    return new Response(
      JSON.stringify({
        detail:
          "Server backend Python Thesis Consistency Checker (FastAPI) tidak dapat dihubungi. Pastikan uvicorn api.server:app berjalan di port 8000.",
      }),
      {
        status: 503,
        headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
      },
    );
  }
}

export const Route = createFileRoute("/api/$")({
  server: {
    handlers: {
      GET: async ({ request, params }) => proxyToBackend(request, params._splat ?? ""),
      POST: async ({ request, params }) => proxyToBackend(request, params._splat ?? ""),
      PATCH: async ({ request, params }) => proxyToBackend(request, params._splat ?? ""),
      DELETE: async ({ request, params }) => proxyToBackend(request, params._splat ?? ""),
    },
  },
});
