"""Análisis audiovisual profundo con Gemini (ve y escucha el vídeo por URL).

Tres pasadas por vídeo, cada una cacheada en la tabla `analyses`:
  full  -> vídeo completo a 1 fps (0.5 si >15 min): guion, voz, visual, edición, escena_log
  hook  -> primeros 60 s a 4 fps: cortes exactos, textos, frases, sonido
  thumb -> miniatura + título, cruzado con el resumen del contenido
Derivadas (sin tokens): duración media de plano en el gancho, cortes/min.
"""
import sys

from . import db, gemini, prompts


def _fps(dur):
    if not dur:
        return 1
    return 1 if dur <= 900 else (0.5 if dur <= 2400 else 0.25)


def _meta(con, vid):
    r = con.execute("""SELECT v.title, v.duration_s, c.title AS channel FROM videos v
                       LEFT JOIN channels c USING(channel_id) WHERE video_id=?""", (vid,)).fetchone()
    return dict(r) if r else {"title": "", "duration_s": None, "channel": ""}


def hook_metrics(h, secs):
    cuts = sorted(c for c in h.get("cortes_s", []) if isinstance(c, (int, float)) and 0 < c < secs)
    edges = [0] + cuts + [secs]
    shots = [b - a for a, b in zip(edges, edges[1:]) if b > a]
    return {"cortes_en_gancho": len(cuts), "plano_medio_gancho_s": round(sum(shots) / len(shots), 2) if shots else None,
            "cortes_por_min_gancho": round(len(cuts) * 60 / secs, 1)}


TIME_KEYS = ("t_s", "t_inicio_s", "t_fin_s")


def fix_times(obj, dur):
    """Corrige tiempos escritos como MMSS (5:30 -> 530) cuando superan la duración. Devuelve nº de cambios."""
    if not dur:
        return 0
    n = 0
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in TIME_KEYS and isinstance(v, (int, float)) and v > dur + 2:
                mm, ss = divmod(int(v), 100)
                if ss < 60 and mm * 60 + ss <= dur + 2:
                    obj[k] = mm * 60 + ss
                    n += 1
            else:
                n += fix_times(v, dur)
    elif isinstance(obj, list):
        n += sum(fix_times(x, dur) for x in obj)
    return n


def analyze(con, vid, kinds=("full", "hook", "thumb"), force=False, hook_secs=60):
    m = _meta(con, vid)
    done = {}
    for kind in kinds:
        if not force and db.get_analysis(con, vid, kind):
            done[kind] = "cache"
            continue
        try:
            if kind == "full":
                # una sola petición: vídeo + miniatura (ahorra cuota diaria de Gemini)
                p = prompts.FULL.format(title=m["title"], dur=m["duration_s"], channel=m["channel"]) + prompts.THUMB_ADDON
                res, model, tok = gemini.generate(
                    [gemini.yt_part(vid, fps=_fps(m["duration_s"])),
                     gemini.image_part(f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"), {"text": p}],
                    models=gemini.VIDEO_MODELS)
                th = res.pop("miniatura_titulo", None) if isinstance(res, dict) else None
                if th and (force or not db.get_analysis(con, vid, "thumb")):
                    db.save_analysis(con, vid, "thumb", model, th, 0)
            elif kind == "hook":
                secs = min(hook_secs, m["duration_s"] or hook_secs)
                p = prompts.HOOK.format(secs=secs, title=m["title"])
                res, model, tok = gemini.watch(vid, p, start=0, end=secs, fps=4)
                res["_metricas"] = hook_metrics(res, secs)
            elif kind == "thumb":
                full = db.get_analysis(con, vid, "full") or {}
                p = prompts.THUMB.format(title=m["title"], resumen=full.get("resumen", "no disponible"))
                res, model, tok = gemini.generate(
                    [gemini.image_part(f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"), {"text": p}])
            else:
                continue
            if kind == "full":
                fix_times(res, m["duration_s"])
            db.save_analysis(con, vid, kind, model, res, tok)
            done[kind] = f"{model} {tok} tok"
        except gemini.QuotaExhausted:
            raise
        except gemini.GeminiError as e:
            done[kind] = f"ERROR {e}"
            print(f"[{vid}] {kind}: {e}", file=sys.stderr)
    return done


def brief(con, vid):
    """Resumen compacto (pocos tokens) de un vídeo analizado, para que Claude lo lea."""
    f = db.get_analysis(con, vid, "full") or {}
    h = db.get_analysis(con, vid, "hook") or {}
    t = db.get_analysis(con, vid, "thumb") or {}
    g, v, vi, e = f.get("guion", {}), f.get("voz", {}), f.get("visual", {}), f.get("edicion", {})
    return {
        "video_id": vid, "resumen": f.get("resumen"), "formato": f.get("formato"),
        "gancho": g.get("gancho"), "final": g.get("final"),
        "retencion": [x.get("tecnica") for x in g.get("tecnicas_retencion", [])],
        "voz": {k: v.get(k) for k in ("tipo", "genero", "tono", "velocidad")},
        "visual": {k: vi.get(k) for k in ("tipo_animacion", "estilo_artistico", "paleta_colores")},
        "edicion": {k: e.get(k) for k in ("duracion_media_plano_s", "cambios_visuales_por_minuto", "ritmo", "musica")},
        "gancho_medido": h.get("_metricas"), "miniatura": (t.get("miniatura") or {}).get("texto"),
        "titulo_tipo": (t.get("titulo") or {}).get("tipo"),
        "hipotesis": f.get("por_que_funciona_hipotesis"),
    }
