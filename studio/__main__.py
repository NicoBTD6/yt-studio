"""CLI del estudio: python -m studio <comando> --help"""
import argparse
import json
import signal
import sys

from . import analyze, db, gemini, ideas, ingest, local, metrics, patterns, produce, report, ytapi
from .config import REPORTS


def _p(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=1))


ANALYZED = "SELECT COUNT(DISTINCT video_id) FROM analyses WHERE kind='full'"


def cmd_stats(con, a):
    q = lambda s: con.execute(s).fetchone()[0]  # noqa: E731
    print(f"canales {q('SELECT COUNT(*) FROM channels')} · vídeos {q('SELECT COUNT(*) FROM videos')} · "
          f"analizados {q(ANALYZED)} · "
          f"ideas {q('SELECT COUNT(*) FROM ideas')} · proyectos {q('SELECT COUNT(*) FROM projects')} · "
          f"tokens Gemini {q('SELECT COALESCE(SUM(tokens),0) FROM analyses'):,}")
    q_ = gemini.quota_status()
    if q_:
        print("modelos Gemini sin cuota hoy (horas hasta renovar): " + ", ".join(f"{m} {h}h" for m, h in q_.items()))
    for r in con.execute("SELECT COALESCE(niche,'-') n, COALESCE(lang,'-') l, COUNT(*) c FROM channels GROUP BY 1,2"):
        print(f"  nicho {r['n']:<22} idioma {r['l']:<3} canales {r['c']}")


def cmd_ingest(con, a):
    for f in a.files:
        nc, nv = ingest.ingest_file(con, f, a.niche)
        print(f"{f}: {nc} canales, {nv} vídeos")


def cmd_discover(con, a):
    n = ytapi.discover(con, a.query, a.niche, a.lang, a.region, a.per_channel)
    print(f"{n} canales descubiertos/actualizados")


def cmd_backfill(con, a):
    nc, nv = ytapi.backfill(con, a.max_videos, a.niche)
    print(f"{nc} canales completados, {nv} vídeos con estadísticas completas")


def cmd_refresh(con, a):
    ids = [r[0] for r in con.execute("SELECT video_id FROM videos")]
    print(f"{ytapi.update_videos(con, ids)} vídeos actualizados (instantánea guardada)")


def cmd_top(con, a):
    rows = metrics.ranked(con, a.niche, a.lang, a.min_dur, a.recent, a.limit)
    if a.json:
        return _p([{k: r[k] for k in ("video_id", "title", "channel", "views", "outlier", "vpd", "duration_s", "days", "score")} for r in rows])
    print(f"{'score':>5} {'x':>5} {'vistas':>7} {'v/día':>6} {'min':>4} {'días':>4}  vídeo · canal")
    for r in rows:
        an = "✓" if con.execute("SELECT 1 FROM analyses WHERE video_id=? AND kind='full'", (r["video_id"],)).fetchone() else " "
        print(f"{r['score']:>5} {r['outlier'] or 0:>5} {metrics.fmt_n(r['views']):>7} {metrics.fmt_n(r['vpd']):>6} "
              f"{(r['duration_s'] or 0) // 60:>4} {r['days'] or 0:>4} {an} {r['video_id']} {r['title'][:60]} · {r['channel']}")


def cmd_channels(con, a):
    q = "SELECT * FROM channels" + (" WHERE niche LIKE ?" if a.niche else "") + " ORDER BY subs DESC"
    for r in con.execute(q, ([f"%{a.niche}%"] if a.niche else [])):
        print(f"{metrics.fmt_n(r['subs']):>7} subs · med {metrics.fmt_n(r['median_views']):>6} · {r['lang'] or '-'} · "
              f"{r['channel_id']} {r['title']} {('· ' + r['style']) if r['style'] else ''}")


