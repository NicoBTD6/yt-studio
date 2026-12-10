"""Comparación entre vídeos y detección de patrones.

Separa explícitamente:
  - OBSERVADO: frecuencias y medias calculadas en Python sobre los análisis guardados.
  - HIPÓTESIS: interpretación opcional por Gemini, marcada como tal y con nivel de confianza.
El digest compacto (pocos KB) es lo que leen el Creative Director y Claude.
"""
import json
import statistics
import unicodedata
from collections import Counter

from . import db, gemini, prompts
from .metrics import ranked


def _num(x):
    return x if isinstance(x, (int, float)) and x > 0 else None


def _stats(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    return {"n": len(vals), "mediana": round(statistics.median(vals), 2), "min": round(min(vals), 2),
            "max": round(max(vals), 2)}


def _norm(v):
    if not isinstance(v, str):
        return v
    v = unicodedata.normalize("NFKD", v.strip().lower()).encode("ascii", "ignore").decode()
    return v.replace(" ", "_")


def _freq(vals, top=8):
    c = Counter(_norm(v) for v in vals if v and isinstance(v, str))
    n = sum(c.values())
    return [f"{k} {round(100 * v / n)}% ({v})" for k, v in c.most_common(top)] if n else []


def collect(con, niche=None):
    rows = {r["video_id"]: r for r in ranked(con, niche=niche, limit=100000)}
    out = []
    for r in con.execute("SELECT DISTINCT video_id FROM analyses WHERE kind='full'"):
        vid = r[0]
        if vid not in rows:
            continue
        rows[vid]["_model"] = con.execute("SELECT model FROM analyses WHERE video_id=? AND kind='full'", (vid,)).fetchone()[0]
        out.append((rows[vid], db.get_analysis(con, vid, "full") or {},
                    db.get_analysis(con, vid, "hook") or {}, db.get_analysis(con, vid, "thumb") or {}))
    return out


def _group(items, label):
    g = {"grupo": label, "n_videos": len(items)}
    if not items:
        return g
    meta = [i[0] for i in items]
    full = [i[1] for i in items]
    hook = [i[2] for i in items]
    th = [i[3] for i in items]
    G = lambda d, *ks: [_get(x, *ks) for x in d]  # noqa: E731
    g["metricas"] = {
        "vistas": _stats([m["views"] for m in meta]),
        "outlier": _stats([m["outlier"] for m in meta]),
        "duracion_min": _stats([m["duration_s"] / 60 for m in meta if m["duration_s"]]),
        "engagement": _stats([m["engagement"] for m in meta]),
    }
    g["formato"] = _freq(G(full, "formato"))
    g["modelo_lite_pct"] = round(100 * sum("lite" in (m.get("_model") or "") for m in meta) / len(meta))
    g["gancho_tipo"] = _freq(G(full, "guion", "gancho", "tipo"))
    g["gancho_duracion_s"] = _stats([_num(x) for x in G(full, "guion", "gancho", "t_fin_s")])
    g["final_tipo"] = _freq(G(full, "guion", "final", "tipo"))
    g["tecnicas_retencion"] = _freq([t.get("tecnica") for f in full for t in _get(f, "guion", "tecnicas_retencion") or []], 12)
    g["voz_tipo"] = _freq(G(full, "voz", "tipo"))
    g["voz_genero"] = _freq(G(full, "voz", "genero"))
    g["voz_velocidad"] = _freq(G(full, "voz", "velocidad"))
    g["ppm"] = _stats([_num(x) for x in G(full, "guion", "palabras_por_minuto_estimadas")])
    g["animacion"] = _freq(G(full, "visual", "tipo_animacion"))
    g["ritmo"] = _freq(G(full, "edicion", "ritmo"))
    g["plano_medio_s_estimado"] = _stats([_num(x) for x in G(full, "edicion", "duracion_media_plano_s")])
    g["cambios_visuales_min"] = _stats([_num(x) for x in G(full, "edicion", "cambios_visuales_por_minuto")])
    g["plano_medio_gancho_s_medido"] = _stats([_num(x) for x in G(hook, "_metricas", "plano_medio_gancho_s")])
    g["titulo_tipo"] = _freq(G(th, "titulo", "tipo"))
    g["titulo_palabras"] = _stats([_num(x) for x in G(th, "titulo", "n_palabras")])
    g["miniatura_palabras"] = _stats([x for x in G(th, "miniatura", "n_palabras_texto") if isinstance(x, int)])
    g["miniatura_estilo"] = _freq(G(th, "miniatura", "estilo"))
    g["ejemplos"] = [f'{m["title"]} ({m["channel"]}, {m["views"]:,} vistas, x{m["outlier"]})' for m in meta[:6]]
    return g


def _get(d, *ks):
    for k in ks:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def digest(con, niche=None, hypotheses=False):
    items = collect(con, niche)
    items.sort(key=lambda i: i[0]["outlier"] or 0, reverse=True)
    top = [i for i in items if (i[0]["outlier"] or 0) >= 2]
    rest = [i for i in items if (i[0]["outlier"] or 0) < 2]
    lang = lambda i: i[0].get("lang") or i[0].get("ch_lang")  # noqa: E731
    d = {
        "nicho": niche or "todos",
        "aviso": "OBSERVADO = recuento sobre vídeos analizados; no implica causalidad. Muestras pequeñas = poca fiabilidad. "
                 "Los análisis hechos con modelos lite (modelo_lite_pct) son menos fiables en voz y edición: usa `analyze --upgrade`.",
        "observado": {
            "todos": _group(items, "todos los analizados"),
            "outliers_x2": _group(top, "outlier >= 2x la mediana del canal"),
            "resto": _group(rest, "outlier < 2x"),
            "es": _group([i for i in items if lang(i) == "es"], "canales en español"),
            "en": _group([i for i in items if lang(i) == "en"], "canales en inglés"),
        },
    }
    if hypotheses and items:
        h, model, _ = gemini.generate([{"text": prompts.PATTERN_HYPOTHESES.format(
            niche=niche or "todos", digest=json.dumps(d["observado"], ensure_ascii=False))}])
        d["hipotesis_modelo"] = model
        d.update({"HIPOTESIS": h})
    return d
