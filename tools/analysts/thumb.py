import json, re, statistics as st, collections as C
from studio import db, metrics
con=db.connect()
print([tuple(r) for r in con.execute("select kind,count(*) from analyses group by kind")])
rows=metrics.ranked(con, niche="what-if", limit=5000)
print("ranked", len(rows))
byid={r["video_id"]:r for r in rows}
th=[]
for vid,js in con.execute("select video_id,json from analyses where kind='thumb'"):
    d=json.loads(js); d=d[0] if isinstance(d,list) and len(d)==1 else d
    r=byid.get(vid)
    if not r:
        r=dict(con.execute("select v.*,c.title channel,c.lang ch_lang,c.median_views from videos v join channels c using(channel_id) where video_id=?",(vid,)).fetchone()); r["outlier"]=round(r["views"]/r["median_views"],2) if r["median_views"] else None
    hk=db.get_analysis(con,vid,"hook")
    th.append((r,d,hk))
print("thumbs",len(th))
def g(d,*k):
    for x in k: d=(d or {}).get(x) if isinstance(d,dict) else None
    return d
out=[]
for r,d,hk in sorted(th,key=lambda t:-(t[0]["outlier"] or 0)):
    m=d.get("miniatura",{}); t=d.get("titulo",{})
    out.append(dict(id=r["video_id"],x=r["outlier"],v=r["views"],lang=r.get("ch_lang"),vlang=r.get("lang"),ch=r["channel"][:18],title=r["title"],
      txt=m.get("texto"),nw=m.get("n_palabras_texto"),col=m.get("colores_dominantes"),con=m.get("contraste"),pf=m.get("punto_focal"),
      cara=m.get("personaje_o_cara"),emo=m.get("emocion"),leg=m.get("legible_en_movil"),est=m.get("estilo"),
      ttipo=t.get("tipo"),tnw=t.get("n_palabras"),tid=t.get("idioma"),rel=d.get("relacion_titulo_miniatura"),prom=d.get("promesa_vs_contenido"),
      hook=(json.dumps(hk,ensure_ascii=False)[:160] if hk else None)))
json.dump(out,open("/tmp/claude-0/s/297221839339/scratchpad/thumbs.json","w"),ensure_ascii=False,indent=0)
json.dump([dict(id=r["video_id"],x=r["outlier"],v=r["views"],lang=r.get("ch_lang"),vlang=r.get("lang"),ch=r["channel"],t=r["title"],days=r["days"]) for r in rows],open("/tmp/claude-0/s/297221839339/scratchpad/titles.json","w"),ensure_ascii=False)