def cmd_analyze(con, a):
    vids = list(a.video_ids)
    if a.top:
        rows = metrics.ranked(con, a.niche, a.lang, a.min_dur, a.recent, 1000)
        pend = [r["video_id"] for r in rows if not con.execute(
            "SELECT 1 FROM analyses WHERE video_id=? AND kind='full'", (r["video_id"],)).fetchone()]
        if a.per_channel:
            seen, sel = {}, []
            for r in rows:
                if r["video_id"] in pend and seen.get(r["channel_id"], 0) < a.per_channel:
                    sel.append(r["video_id"])
                    seen[r["channel_id"]] = seen.get(r["channel_id"], 0) + 1
            pend = sel
        vids += pend[:a.top]
    if a.controls:
        # grupo de control: por cada canal con un outlier analizado, su vídeo más "normal" (x≈1)
        rows = metrics.ranked(con, a.niche, a.lang, a.min_dur, None, 100000)
        done = {r[0] for r in con.execute("SELECT DISTINCT video_id FROM analyses WHERE kind='full'")}
        chans = {r["channel_id"] for r in rows if r["video_id"] in done and (r["outlier"] or 0) >= 2}
        best = {}
        for r in rows:
            if r["channel_id"] in chans and r["video_id"] not in done and r["outlier"]:
                d = abs(r["outlier"] - 1)
                if d < 0.6 and (r["channel_id"] not in best or d < best[r["channel_id"]][0]):
                    best[r["channel_id"]] = (d, r["video_id"])
        vids += [v for _, v in best.values()][:a.controls]
    if a.upgrade:
        # repetir con modelo completo lo que se analizó con un modelo lite
        kinds = a.kinds.split(",")
        old = [r[0] for r in con.execute(
            f"SELECT DISTINCT video_id FROM analyses WHERE model LIKE '%lite%' AND kind IN ({','.join('?' * len(kinds))})", kinds)]
        vids += [v for v in old if v not in vids]
        a.force = True
    if a.shard:
        i, n = (int(x) for x in a.shard.split("/"))
        vids = vids[i - 1::n]
    for v in vids:
        kinds = a.kinds.split(",")
        if a.upgrade:  # solo las pasadas hechas con lite
            kinds = [k for k in kinds if (con.execute("SELECT model FROM analyses WHERE video_id=? AND kind=?", (v, k)).fetchone() or ["lite"])[0].find("lite") >= 0]
        try:
            res = analyze.analyze(con, v, kinds, a.force)
        except gemini.QuotaExhausted as e:
            sys.exit(f"PARADO: {e}")
        print(v, " | ".join(f"{k}: {s}" for k, s in res.items()), flush=True)


def cmd_brief(con, a):
    _p([analyze.brief(con, v) for v in a.video_ids])


def cmd_show(con, a):
    d = db.get_analysis(con, a.video_id, a.kind)
    for k in (a.path.split(".") if a.path else []):
        d = d.get(k) if isinstance(d, dict) else None
    _p(d)


