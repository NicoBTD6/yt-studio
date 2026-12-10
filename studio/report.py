"""Informes Markdown legibles a partir de la base de datos."""
import json

from . import db, metrics, patterns
from .config import REPORTS

LABELS = {
    "modelo_lite_pct": "% analizado con modelo lite (menos fiable)",
    "formato": "Formato", "gancho_tipo": "Tipo de gancho", "gancho_duracion_s": "Duración del gancho (s)",
    "final_tipo": "Tipo de final", "tecnicas_retencion": "Técnicas de retención", "voz_tipo": "Voz",
    "voz_genero": "Género de voz", "voz_velocidad": "Velocidad de voz", "ppm": "Palabras/min (estimado)",
    "animacion": "Tipo de animación", "ritmo": "Ritmo de montaje", "plano_medio_s_estimado": "Plano medio (s, estimado)",
    "cambios_visuales_min": "Cambios visuales/min (estimado)", "plano_medio_gancho_s_medido": "Plano medio en el gancho (s, medido a 4 fps)",
    "titulo_tipo": "Tipo de título", "titulo_palabras": "Palabras en el título",
    "miniatura_palabras": "Palabras en la miniatura", "miniatura_estilo": "Estilo de miniatura",
}


def _fmt(v):
    if isinstance(v, dict) and "mediana" in v:
        return f"mediana {v['mediana']} (rango {v['min']}–{v['max']}, n={v['n']})"
    if isinstance(v, list):
        return "; ".join(map(str, v)) or "—"
    return str(v) if v is not None else "—"


def patterns_md(d):
    o = d["observado"]
    groups = [k for k in ("todos", "outliers_x2", "resto", "es", "en") if o[k].get("n_videos")]
    out = [f"# Patrones — nicho: {d['nicho']}", "", f"> {d['aviso']}", "", "## DATOS OBSERVADOS", ""]
    out.append("| Variable | " + " | ".join(f"{o[g]['grupo']} (n={o[g]['n_videos']})" for g in groups) + " |")
    out.append("|---" * (len(groups) + 1) + "|")
    for k in ("vistas", "outlier", "duracion_min", "engagement"):
        out.append(f"| {k} | " + " | ".join(_fmt(o[g].get("metricas", {}).get(k)) for g in groups) + " |")
    for k, lab in LABELS.items():
        out.append(f"| {lab} | " + " | ".join(_fmt(o[g].get(k)) for g in groups) + " |")
    out += ["", "### Ejemplos (outliers)", ""] + [f"- {e}" for e in o["outliers_x2"].get("ejemplos", [])]
    if "HIPOTESIS" in d:
        h = d["HIPOTESIS"]
        out += ["", "## HIPÓTESIS (interpretación, no hechos)", ""]
        for x in h.get("hipotesis", []):
            out.append(f"- **{x.get('hipotesis')}** — evidencia: {x.get('evidencia')} · confianza: {x.get('confianza')} · "
                       f"cómo probarla: {x.get('como_probarla')}")
        out += ["", "## Oportunidades", ""] + [f"- **{x.get('oportunidad')}** — {x.get('por_que')}" for x in h.get("oportunidades", [])]
        out += ["", "## Español vs inglés", "", _fmt(h.get("diferencias_es_en"))]
    return "\n".join(out)


