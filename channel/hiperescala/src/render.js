// Renderiza perfil y banner a PNG con el Chromium/Playwright del entorno.
// Uso: node render.js  (sirve esta carpeta en un puerto local)
const { chromium } = require("playwright");
const http = require("http");
const fs = require("fs");
const path = require("path");

const ROOT = __dirname;
const OUT = path.join(__dirname, "..");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".woff2": "font/woff2" };

const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split("?")[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": TYPES[path.extname(p)] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
});

server.listen(0, async () => {
  const port = server.address().port;
  const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  for (const [mode, w, h, file] of [["profile", 800, 800, "perfil_800.png"], ["banner", 2560, 1440, "banner_2560x1440.png"]]) {
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    page.on("console", (m) => m.type() === "error" && console.error(mode, m.text()));
    page.on("pageerror", (e) => console.error(mode, e.message));
    await page.goto(`http://127.0.0.1:${port}/scene.html?mode=${mode}`);
    await page.waitForFunction("window.READY === true", null, { timeout: 30000 });
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(OUT, file), clip: { x: 0, y: 0, width: w, height: h } });
    console.log("ok", file);
  }
  await browser.close();
  server.close();
});
