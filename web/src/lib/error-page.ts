export function renderErrorPage(): string {
  return `<!doctype html>
<html lang="id">
  <head>
    <meta charset="utf-8" />
    <title>Halaman gagal dimuat — Thesis Consistency Checker</title>
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <style>
      body { font: 15px/1.5 system-ui, -apple-system, sans-serif; background: #f6f5fc; color: #22234b; display: grid; place-items: center; min-height: 100vh; margin: 0; padding: 1.5rem; }
      .card { max-width: 28rem; width: 100%; text-align: center; padding: 2rem; background: #fff; border-radius: 1.5rem; border: 1px solid #e2e0f3; }
      h1 { font-size: 1.25rem; margin: 0 0 0.5rem; }
      p { color: #52537a; margin: 0 0 1.5rem; }
      .actions { display: flex; gap: 0.5rem; justify-content: center; flex-wrap: wrap; }
      a, button { padding: 0.55rem 1rem; border-radius: 0.75rem; font: inherit; font-weight: 600; cursor: pointer; text-decoration: none; border: 1px solid transparent; }
      .primary { background: #272861; color: #fff; }
      .secondary { background: #fff; color: #272861; border-color: #d7d5ee; }
    </style>
  </head>
  <body>
    <div class="card">
      <h1>Halaman gagal dimuat</h1>
      <p>Terjadi gangguan saat memuat halaman Thesis Consistency Checker. Silakan coba muat ulang atau kembali ke Beranda.</p>
      <div class="actions">
        <button class="primary" onclick="location.reload()">Coba lagi</button>
        <a class="secondary" href="/">Ke Beranda</a>
      </div>
    </div>
  </body>
</html>`;
}
