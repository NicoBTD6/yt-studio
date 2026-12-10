import json, statistics as st, sys
from collections import Counter
from studio import db, metrics
con=db.connect()
rows=metrics.ranked(con,niche='what-if',limit=1000)
ids={r['video_id']:r for r in rows}
out=[]
for vid,r in ids.items():
    full=db.get_analysis(con,vid,'full'); hook=db.get_analysis(con,vid,'hook')
    if not full: continue
    m=con.execute("select model from analyses where video_id=? and kind='full'",(vid,)).fetchone()[0]
    mh=con.execute("select model from analyses where video_id=? and kind='hook'",(vid,)).fetchone()
    vis=full.get('visual') or {}
    h=hook or {}
    out.append(dict(id=vid,t=r['title'][:60],ch=r['channel'],x=r['outlier'],lang=r.get('lang') or r['ch_lang'],dur=round((r['duration_s'] or 0)/60,1),
      model=m,hmodel=mh[0] if mh else None,ed=full.get('edicion'),
      vis={k:vis.get(k) for k in ['tipo_animacion','estilo_artistico','camara','transiciones','efectos','conceptos_abstractos','textos_y_hud','paleta_colores']},
      cuts=h.get('cortes_s'),snd=[e.get('tipo') for e in (h.get('eventos_sonido') or [])],hm=h.get('_metricas'),ntxt=len(h.get('textos_en_pantalla') or [])))
json.dump(out,open('/tmp/claude-0/s/297221839339/scratchpad/ed.json','w'),ensure_ascii=False)
print(len(out))
