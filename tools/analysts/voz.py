import json, sys
from studio import db, metrics
con = db.connect()
rows = metrics.ranked(con, niche='what-if', limit=5000)
out = []
for r in rows:
    f = db.get_analysis(con, r['video_id'], 'full')
    if not f: continue
    m = con.execute("select model from analyses where video_id=? and kind='full'", (r['video_id'],)).fetchone()[0]
    h = db.get_analysis(con, r['video_id'], 'hook') or {}
    v = f.get('voz') or {}; g = f.get('guion') or {}; e = f.get('edicion') or {}
    fr = h.get('frases_dichas') or []
    hw = None; gaps = None
    if len(fr) >= 3:
        ts = [x.get('t_s') or 0 for x in fr]
        span = ts[-1] - ts[0]
        w = sum(len((x.get('texto') or '').split()) for x in fr[:-1])
        hw = round(w / span * 60) if span > 0 else None
        d = [b - a for a, b in zip(ts, ts[1:])]
        gaps = sum(1 for x in d if x >= 4)
    ev = h.get('eventos_sonido') or []
    out.append(dict(id=r['video_id'], ch=r['channel'], lang=r.get('lang') or r.get('ch_lang'), x=r['outlier'],
        views=r['views'], dur=round((r['duration_s'] or 0)/60, 1), model=m,
        **{k: v.get(k) for k in ['hay_narrador','tipo','genero','idioma_acento','tono','personalidad','velocidad','entonacion','pausas','enfasis','emocion','relacion_con_imagen','texto_en_pantalla_como_narracion']},
        wpm=g.get('palabras_por_minuto_estimadas'), musica=e.get('musica'), sfx=e.get('efectos_sonido'),
        hook_wpm=hw, hook_frases=len(fr), hook_gaps4=gaps, hook_sfx=len(ev),
        hook_sfx_tipos=[x.get('tipo') for x in ev]))
json.dump(out, open(sys.argv[1], 'w'), ensure_ascii=False, indent=0)
print(len(out))
