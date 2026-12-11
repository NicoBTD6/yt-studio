// Hiperescala: contador animado (HUD) reutilizable para todos los vídeos.
// Puro DOM + SVG, determinista: llama a hud.update(estado) en cada fotograma.
//
//   import { createHUD, fmt } from "./hud.js";
//   const hud = createHUD(document.body, { series: "EL ASCENSOR", fields: [...], ruler: {...} });
//   hud.update({ main: 1234, values: {...}, t });

export const C = { navy: "#070b1f", cyan: "#2ee6ff", orange: "#ff7a1a", white: "#f4f8ff" };

// Números al estilo español: 10.935 · 2,5
export function fmt(n, dec = 0) {
  const neg = n < 0; n = Math.abs(n);
  let [i, d] = n.toFixed(dec).split(".");
  i = i.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return (neg ? "−" : "") + i + (d ? "," + d : "");
}
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const lerp = (a, b, k) => a + (b - a) * k;

const CSS = `
.hx-hud{position:absolute;left:56px;top:48px;padding:22px 30px 20px;background:rgba(7,11,31,.72);border:2px solid rgba(46,230,255,.55);border-radius:14px;
  box-shadow:0 0 24px rgba(46,230,255,.18);font-family:SM,monospace;color:${C.white};min-width:430px}
.hx-series{font-size:17px;letter-spacing:.24em;color:${C.cyan};font-weight:700;margin-bottom:6px}
.hx-mainlab{font-size:16px;letter-spacing:.2em;color:${C.cyan};opacity:.8}
.hx-main{font-family:AB,sans-serif;font-size:86px;line-height:1.02;letter-spacing:-1px;text-shadow:0 0 18px rgba(46,230,255,.45);white-space:nowrap}
.hx-main small{font-size:46px;margin-left:10px}
.hx-grid{display:grid;grid-template-columns:auto auto;gap:6px 34px;margin-top:10px;font-size:22px;font-weight:700}
.hx-grid .k{color:${C.cyan};opacity:.85;font-size:15px;letter-spacing:.16em;display:block}
.hx-grid .v{white-space:nowrap}
.hx-alert{color:${C.orange}!important}
.hx-ruler{position:absolute;right:70px;top:110px;bottom:110px;width:300px;font-family:SM,monospace}
.hx-ruler .lab{position:absolute;right:34px;transform:translateY(-50%);font-size:17px;font-weight:700;color:${C.white};white-space:nowrap;
  background:rgba(7,11,31,.75);padding:2px 9px;border-radius:5px;border-left:3px solid ${C.cyan}}
.hx-ruler .tick{position:absolute;right:28px;transform:translateY(-50%);font-size:13px;color:${C.cyan};opacity:.7}
.hx-cur{position:absolute;right:0;transform:translateY(-50%);font-size:20px;font-weight:700;color:${C.orange}}
`;

/**
 * opts.fields: [{key, label, fmt:(v)=>string, alert:(v)=>bool}]
 * opts.main: {label, unit}
 * opts.ruler: {max, scale:(d)=>0..1, ticks:[d...], tickLabel:(d)=>str}
 */
export function createHUD(root, opts) {
  const st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
  const box = document.createElement("div"); box.className = "hx-hud";
  box.innerHTML = `<div class="hx-series">${opts.series || ""}</div><div class="hx-mainlab">${opts.main.label}</div>
    <div class="hx-main"><span class="n">0</span><small>${opts.main.unit}</small></div>
    <div class="hx-grid">${opts.fields.map(f => `<div><span class="k">${f.label}</span><span class="v" data-k="${f.key}"></span></div>`).join("")}</div>`;
  root.appendChild(box);
  const mainEl = box.querySelector(".n");
  const vEls = Object.fromEntries(opts.fields.map(f => [f.key, box.querySelector(`[data-k="${f.key}"]`)]));

  let ruler = null;
  if (opts.ruler) {
    const r = opts.ruler;
    ruler = document.createElement("div"); ruler.className = "hx-ruler";
    const ticks = r.ticks.map(d => `<line x1="282" x2="296" y1="${r.scale(d) * 100}%" y2="${r.scale(d) * 100}%" stroke="${C.cyan}" stroke-width="2"/>`).join("");
    ruler.innerHTML = `<svg width="300" height="100%" style="position:absolute;inset:0;overflow:visible">
        <line x1="296" x2="296" y1="0" y2="100%" stroke="${C.cyan}" stroke-width="3" opacity=".8"/>
        <line class="fill" x1="296" x2="296" y1="0" y2="0" stroke="${C.orange}" stroke-width="5"/>${ticks}</svg>
      ${r.ticks.map(d => `<div class="tick" style="top:${r.scale(d) * 100}%">${r.tickLabel(d)}</div>`).join("")}
      <div class="marks"></div><div class="hx-cur">${opts.ruler.cursor || "◀"}</div>`;
    root.appendChild(ruler);
  }
  const marks = ruler && ruler.querySelector(".marks");
  const shown = new Set();

  return {
    el: box,
    update({ main, values, alerts = {}, rulerValue, opacity = 1 }) {
      box.style.opacity = opacity; if (ruler) ruler.style.opacity = opacity;
      mainEl.textContent = opts.main.fmt ? opts.main.fmt(main) : fmt(main);
      for (const f of opts.fields) {
        vEls[f.key].textContent = f.fmt(values[f.key]);
        vEls[f.key].classList.toggle("hx-alert", !!alerts[f.key]);
      }
      if (ruler) {
        const y = opts.ruler.scale(Math.max(0, rulerValue)) * 100;
        ruler.querySelector(".hx-cur").style.top = y + "%";
        const fl = ruler.querySelector(".fill"); fl.setAttribute("y2", y + "%"); if (opts.ruler.fillFrom === "bottom") fl.setAttribute("y1", "100%");
        for (const m of opts.ruler.marks || []) {
          const on = opts.ruler.marksAlways || rulerValue >= m.d - 0.5;
          if (on && !shown.has(m.d)) {
            const e = document.createElement("div"); e.className = "lab"; e.dataset.d = m.d;
            e.style.top = opts.ruler.scale(m.d) * 100 + "%"; e.textContent = m.label; marks.appendChild(e); shown.add(m.d);
          } else if (!on && shown.has(m.d)) { marks.querySelector(`[data-d="${m.d}"]`).remove(); shown.delete(m.d); }
        }
      }
    },
  };
}

// Tarjetas 2D con entrada/salida suave. cards: [{start,end,html,style}]
export function createCards(root, cards) {
  const els = cards.map(c => {
    const e = document.createElement("div");
    e.style.cssText = "position:absolute;opacity:0;will-change:opacity,transform;" + (c.style || "");
    e.innerHTML = c.html; root.appendChild(e); e.dataset.disp = /display:\s*flex/.test(c.style || "") ? "flex" : "block"; return e;
  });
  return {
    update(t) {
      cards.forEach((c, i) => {
        const fi = c.fade ?? 0.45;
        const k = Math.min(smooth((t - c.start) / fi), smooth((c.end - t) / fi));
        const e = els[i];
        if (k <= 0) { e.style.display = "none"; return; }
        e.style.display = e.dataset.disp; e.style.opacity = k;
        e.style.transform = `translateY(${(1 - k) * 24}px)` + (c.transform || "");
        if (c.anim) c.anim(e, t - c.start, k);
      });
    },
  };
}
