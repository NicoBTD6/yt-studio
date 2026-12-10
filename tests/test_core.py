import os
import tempfile

os.environ["STUDIO_DB"] = tempfile.mktemp(suffix=".db")

from studio import analyze, db, ingest, metrics, patterns  # noqa: E402


def test_parsers():
    assert ingest.parse_duration("9:01") == 541
    assert ingest.parse_duration("1:58:56") == 7136
    assert ingest.parse_duration("PT10M5S") == 605
    assert ingest.parse_count("2.5M views") == 2_500_000
    assert ingest.parse_count("24.4K subscribers") == 24_400
    assert ingest.parse_count("1,234") == 1234


def test_ingest_rank_patterns():
    con = db.connect()
    vids = [{"video_id": f"v{i}", "channel_id": "c1", "title": f"What if {i}", "views": v,
             "published_at": "2026-11-01", "duration": "10:00"} for i, v in enumerate([1000, 2000, 3000, 50000])]
    nc, nv = ingest.ingest_obj(con, {"niche": "t", "channels": [{"channel_id": "c1", "title": "C", "lang": "en"}], "videos": vids})
    assert (nc, nv) == (1, 4)
    top = metrics.ranked(con, niche="t")
    assert top[0]["video_id"] == "v3" and top[0]["outlier"] == 20.0
    db.save_analysis(con, "v3", "full", "m", [{"formato": "pov_segunda_persona", "guion": {"gancho": {"tipo": "pregunta_hipotetica", "t_fin_s": 8}}}])
    assert db.get_analysis(con, "v3", "full")["formato"] == "pov_segunda_persona"
    d = patterns.digest(con, "t")
    assert d["observado"]["outliers_x2"]["n_videos"] == 1
    assert d["observado"]["todos"]["gancho_tipo"][0].startswith("pregunta_hipotetica")


def test_hook_metrics():
    m = analyze.hook_metrics({"cortes_s": [2, 4, 6, 70]}, 60)
    assert m["cortes_en_gancho"] == 3 and m["plano_medio_gancho_s"] == 15.0


def test_fix_times():
    d = {"guion": {"estructura": [{"t_inicio_s": 530}, {"t_inicio_s": 90}]}}
    assert analyze.fix_times(d, 400) == 1 and d["guion"]["estructura"][0]["t_inicio_s"] == 330
