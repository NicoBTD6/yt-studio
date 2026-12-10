"""YouTube Data API v3 (opcional). Con una clave gratuita (10.000 unidades/día)
el descubrimiento y la actualización de métricas se hacen en Python, sin gastar
tokens de Claude. Costes: search.list=100 u., channels/videos/playlistItems=1 u.

Sin clave, el descubrimiento se hace con el subagente trend-researcher + Nexlev MCP.
"""
import requests

from . import db
from .config import YT_BASE, YT_KEY
from .ingest import parse_duration


class NoKey(RuntimeError):
    pass


def _get(path, **params):
    # Con YOUTUBE_API_KEY se envía la clave; si no, se manda un valor ficticio en la cabecera
    # y el proxy del entorno de Claude lo sustituye por el secreto de red guardado.
    headers = {"x-goog-api-key": YT_KEY or "dummy"}
    r = requests.get(f"{YT_BASE}/{path}", params=params, headers=headers, timeout=60)
    if r.status_code in (400, 403) and ("API key" in r.text or "PERMISSION_DENIED" in r.text):
        raise NoKey("La YouTube Data API rechaza la clave: añade YOUTUBE_API_KEY o el secreto de red "
                    "(host www.googleapis.com, cabecera x-goog-api-key). Ver README sección 6. "
                    f"Respuesta: {r.text[:200]}")
    r.raise_for_status()
    return r.json()


def search_channels(query, lang=None, region=None, max_results=25):
    p = dict(part="snippet", q=query, type="video", maxResults=50, order="viewCount", videoDuration="medium")
    if lang:
        p["relevanceLanguage"] = lang
    if region:
        p["regionCode"] = region
    items = _get("search", **p).get("items", [])
    seen = []
    for it in items:
        cid = it["snippet"]["channelId"]
        if cid not in seen:
            seen.append(cid)
    return seen[:max_results]


def channel_details(con, ids, niche=None, lang=None):
    out = []
    for i in range(0, len(ids), 50):
        d = _get("channels", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for it in d.get("items", []):
            st, sn = it["statistics"], it["snippet"]
            db.upsert_channel(con, {
                "channel_id": it["id"], "title": sn["title"], "handle": sn.get("customUrl"),
                "country": sn.get("country"), "lang": lang or sn.get("defaultLanguage"),
                "subs": int(st.get("subscriberCount", 0)), "total_videos": int(st.get("videoCount", 0)),
                "niche": niche, "source": "ytapi"})
            out.append((it["id"], it["contentDetails"]["relatedPlaylists"]["uploads"]))
    con.commit()
    return out


def channel_videos(con, channel_id, uploads_playlist, max_videos=100, lang=None):
    ids, token = [], None
    while len(ids) < max_videos:
        p = dict(part="contentDetails", playlistId=uploads_playlist, maxResults=50)
        if token:
            p["pageToken"] = token
        d = _get("playlistItems", **p)
        ids += [x["contentDetails"]["videoId"] for x in d.get("items", [])]
        token = d.get("nextPageToken")
        if not token:
            break
    return update_videos(con, ids[:max_videos], lang=lang)


def update_videos(con, ids, lang=None):
    n = 0
    for i in range(0, len(ids), 50):
        d = _get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for it in d.get("items", []):
            st, sn = it["statistics"], it["snippet"]
            dur = parse_duration(it["contentDetails"]["duration"])
            db.upsert_video(con, {
                "video_id": it["id"], "channel_id": sn["channelId"], "title": sn["title"],
                "published_at": sn["publishedAt"], "duration_s": dur,
                "views": int(st.get("viewCount", 0)), "likes": int(st["likeCount"]) if "likeCount" in st else None,
                "comments": int(st["commentCount"]) if "commentCount" in st else None,
                "is_short": int(dur is not None and dur <= 60),
                "lang": lang or sn.get("defaultAudioLanguage"),
                "thumbnail_url": f"https://i.ytimg.com/vi/{it['id']}/hqdefault.jpg", "source": "ytapi"})
            n += 1
    db.refresh_channel_stats(con)
    con.commit()
    return n


def discover(con, queries, niche, lang=None, region=None, videos_per_channel=60):
    """Búsqueda -> canales -> vídeos. ~100 u. por consulta + ~3 u. por canal."""
    ids = []
    for q in queries:
        for cid in search_channels(q, lang, region):
            if cid not in ids:
                ids.append(cid)
    pairs = channel_details(con, ids, niche, lang)
    for cid, up in pairs:
        channel_videos(con, cid, up, videos_per_channel, lang)
    return len(pairs)


def backfill(con, max_videos=150, niche=None):
    """Completa todos los canales de la BD: datos del canal + sus últimas `max_videos` subidas
    con estadísticas completas. Coste aprox.: 1 u. por canal + 2 u. por cada 50 vídeos."""
    q = "SELECT channel_id, lang FROM channels" + (" WHERE niche LIKE ?" if niche else "")
    rows = con.execute(q, ([f"%{niche}%"] if niche else [])).fetchall()
    langs = {r[0]: r[1] for r in rows}
    ids = list(langs)
    pairs = []
    for i in range(0, len(ids), 50):
        d = _get("channels", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for it in d.get("items", []):
            st, sn = it["statistics"], it["snippet"]
            db.upsert_channel(con, {"channel_id": it["id"], "title": sn["title"], "handle": sn.get("customUrl"),
                                    "country": sn.get("country"), "subs": int(st.get("subscriberCount", 0)),
                                    "total_videos": int(st.get("videoCount", 0))})
            pairs.append((it["id"], it["contentDetails"]["relatedPlaylists"]["uploads"]))
    con.commit()
    n = 0
    for cid, up in pairs:
        try:
            n += channel_videos(con, cid, up, max_videos, langs.get(cid))
        except requests.HTTPError as e:
            print(f"  · {cid}: {e}")
    # además, refrescar vídeos que no estén en las últimas subidas (p.ej. éxitos antiguos)
    old = [r[0] for r in con.execute("SELECT video_id FROM videos WHERE source != 'ytapi' OR source IS NULL")]
    n += update_videos(con, old)
    return len(pairs), n
