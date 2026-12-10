import json, re, statistics as st, collections as C
T=json.load(open('/tmp/claude-0/s/297221839339/scratchpad/titles.json'))
T=[t for t in T if t['x'] is not None]
print("n",len(T), "channels",len({t['ch'] for t in T}), C.Counter(t['lang'] for t in T))
ES=re.compile(r"[¿¡ñáéíóú]|\b(que|qué|pasaría|si|los|las|del|el|la|tu|tus|cuando|por|con|para|una|un|días|años)\b",re.I)
for t in T:
    s=t['t']; t['tl']='es' if ES.search(s) else 'en'
    t['auto']= t['lang']=='es' and t['tl']=='en'
emo=re.compile('[\U0001F300-\U0001FAFF☀-➿]')
F={
 'starts_what_if':lambda s:bool(re.match(r"\s*(what if|¿?qu[eé] pasar[ií]a si|¿?y si)",s,re.I)),
 'what_if_you':lambda s:bool(re.match(r"\s*(what if (you|your)|¿?qu[eé] pasar[ií]a si (tu|tú|tuvieras|fueras|pudieras|\w+ras|\w+ses)|¿?y si (tu|tú|\w+ras))",s,re.I)),
 'couldnt_stop':lambda s:bool(re.search(r"(couldn.t|can.t|won.t|never) stop|kept|forever|every (second|day|hour|minute)|cada (segundo|día|minuto|hora)|sin parar|para siempre",s,re.I)),
 'has_number':lambda s:bool(re.search(r"\d",s)),
 'big_mult':lambda s:bool(re.search(r"\d+\s?(x|×)|\d+%|infinit|∞|googol|million|billion|trillion|mill[oó]n",s,re.I)),
 'time_span':lambda s:bool(re.search(r"\b(year|years|days|day|hours|minutes|seconds|años|días|horas|minutos|segundos)\b",s,re.I)),
 'caps_word':lambda s:any(len(w)>=3 and w.isupper() and w.isalpha() for w in re.findall(r"\w+",s)),
 'emoji':lambda s:bool(emo.search(s)),
 'question':lambda s:'?' in s,
 'ellipsis':lambda s:'…' in s or '...' in s,
 'first_person':lambda s:bool(re.search(r"\b(I|I'm|my|me|yo|mi|mis|me)\b",s)),
 'IQ':lambda s:'IQ' in s or 'coeficiente' in s.lower(),
 'reborn/memories':lambda s:bool(re.search(r"reborn|memor|recuerdo|renac|back to|volv",s,re.I)),
}
def q(vals,p): v=sorted(vals); return v[int(p*(len(v)-1))]
def comp(S,label):
    xs=[t['x'] for t in S]; q1,q3=q(xs,.25),q(xs,.75)
    top=[t for t in S if t['x']>=q3]; bot=[t for t in S if t['x']<=q1]
    print(f"\n== {label} n={len(S)} Q1={q1} Q3={q3} top={len(top)} bot={len(bot)} top_channels={len({t['ch'] for t in top})} bot_channels={len({t['ch'] for t in bot})}")
    for nm,f in [('words',lambda s:len(s.split())),('chars',len)]:
        print(f"  {nm}: top mean {st.mean(f(t['t']) for t in top):.1f} med {st.median(f(t['t']) for t in top)} | bot mean {st.mean(f(t['t']) for t in bot):.1f} med {st.median(f(t['t']) for t in bot)}")
    for nm,f in F.items():
        a=sum(f(t['t']) for t in top)/len(top); b=sum(f(t['t']) for t in bot)/len(bot)
        al=sum(f(t['t']) for t in S)/len(S)
        # median x with vs without
        w=[t['x'] for t in S if f(t['t'])]; wo=[t['x'] for t in S if not f(t['t'])]
        print(f"  {nm:16} top {a:4.0%} bot {b:4.0%} all {al:4.0%} | medx with {st.median(w) if w else '-'} (n={len(w)}) w/o {st.median(wo) if wo else '-'}")
    return top,bot
top,bot=comp(T,"ALL")
print("top channels",C.Counter(t['ch'] for t in top).most_common(8))
print("bot channels",C.Counter(t['ch'] for t in bot).most_common(8))
comp([t for t in T if t['lang']=='en'],"EN channels")
comp([t for t in T if t['lang']=='es'],"ES channels (all)")
comp([t for t in T if t['lang']=='es' and not t['auto']],"ES channels, titles in Spanish")
print("\nauto-translated ES titles:",sum(t['auto'] for t in T), "of", sum(t['lang']=='es' for t in T))
print("by channel autotrans:",C.Counter(t['ch'] for t in T if t['auto']).most_common(10))
# recurrent words top vs bot
stop=set("what if you the a of to and in your for was were had with on it is que si de la el en tu los las un una por del se pasaría qué y".split())
def words(S): return C.Counter(w for t in S for w in set(re.findall(r"[a-záéíóúñ0-9]+",t['t'].lower())) if w not in stop)
wt,wb=words(top),words(bot)
print("\nwords over-rep in top (count top/bot):", sorted([(w,c,wb[w]) for w,c in wt.items() if c>=5], key=lambda z:-(z[1]+1)/(z[2]+1))[:25])
print("words over-rep in bot:", sorted([(w,c,wt[w]) for w,c in wb.items() if c>=5], key=lambda z:-(z[1]+1)/(z[2]+1))[:20])
# age confound
print("\nage days top med",st.median(t['days'] or 0 for t in top),"bot",st.median(t['days'] or 0 for t in bot))
# within-channel: per channel, compare feature x vs channel's own
print("\nwithin-channel (channels with >=8 vids): median x with vs without feature, pooled log ratio")
import math
bych=C.defaultdict(list)
for t in T: bych[t['ch']].append(t)
for nm,f in F.items():
    diffs=[]
    for ch,S in bych.items():
        if len(S)<8: continue
        w=[t['x'] for t in S if f(t['t'])]; wo=[t['x'] for t in S if not f(t['t'])]
        if len(w)>=2 and len(wo)>=2: diffs.append(math.log(st.median(w)/st.median(wo)) if st.median(wo)>0 and st.median(w)>0 else 0)
    if diffs: print(f"  {nm:16} channels={len(diffs)} mean log-ratio {st.mean(diffs):+.2f} (x{math.exp(st.mean(diffs)):.2f}) pos={sum(d>0 for d in diffs)}/{len(diffs)}")
print("\nTOP 20:"); [print(" ",t['x'],t['lang'],t['ch'][:14],'|',t['t'][:80]) for t in sorted(T,key=lambda t:-t['x'])[:20]]
print("\nTAIL x>=5 vs x<1")
hi=[t for t in T if t['x']>=5]; lo=[t for t in T if t['x']<1]
print(len(hi),len(lo),"x==1.0 exact:",sum(t['x']==1.0 for t in T), "channels<5 vids:",sum(len(v)<5 for v in bych.values()))
for nm,f in F.items():
    print(f"  {nm:16} hi {sum(f(t['t']) for t in hi)/len(hi):4.0%} lo {sum(f(t['t']) for t in lo)/len(lo):4.0%}")
cs=[t for t in T if F['couldnt_stop'](t['t'])]
print("couldnt_stop x dist:",sorted(t['x'] for t in cs))
print("Minute Zero:",sorted(t['x'] for t in T if t['ch']=='Minute Zero'))
