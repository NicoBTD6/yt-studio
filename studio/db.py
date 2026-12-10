"""Base de datos SQLite (sin dependencias). Una sola fuente de verdad que comparten
todos los especialistas: canales, vídeos, instantáneas de métricas, análisis,
ideas y proyectos."""
import json
import sqlite3
import statistics
from datetime import datetime, timezone

from .config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS channels(
  channel_id TEXT PRIMARY KEY, title TEXT, handle TEXT, lang TEXT, country TEXT,
  subs INTEGER, total_videos INTEGER, median_views REAL, mean_views REAL,
  niche TEXT, style TEXT, source TEXT, notes TEXT,
  discovered_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS videos(
  video_id TEXT PRIMARY KEY, channel_id TEXT, title TEXT, published_at TEXT,
  duration_s INTEGER, views INTEGER, likes INTEGER, comments INTEGER,
  is_short INTEGER DEFAULT 0, lang TEXT, thumbnail_url TEXT, source TEXT,
  fetched_at TEXT);
CREATE TABLE IF NOT EXISTS snapshots(
  video_id TEXT, ts TEXT, views INTEGER, likes INTEGER, comments INTEGER,
  PRIMARY KEY(video_id, ts));
CREATE TABLE IF NOT EXISTS analyses(
  video_id TEXT, kind TEXT, model TEXT, created_at TEXT, tokens INTEGER,
  json TEXT, PRIMARY KEY(video_id, kind));
CREATE TABLE IF NOT EXISTS ideas(
  id INTEGER PRIMARY KEY AUTOINCREMENT, niche TEXT, title TEXT, series TEXT,
  json TEXT, status TEXT DEFAULT 'nueva', created_at TEXT);
CREATE TABLE IF NOT EXISTS projects(
  slug TEXT PRIMARY KEY, idea_id INTEGER, title TEXT, status TEXT,
  created_at TEXT);
CREATE INDEX IF NOT EXISTS ix_v_ch ON videos(channel_id);
"""


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def connect():
    con = sqlite3.connect(DB_PATH, timeout=60)
    con.execute("PRAGMA journal_mode=WAL")
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def _merge(con, table, key, row):
    """Upsert que no pisa valores existentes con None."""
    row = {k: v for k, v in row.items() if v is not None}
    cols = ",".join(row)
    q = ",".join("?" * len(row))
    upd = ",".join(f"{c}=excluded.{c}" for c in row if c != key)
    con.execute(
        f"INSERT INTO {table}({cols}) VALUES({q}) ON CONFLICT({key}) DO UPDATE SET {upd}"
        if upd else f"INSERT OR IGNORE INTO {table}({cols}) VALUES({q})",
        list(row.values()),
    )


def upsert_channel(con, ch):
    ch = dict(ch)
    ch["updated_at"] = now()
    exists = con.execute("SELECT 1 FROM channels WHERE channel_id=?", (ch["channel_id"],)).fetchone()
    if not exists:
        ch.setdefault("discovered_at", now())
    _merge(con, "channels", "channel_id", ch)


def upsert_video(con, v):
    v = dict(v)
    v["fetched_at"] = now()
    if v.get("duration_s") is not None and v.get("is_short") is None:
        v["is_short"] = int(v["duration_s"] <= 180 and "/shorts/" in (v.get("url") or ""))
    v.pop("url", None)
    _merge(con, "videos", "video_id", v)
    if v.get("views") is not None:
        con.execute(
            "INSERT OR REPLACE INTO snapshots VALUES(?,?,?,?,?)",
            (v["video_id"], now()[:10], v.get("views"), v.get("likes"), v.get("comments")),
        )


def refresh_channel_stats(con, channel_id=None):
    """Recalcula mediana/media de vistas por canal (solo vídeos largos)."""
    ids = [channel_id] if channel_id else [r[0] for r in con.execute("SELECT channel_id FROM channels")]
    for cid in ids:
        views = [r[0] for r in con.execute(
            "SELECT views FROM videos WHERE channel_id=? AND views IS NOT NULL AND is_short=0 AND COALESCE(duration_s, 9999) >= 240", (cid,))]
        if views:
            con.execute("UPDATE channels SET median_views=?, mean_views=? WHERE channel_id=?",
                        (statistics.median(views), statistics.fmean(views), cid))


def save_analysis(con, video_id, kind, model, data, tokens=0):
    con.execute("INSERT OR REPLACE INTO analyses VALUES(?,?,?,?,?,?)",
                (video_id, kind, model, now(), tokens, json.dumps(data, ensure_ascii=False)))
    con.commit()


def get_analysis(con, video_id, kind):
    r = con.execute("SELECT json FROM analyses WHERE video_id=? AND kind=?", (video_id, kind)).fetchone()
    if not r:
        return None
    d = json.loads(r[0])
    return d[0] if isinstance(d, list) and len(d) == 1 else d
