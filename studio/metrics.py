"""Métricas de rendimiento. Todo es cálculo local (cero tokens).

- outlier   = vistas / mediana de vistas del canal (vídeos largos). >=3 excepcional.
- vpd       = vistas por día desde la publicación (velocidad).
- engagement= (likes + comentarios) / vistas.
- growth    = vistas ganadas por día entre las dos últimas instantáneas (si las hay).
- score     = combinación para priorizar qué analizar:
              log10(vistas) * min(outlier, 20)^0.5 * bonus_reciente
"""
import math
from datetime import datetime, timezone


def _days_since(iso):
    if not iso:
        return None
    try:
        d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return max(1.0, (datetime.now(timezone.utc) - d).total_seconds() / 86400)


def growth(con, video_id):
    s = con.execute("SELECT ts, views FROM snapshots WHERE video_id=? ORDER BY ts DESC LIMIT 2",
                    (video_id,)).fetchall()
    if len(s) < 2:
        return None
    d = _days_since(s[1]["ts"]) - _days_since(s[0]["ts"])
    return (s[0]["views"] - s[1]["views"]) / d if d > 0 else None


def ranked(con, niche=None, lang=None, min_dur=240, recent_days=None, limit=50, longform=True):
    q = """SELECT v.*, c.title AS channel, c.subs, c.median_views, c.lang AS ch_lang, c.niche
           FROM videos v JOIN channels c USING(channel_id) WHERE v.views IS NOT NULL"""
    args = []
    if longform:
        q += " AND v.is_short=0 AND COALESCE(v.duration_s, 9999) >= ?"
        args.append(min_dur)
    if niche:
        q += " AND c.niche LIKE ?"
        args.append(f"%{niche}%")
    if lang:
        q += " AND COALESCE(v.lang, c.lang)=?"
        args.append(lang)
    rows = []
    for r in con.execute(q, args):
        r = dict(r)
        days = _days_since(r["published_at"])
        if recent_days and (days is None or days > recent_days):
            continue
        med = r["median_views"] or None
        r["outlier"] = round(r["views"] / med, 2) if med else None
        r["vpd"] = round(r["views"] / days) if days else None
        r["engagement"] = round(((r["likes"] or 0) + (r["comments"] or 0)) / r["views"], 4) if r["views"] and r["likes"] is not None else None
        r["subs_ratio"] = round(r["views"] / r["subs"], 2) if r["subs"] else None
        r["growth"] = growth(con, r["video_id"])
        out = min(r["outlier"] or 1, 20)
        recent = 1.5 if days and days <= 60 else (1.2 if days and days <= 180 else 1.0)
        r["score"] = round(math.log10(max(r["views"], 10)) * math.sqrt(max(out, 0.1)) * recent, 2)
        r["days"] = round(days) if days else None
        rows.append(r)
    rows.sort(key=lambda x: x["score"], reverse=True)
    return rows[:limit]


def fmt_n(n):
    if n is None:
        return "-"
    for u, d in (("M", 1e6), ("K", 1e3)):
        if n >= d:
            return f"{n / d:.1f}{u}"
    return str(int(n))
