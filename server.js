// Minimal static server, no deps.
//  - GET /health            -> "ok"
//  - GET /assets/<file>     -> static files from ./assets, correct mime, 1-day cache
//  - everything else        -> index.html (any path), so /, /lv, /?utm_source=... all work
const http = require("http");
const fs = require("fs");
const path = require("path");
const PORT = process.env.PORT || 3000;
const ROOT = __dirname;
const ASSETS = path.join(ROOT, "assets");
const html = fs.readFileSync(path.join(ROOT, "index.html"));
const MIME = {
  ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
  ".svg": "image/svg+xml", ".avif": "image/avif", ".ico": "image/x-icon", ".mp3": "audio/mpeg", ".json": "application/json"
};
const SEC = { "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer-when-downgrade" };

http.createServer((req, res) => {
  const url = (req.url || "/").split("?")[0];
  if (url === "/health") { res.writeHead(200, { "Content-Type": "text/plain" }); return res.end("ok"); }
  if (req.method !== "GET" && req.method !== "HEAD") { res.writeHead(405); return res.end(); }

  if (url.startsWith("/assets/")) {
    let rel;
    try { rel = decodeURIComponent(url.slice("/assets/".length)); } catch (e) { res.writeHead(400); return res.end(); }
    const file = path.normalize(path.join(ASSETS, rel));
    if (file !== ASSETS && !file.startsWith(ASSETS + path.sep)) { res.writeHead(403); return res.end(); }
    return fs.readFile(file, (err, buf) => {
      if (err) { res.writeHead(404, { "Content-Type": "text/plain" }); return res.end("not found"); }
      res.writeHead(200, Object.assign({
        "Content-Type": MIME[path.extname(file).toLowerCase()] || "application/octet-stream",
        "Content-Length": buf.length,
        "Cache-Control": "public, max-age=86400"
      }, SEC));
      res.end(req.method === "HEAD" ? undefined : buf);
    });
  }

  res.writeHead(200, Object.assign({ "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-cache" }, SEC));
  res.end(req.method === "HEAD" ? undefined : html);
}).listen(PORT, "0.0.0.0", () => console.log("xmas-lv-landing listening on " + PORT));

for (const sig of ["SIGTERM", "SIGINT"]) process.on(sig, () => process.exit(0));
