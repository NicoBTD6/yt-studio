"""Importa canales y vídeos a la base de datos desde JSON.

Formatos aceptados (se detectan solos):
1. Compacto (recomendado para subagentes, ahorra tokens):
   {"niche": "what-if", "channels": [{"channel_id","title","handle","lang","subs","country","style","notes"}],
    "videos": [{"video_id","channel_id","title","views","likes","comments","published_at","duration" ó "duration_s","lang"}]}
   Una línea TSV también vale: ver `ingest_tsv`.
2. Respuesta cruda de Nexlev `youtube_channel_videos` (meta + data).
3. Lista de objetos de vídeo con claves estilo YouTube/Nexlev (videoId, viewCount, lengthText...).
"""
import csv
import json
import re

from . import db


def parse_duration(x):
    if x is None or x == "":
        return None
    if isinstance(x, (int, float)):
        return int(x)
    x = str(x).strip()
    if x.isdigit():
        return int(x)
    m = re.fullmatch(r"PT?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", x)
    if x.startswith("P") and m:  # ISO 8601 (YouTube API)
        h, mi, s = (int(g or 0) for g in m.groups())
        return h * 3600 + mi * 60 + s
    parts = [int(p) for p in x.split(":") if p.isdigit()]
    t = 0
    for p in parts:
        t = t * 60 + p
    return t or None


def parse_count(x):
    if x is None or x == "":
        return None
    if isinstance(x, (int, float)):
        return int(x)
    s = str(x).replace(",", "").replace(" ", "").lower()
    s = re.sub(r"(views|vistas|subscribers|suscriptores)", "", s)
    m = re.match(r"([\d.]+)([kmb]?)", s)
    if not m:
        return None
    mult = {"": 1, "k": 1e3, "m": 1e6, "b": 1e9}[m.group(2)]
    return int(float(m.group(1)) * mult)


def _video(d, channel_id=None, lang=None):
    vid = d.get("video_id") or d.get("videoId") or d.get("id")
    if not vid:
        return None
    dur = parse_duration(d.get("duration_s") or d.get("duration") or d.get("lengthText") or d.get("lengthSeconds"))
    return {
        "video_id": vid,
        "channel_id": d.get("channel_id") or d.get("channelId") or channel_id,
        "title": d.get("title"),
        "views": parse_count(d.get("views") or d.get("viewCount")),
        "likes": parse_count(d.get("likes") or d.get("likeCount")),
        "comments": parse_count(d.get("comments") or d.get("commentCount")),
        "published_at": d.get("published_at") or d.get("publishedAt") or d.get("publishDate"),
        "duration_s": dur,
        "is_short": int(d.get("type") == "shorts" or bool(d.get("is_short")) or (dur is not None and dur <= 60)),
        "lang": d.get("lang") or lang,
        "thumbnail_url": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
        "source": d.get("source", "import"),
    }


def ingest_obj(con, obj, niche=None, source="import"):
    nc = nv = 0
    niche = niche or (obj.get("niche") if isinstance(obj, dict) else None)
    if isinstance(obj, dict) and "meta" in obj and "data" in obj:  # Nexlev crudo
        m = obj["meta"]
        cid = m.get("channelId")
        db.upsert_channel(con, {"channel_id": cid, "title": m.get("title"), "handle": m.get("channelHandle"),
                                "subs": parse_count(m.get("subscriberCount")), "niche": niche, "source": "nexlev"})
        nc += 1
        for d in obj["data"]:
            v = _video(d, cid)
            if v:
                v["source"] = "nexlev"
                db.upsert_video(con, v)
                nv += 1
    else:
        chans = obj.get("channels", []) if isinstance(obj, dict) else []
        vids = obj.get("videos", []) if isinstance(obj, dict) else obj
        for c in chans:
            c = dict(c)
            c["channel_id"] = c.get("channel_id") or c.get("channelId")
            c["subs"] = parse_count(c.get("subs") or c.get("subscriberCount"))
            c.setdefault("niche", niche)
            c.setdefault("source", source)
            keep = {k: c.get(k) for k in ("channel_id", "title", "handle", "lang", "country", "subs",
                                           "total_videos", "niche", "style", "source", "notes")}
            db.upsert_channel(con, keep)
            nc += 1
        for d in vids:
            v = _video(d)
            if v and v["channel_id"]:
                if not con.execute("SELECT 1 FROM channels WHERE channel_id=?", (v["channel_id"],)).fetchone():
                    db.upsert_channel(con, {"channel_id": v["channel_id"], "niche": niche, "source": source})
                db.upsert_video(con, v)
                nv += 1
    db.refresh_channel_stats(con)
    con.commit()
    return nc, nv


def ingest_tsv(con, path, niche=None):
    """TSV con cabecera: video_id channel_id title views published_at duration [likes comments lang]."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    return ingest_obj(con, {"videos": rows}, niche=niche)


def ingest_file(con, path, niche=None):
    if str(path).endswith((".tsv", ".txt")):
        return ingest_tsv(con, path, niche)
    with open(path, encoding="utf-8") as f:
        txt = f.read().strip()
    if txt.startswith("[") or txt.startswith("{"):
        try:
            return ingest_obj(con, json.loads(txt), niche)
        except json.JSONDecodeError:
            pass
    tot = [0, 0]  # JSON Lines
    for line in txt.splitlines():
        if line.strip():
            a, b = ingest_obj(con, json.loads(line), niche)
            tot[0] += a
            tot[1] += b
    return tuple(tot)
