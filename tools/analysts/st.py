import json, statistics as st, re
from collections import Counter
d=json.load(open('/tmp/claude-0/s/297221839339/scratchpad/ed.json'))
for v in d:
    v['O']=v['x']>=2; v['hL']='lite' in (v['hmodel'] or ''); v['fL']='lite' in v['model']
    c=sorted(v['cuts'] or []); iv=[b-a for a,b in zip(c,c[1:])]
    v['reg']= len(iv)>=8 and st.pstdev(iv)/st.mean(iv)<0.15 if iv and st.mean(iv)>0 else False
    blob=' '.join(json.dumps(x,ensure_ascii=False) for x in list(v['vis'].values())+list((v['ed'] or {}).values())).lower()
    v['blob']=blob
def med(xs):
    xs=[x for x in xs if x is not None]; return (round(st.median(xs),2),len(xs)) if xs else None
groups={'todos':lambda v:True,'outlier':lambda v:v['O'],'control':lambda v:not v['O'],'ES':lambda v:v['lang']=='es','EN':lambda v:v['lang']=='en',
 'ES-out':lambda v:v['lang']=='es' and v['O'],'EN-out':lambda v:v['lang']=='en' and v['O'],'x>=10':lambda v:v['x']>=10,'2<=x<10':lambda v:2<=v['x']<10,
 'hookLite':lambda v:v['hL'],'Lite-out':lambda v:v['hL'] and v['O'],'Lite-ctrl':lambda v:v['hL'] and not v['O'],'Lite-x>=10':lambda v:v['hL'] and v['x']>=10,'hookFull':lambda v:not v['hL'],'fullLite':lambda v:v['fL'],'fullFull':lambda v:not v['fL']}
KW={'HUD/contador':r'hud|contador|counter|cron[oó]metro|medidor|barra de|marcador|temporizador|reloj|timer|odómetro|velocímetro|indicador',
 'contador_numerico':r'contador|counter|cron[oó]metro|temporizador|timer|cuenta atr',
 'barra_progreso/medidor':r'barra|medidor|gauge|progreso',
 'mapa':r'mapa|\bmap\b|globo terr',
 'POV/1a persona':r'pov|primera persona|first.person',
 'zoom':r'zoom',
 'paneo/travelling':r'paneo|pan |travelling|tracking',
 'camara_estatica/fija':r'est[aá]tica|fija|frontal|2d plan',
 'shake/temblor':r'shake|temblor|sacud|vibraci',
 'flash/destello':r'flash|destello|parpadeo',
 'corte_seco':r'corte seco|corte directo|cortes directos|hard cut|corte r[aá]pido',
 'fundido':r'fundido|fade|disolvenc',
 'whip/barrido':r'barrido|whip|swipe|desliz',
 'match/morph':r'match|morph|transformaci',
 'particulas':r'part[ií]cula',
 'glow/brillo':r'glow|brillo|resplandor|ne[oó]n',
 'motion blur/lineas velocidad':r'blur|desenfoque|l[ií]neas de velocidad|speed line',
 'texto_kinetico/subtitulos':r'subt[ií]tul|texto (din[aá]mico|animado|kin[eé]tico)|kinetic|palabras clave|texto grande',
 'split_screen':r'split|pantalla dividida',
 'flechas/diagramas':r'flecha|diagrama|gr[aá]fico',
 'paleta_saturada':r'saturad|vibrant|vivo',
}
for g,f in groups.items():
    vs=[v for v in d if f(v)]; n=len(vs)
    hm=[v['hm'] or {} for v in vs]
    print(f"\n## {g} n={n}")
    print(' plano_gancho', med([h.get('plano_medio_gancho_s') for h in hm]),' cortes/min gancho', med([h.get('cortes_por_min_gancho') for h in hm]),
      ' sin reg:',med([ (v['hm'] or {}).get('cortes_por_min_gancho') for v in vs if not v['reg']]),
      ' full plano', med([ (v['ed'] or {}).get('duracion_media_plano_s') for v in vs]),' full camb/min',med([(v['ed'] or {}).get('cambios_visuales_por_minuto') for v in vs]),
      ' textos gancho',med([v['ntxt'] for v in vs]),' snd/gancho',med([len(v['snd']) for v in vs]),' dur',med([v['dur'] for v in vs]))
    print(' <=6 cortes/min (planos largos):',sum(1 for h in hm if (h.get('cortes_por_min_gancho') or 0)<=6),' >=20:',sum(1 for h in hm if (h.get('cortes_por_min_gancho') or 0)>=20))
    sc=Counter(t for v in vs for t in set(v['snd'])); print(' sonido(%vid):',{k:round(100*c/n) for k,c in sc.most_common()})
    print(' anim:',Counter(v['vis'].get('tipo_animacion') for v in vs).most_common())
    print(' ritmo:',Counter((v['ed'] or {}).get('ritmo') for v in vs).most_common())
    print(' kw%:',{k:round(100*sum(1 for v in vs if re.search(p,v['blob']))/n) for k,p in KW.items()})
print('\nregular-spaced suspects:',[(v['ch'],v['x'],v['hmodel']) for v in d if v['reg']])
