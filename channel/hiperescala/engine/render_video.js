// Renderiza una página de episodio (window.renderAt(t)) a vídeo, fotograma a fotograma.
// Uso:
//   node render_video.js <pagina relativa a yt-studio> --stills 5,60,120 --outdir dir   (capturas PNG)
//   node render_video.js <pagina> --fps 30 --from 0 --to 120 --out seg.mp4               (tramo de vídeo)
const http = require("http"), fs = require("fs"), path = require("path"), { spawn } = require("child_process");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "../../..");
const MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".woff2": "font/woff2", ".woff": "font/woff", ".png": "image/png" };
const args = process.argv.slice(2);
const page = args[0];
const opt = (k, d) => { const i = args.indexOf("--" + k); return i >= 0 ? args[i + 1] : d; };

(async () => {
  const srv = http.createServer((q, r) => {
    const f = path.join(ROOT, decodeURIComponent(q.url.split("?")[0]));
    if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r);
  }).listen(0);
  const url = `http://127.0.0.1:${srv.address().port}/${page}`;
  const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on("pageerror", e => console.error("pageerror:", e.message)); p.on("console", m => console.error("console:", m.text())); p.on("requestfailed", r => console.error("reqfail:", r.url()));
  await p.goto(url); await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  await p.evaluate(() => document.fonts.ready);

  if (opt("stills")) {
    const outdir = opt("outdir", "."); fs.mkdirSync(outdir, { recursive: true });
    for (const t of opt("stills").split(",").map(Number)) {
      await p.evaluate(t => window.renderAt(t), t);
      await p.screenshot({ path: path.join(outdir, `still_${String(t).padStart(6, "0")}.png`) });
    }
  } else {
    const fps = +opt("fps", 30), from = +opt("from", 0), to = Math.min(+opt("to", 1e9), await p.evaluate(() => window.DURATION));
    const out = opt("out", "out.mp4");
    const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-",
      "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", String(fps), out], { stdio: ["pipe", "inherit", "inherit"] });
    const n0 = Math.round(from * fps), n1 = Math.round(to * fps), t0 = Date.now();
    for (let n = n0; n < n1; n++) {
      await p.evaluate(t => window.renderAt(t), n / fps);
      const buf = await p.screenshot({ type: "jpeg", quality: 94 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
      if ((n - n0) % (fps * 10) === 0) console.log(`${out}: ${((n - n0) / fps).toFixed(0)}s/${(to - from).toFixed(0)}s · ${((n - n0) / ((Date.now() - t0) / 1000 + 1e-3)).toFixed(1)} fps`);
    }
    ff.stdin.end(); await new Promise(r => ff.on("close", r));
  }
  await browser.close(); srv.close();
})();