def video_md(con, vid, row=None):
    f = db.get_analysis(con, vid, "full") or {}
    h = db.get_analysis(con, vid, "hook") or {}
    t = db.get_analysis(con, vid, "thumb") or {}
    g, v, vi, e = f.get("guion", {}), f.get("voz", {}), f.get("visual", {}), f.get("edicion", {})
    title = row["title"] if row else vid
    out = [f"### {title}", f"https://youtu.be/{vid}" + (
        f" · {row['channel']} · {row['views']:,} vistas · x{row['outlier']} · {(row['duration_s'] or 0)//60} min" if row else ""), "",
        f"**Resumen:** {f.get('resumen', '—')}", f"**Formato:** {f.get('formato', '—')}", ""]
    gk = g.get("gancho") or {}
    out += [f"**Gancho** ({gk.get('tipo')}, 0–{gk.get('t_fin_s')} s): «{gk.get('texto_literal')}» — {gk.get('por_que_funciona')}",
            f"**Planteamiento:** {g.get('planteamiento')}", "**Estructura:**"]
    out += [f"- {s.get('t_inicio_s')} s · {s.get('funcion')} · {s.get('titulo')}: {s.get('resumen')}" for s in g.get("estructura", [])]
    out += ["**Retención:**"] + [f"- {x.get('t_s')} s · {x.get('tecnica')}: {x.get('ejemplo')}" for x in g.get("tecnicas_retencion", [])]
    out += [f"**Transiciones:** {g.get('transiciones_entre_escenas')}", f"**Escalada:** {g.get('curva_de_escalada')}",
            f"**Final:** {(g.get('final') or {}).get('tipo')} — {(g.get('final') or {}).get('descripcion')}", "",
            f"**Voz:** {v.get('tipo')}, {v.get('genero')}, {v.get('idioma_acento')} · tono {v.get('tono')} · velocidad {v.get('velocidad')} · "
            f"pausas: {v.get('pausas')} · énfasis: {v.get('enfasis')} · emoción: {v.get('emocion')} · relación con imagen: {v.get('relacion_con_imagen')}", "",
            f"**Visual:** {vi.get('tipo_animacion')} · {vi.get('estilo_artistico')} · paleta {', '.join(vi.get('paleta_colores') or [])}",
            f"- Personajes: {vi.get('personajes')}", f"- Escenarios: {vi.get('escenarios')}", f"- Iluminación: {vi.get('iluminacion')}",
            f"- Cámara: {vi.get('camara')}", f"- Transiciones: {_fmt(vi.get('transiciones'))}", f"- Efectos: {_fmt(vi.get('efectos'))}",
            f"- Conceptos abstractos: {vi.get('conceptos_abstractos')}", f"- Textos/HUD: {vi.get('textos_y_hud')}", "",
            f"**Edición:** ritmo {e.get('ritmo')} · plano medio ≈{e.get('duracion_media_plano_s')} s · {e.get('cambios_visuales_por_minuto')} cambios/min",
            f"- Música: {e.get('musica')}", f"- SFX: {e.get('efectos_sonido')}", f"- Anti-repetición: {e.get('anti_repeticion')}"]
    if h:
        out.append(f"- Gancho medido (4 fps): {h.get('_metricas')} · primer fotograma: {h.get('primer_fotograma')}")
    if t:
        mi, ti = t.get("miniatura", {}), t.get("titulo", {})
        out += ["", f"**Miniatura:** «{mi.get('texto')}» · {mi.get('composicion')} · colores {_fmt(mi.get('colores_dominantes'))} · {mi.get('estilo')}",
                f"**Título:** {ti.get('tipo')} · brecha: {ti.get('brecha_de_curiosidad')} · promesa vs contenido: {t.get('promesa_vs_contenido')}"]
    out += ["", "**Por qué funciona (hipótesis):**"] + [f"- {x}" for x in f.get("por_que_funciona_hipotesis", [])]
    out += ["**Debilidades:**"] + [f"- {x}" for x in f.get("debilidades", [])] + [""]
    return "\n".join(out)


def full_report(con, niche=None):
    rows = metrics.ranked(con, niche=niche, limit=100000)
    analyzed = [r for r in rows if db.get_analysis(con, r["video_id"], "full")]
    name = (niche or "todos").replace(" ", "_")
    out = [f"# Informe del estudio — {niche or 'todos los nichos'}", ""]
    out += ["## Top 40 por rendimiento relativo", "", "| # | Vídeo | Canal | Vistas | x mediana | Vistas/día | Min |", "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows[:40], 1):
        out.append(f"| {i} | [{r['title'][:70]}](https://youtu.be/{r['video_id']}) | {r['channel']} | {metrics.fmt_n(r['views'])} | "
                   f"{r['outlier']} | {metrics.fmt_n(r['vpd'])} | {(r['duration_s'] or 0)//60} |")
    p = REPORTS / f"patrones_{name}.json"
    d = json.loads(p.read_text()) if p.exists() else patterns.digest(con, niche)
    out += ["", patterns_md(d).replace("# Patrones", "## Patrones"), "", f"## Análisis individuales ({len(analyzed)})", ""]
    out += [video_md(con, r["video_id"], r) for r in analyzed]
    path = REPORTS / f"informe_{name}.md"
    path.write_text("\n".join(out))
    return path
