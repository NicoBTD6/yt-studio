import json, statistics as st, sys
from collections import Counter
from studio import db, metrics
con = db.connect()
rows = metrics.ranked(con, niche="what-if", limit=1000, min_dur=0, longform=False)
rk = {r["video_id"]: r for r in rows}
recs = []
for vid, model, js in con.execute("select video_id, model, json from analyses where kind='full'"):
    d = json.loads(js); d = d[0] if isinstance(d, list) and len(d)==1 else d
    r = rk.get(vid)
    if not r: continue
    g = d.get("guion") or {}
    dur = r["duration_s"] or 0
    tec = g.get("tecnicas_retencion") or []
    gir = g.get("giros_y_sorpresas") or []
    est = g.get("estructura") or []
    gt = [x.get("t_s") for x in gir if isinstance(x.get("t_s"), (int, float))]
    tt = [x.get("t_s") for x in tec if isinstance(x.get("t_s"), (int, float))]
    lang = r.get("ch_lang") or r.get("lang")
    rec = dict(vid=vid, ch=r["channel"], title=r["title"], x=r["outlier"], views=r["views"], lang=lang,
               dur=dur/60, lite="lite" in model, model=model,
               htipo=(g.get("gancho") or {}).get("tipo"), hfin=(g.get("gancho") or {}).get("t_fin_s"),
               htxt=(g.get("gancho") or {}).get("texto_literal"),
               nsec=len(est), funcs=[e.get("funcion") for e in est], tstarts=[e.get("t_inicio_s") for e in est],
               ntec=len(tec), tecs=[(x.get("t_s"), x.get("tecnica")) for x in tec],
               tec_pm=len(tec)/(dur/60) if dur else None,
               ngir=len(gir), gir1=min(gt)/60 if gt else None,
               tec_last=(max(tt)/dur if tt and dur else None),
               fin=(g.get("final") or {}).get("tipo"), trans=g.get("transiciones_entre_escenas"),
               ppm=g.get("palabras_por_minuto_estimadas"))
    recs.append(rec)
json.dump(recs, open(sys.argv[1], "w"), ensure_ascii=False)
print(len(recs))