def cmd_patterns(con, a):
    d = patterns.digest(con, a.niche, a.hypotheses)
    name = (a.niche or "todos").replace(" ", "_")
    (REPORTS / f"patrones_{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
    md = report.patterns_md(d)
    (REPORTS / f"patrones_{name}.md").write_text(md)
    print(md if a.print else f"-> data/reports/patrones_{name}.md (+ .json)")


def cmd_ideas(con, a):
    if a.action == "list":
        for r in con.execute("SELECT id, status, series, title FROM ideas ORDER BY id"):
            print(f"{r['id']:>3} [{r['status']}] {r['title']}" + (f"  (serie: {r['series']})" if r["series"] else ""))
    elif a.action == "add":
        data = json.load(open(a.file, encoding="utf-8"))
        print(f"{ideas.add(con, data.get('ideas', data), a.niche)} ideas añadidas")
    elif a.action == "show":
        r = con.execute("SELECT json FROM ideas WHERE id=?", (a.id,)).fetchone()
        _p(json.loads(r[0]) if r else None)
    elif a.action == "generate":
        name = (a.niche or "todos").replace(" ", "_")
        p = REPORTS / f"patrones_{name}.json"
        dg = json.loads(p.read_text()) if p.exists() else patterns.digest(con, a.niche)
        new, model = ideas.generate(con, dg, a.n, a.niche, a.constraints)
        print(f"{len(new)} ideas nuevas ({model}). Ver: python -m studio ideas list")


def cmd_project(con, a):
    if a.action == "new":
        d = produce.new_project(con, a.idea, a.title, json.loads(a.channel) if a.channel else None)
        print(f"Proyecto creado: {d}")
    elif a.action == "build":
        produce.build(con, a.slug, a.step, a.force)
    elif a.action == "list":
        for r in con.execute("SELECT * FROM projects"):
            print(f"{r['slug']} [{r['status']}] {r['title']}")


def cmd_local(con, a):
    _p(local.analyze_file(a.file, a.whisper))


def cmd_report(con, a):
    path = report.full_report(con, a.niche)
    print(f"-> {path}")


def main(argv=None):
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # permite usar | head sin errores
    ap = argparse.ArgumentParser(prog="studio", description="Estudio de investigación de YouTube")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("stats", help="resumen de la base de datos")
    s.set_defaults(f=cmd_stats)
    s = sp.add_parser("ingest", help="importar JSON/TSV de canales y vídeos")
    s.add_argument("files", nargs="+")
    s.add_argument("--niche")
    s.set_defaults(f=cmd_ingest)
    s = sp.add_parser("discover", help="descubrir canales con YouTube Data API (requiere clave)")
    s.add_argument("--query", "-q", action="append", required=True)
    s.add_argument("--niche", required=True)
    s.add_argument("--lang")
    s.add_argument("--region")
    s.add_argument("--per-channel", type=int, default=60)
    s.set_defaults(f=cmd_discover)
    s = sp.add_parser("backfill", help="completar todos los canales con la YouTube API (subidas + estadísticas)")
    s.add_argument("--max-videos", type=int, default=150)
    s.add_argument("--niche")
    s.set_defaults(f=cmd_backfill)
    s = sp.add_parser("refresh", help="actualizar métricas (YouTube API) y guardar instantánea de crecimiento")
    s.set_defaults(f=cmd_refresh)

    def filt(s):
        s.add_argument("--niche")
        s.add_argument("--lang")
        s.add_argument("--min-dur", type=int, default=240, help="segundos mínimos (excluye shorts)")
        s.add_argument("--recent", type=int, help="solo publicados en los últimos N días")

    s = sp.add_parser("top", help="ranking de vídeos por rendimiento relativo")
    filt(s)
    s.add_argument("--limit", type=int, default=30)
    s.add_argument("--json", action="store_true")
    s.set_defaults(f=cmd_top)
    s = sp.add_parser("channels", help="listar canales")
    s.add_argument("--niche")
    s.set_defaults(f=cmd_channels)
    s = sp.add_parser("analyze", help="análisis audiovisual con Gemini")
    s.add_argument("video_ids", nargs="*")
    s.add_argument("--top", type=int, help="analizar los N mejores pendientes del ranking")
    s.add_argument("--per-channel", type=int, help="máximo de vídeos por canal al usar --top")
    filt(s)
    s.add_argument("--kinds", default="full,hook,thumb")
    s.add_argument("--upgrade", action="store_true", help="reanalizar con modelo completo lo hecho con modelos lite")
    s.add_argument("--controls", type=int, help="analizar N vídeos de control (rendimiento normal) de los canales con outliers")
    s.add_argument("--shard", help="i/n: procesa solo la parte i de n (para lanzar n procesos en paralelo)")
    s.add_argument("--force", action="store_true")
    s.set_defaults(f=cmd_analyze)
    s = sp.add_parser("brief", help="resumen compacto de vídeos analizados (bajo consumo de tokens)")
    s.add_argument("video_ids", nargs="+")
    s.set_defaults(f=cmd_brief)
    s = sp.add_parser("show", help="análisis completo en JSON")
    s.add_argument("video_id")
    s.add_argument("--kind", default="full")
    s.add_argument("--path", help="solo una sección, p.ej. guion, voz, visual, edicion, guion.gancho")
    s.set_defaults(f=cmd_show)
    s = sp.add_parser("patterns", help="comparar vídeos y detectar patrones")
    s.add_argument("--niche")
    s.add_argument("--hypotheses", action="store_true", help="añadir hipótesis (Gemini), separadas de los datos")
    s.add_argument("--print", action="store_true")
    s.set_defaults(f=cmd_patterns)
    s = sp.add_parser("ideas", help="ideas originales")
    s.add_argument("action", choices=["list", "add", "show", "generate"])
    s.add_argument("--file")
    s.add_argument("--id", type=int)
    s.add_argument("--n", type=int, default=10)
    s.add_argument("--niche")
    s.add_argument("--constraints")
    s.set_defaults(f=cmd_ideas)
    s = sp.add_parser("project", help="proyectos de producción")
    s.add_argument("action", choices=["new", "build", "list"])
    s.add_argument("slug", nargs="?")
    s.add_argument("--idea", type=int)
    s.add_argument("--title")
    s.add_argument("--channel", help="JSON con restricciones del canal (voz, estilo, duración...)")
    s.add_argument("--step", help="solo un paso, p.ej. 03")
    s.add_argument("--force", action="store_true")
    s.set_defaults(f=cmd_project)
    s = sp.add_parser("local", help="métricas técnicas de un archivo propio (FFmpeg/Whisper)")
    s.add_argument("file")
    s.add_argument("--whisper", action="store_true")
    s.set_defaults(f=cmd_local)
    s = sp.add_parser("report", help="informe Markdown completo")
    s.add_argument("--niche")
    s.set_defaults(f=cmd_report)
    a = ap.parse_args(argv)
    con = db.connect()
    try:
        a.f(con, a)
    except ytapi.NoKey as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
