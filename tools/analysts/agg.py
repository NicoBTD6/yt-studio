import json, statistics as st, re, collections as C
d=json.load(open('/tmp/claude-0/s/297221839339/scratchpad/voz.json'))
lite=lambda r:'lite' in r['model']
for r in d: r['O']=r['x']>=2; r['L']=lite(r)
def low(s): return (s or '').lower()
TONE={'calmado/sereno':r'calm|seren|tranquil|pausad|sosegad|relaj',
 'reflexivo/contemplativo':r'reflex|contempl|introspec|existenc|melanc|nostálg|poétic',
 'cálido/cercano':r'cálid|calid|cercan|empát|amig|cómplic|emotiv|íntim|juvenil',
 'irónico/humor':r'iróni|ironi|cómic|humor|divert|cínic|cinic',
 'dinámico/enérgico':r'dinám|dinam|entusias|enérg|motivac',
 'serio/sobrio/documental':r'serio|sobri|document|solemn|clínic|grave|estoic|analít|analit|frí|direct',
 'dramático/épico/ominoso':r'dramát|épic|ominos|inquiet|misteri|intrig|cinemat',
 'didáctico/divulgativo':r'didáct|divulg|educat|pedag|explicat|científic'}
PERS={'omnisciente/observador':r'omniscien|observ|distant|imparcial',
 'divulgador/científico':r'divulg|cientí|cientif|educat|analít|analit|document|mentor',
 'amigo/cómplice/cercano':r'amig|cómplic|cercan|confes|íntim|alter ego|voz interior|empát',
 'cuentacuentos/narrador historias':r'historia|cuentacuent|story|contador',
 'irónico/cínico/cómico':r'iróni|cínic|cómic|humor'}
def cats(s,D): s=low(s); return [k for k,p in D.items() if re.search(p,s)]
def groups():
    return {'TODOS':d,'OUT x>=2':[r for r in d if r['O']],'CTRL x<2':[r for r in d if not r['O']],
     'ES':[r for r in d if r['lang']=='es'],'EN':[r for r in d if r['lang']=='en'],
     'ES out':[r for r in d if r['lang']=='es' and r['O']],'ES ctrl':[r for r in d if r['lang']=='es' and not r['O']],
     'no-Lite':[r for r in d if not r['L']],'Lite':[r for r in d if r['L']]}
def pct(rs,f):
    n=len(rs); c=sum(1 for r in rs if f(r)); return f"{c}/{n} ({round(100*c/n) if n else 0}%)"
def med(v):
    v=[x for x in v if x is not None]; return f"med {st.median(v)} (n={len(v)}, rango {min(v)}-{max(v)})" if v else '-'
for g,rs in groups().items():
    print('##',g,len(rs))
    print(' tipo',C.Counter(r['tipo'] for r in rs).most_common())
    print(' vel',C.Counter(r['velocidad'] for r in rs).most_common())
    print(' wpm',med([r['wpm'] for r in rs if r['tipo'] not in('sin_voz',)]),' wpm150',pct(rs,lambda r:r['wpm']==150))
    print(' hookwpm',med([r['hook_wpm'] for r in rs]),' gaps4',med([r['hook_gaps4'] for r in rs]),' hooksfx',med([r['hook_sfx'] for r in rs]))
    print(' texto=narr',pct(rs,lambda r:r['texto_en_pantalla_como_narracion']))
    voiced=[r for r in rs if r['tipo'] not in ('sin_voz',)]
    tc=C.Counter(c for r in voiced for c in cats(r['tono'],TONE)); print(' TONO',[(k,f"{v}/{len(voiced)}") for k,v in tc.most_common()])
    pc=C.Counter(c for r in voiced for c in cats(r['personalidad'],PERS)); print(' PERS',[(k,f"{v}/{len(voiced)}") for k,v in pc.most_common()])
    print(' musica', pct(rs,lambda r: bool(r['musica']) and not re.search(r'^(no|sin|ninguna|n/a)',low(r['musica']))))
