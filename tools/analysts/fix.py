import json, statistics as st, sys
from collections import Counter
R = json.load(open(sys.argv[1]))
def fx(t): return (t//100)*60 + t%100 if isinstance(t,(int,float)) and t>=100 and t%100<60 else t
for r in R:
    ts=[t for t in r["tstarts"] if isinstance(t,(int,float))]
    r["bad"]= bool(ts) and max(ts)/(r["dur"]*60)>1.0
    c = fx if r["bad"] else (lambda t:t)
    r["ts2"]=[c(t) for t in r["tstarts"]]; r["tecs2"]=[(c(t),k) for t,k in r["tecs"]]
    gts=[]  # giros not stored; approximate via gir1 minutes
    r["gir1c"] = (c(round(r["gir1"]*60))/60) if r["gir1"] is not None else None
    D=r["dur"]*60
    r["maxrel2"]=max([t for t in r["ts2"] if isinstance(t,(int,float))] or [0])/D
    def first(f):
        v=[t for t,ff in zip(r["ts2"],r["funcs"]) if ff==f and isinstance(t,(int,float))]; return v[0]/D if v else None
    r["pos_giro"]=first("giro"); r["pos_climax"]=first("climax"); r["pos_cta"]=first("cta")
    gh=[t for t,ff in zip(r["ts2"],r["funcs"]) if ff=="gancho"]
    nx=[t for t,ff in zip(r["ts2"],r["funcs"]) if ff!="gancho" and isinstance(t,(int,float)) and t>0]
    r["fin_gancho_sec"]=min(nx) if nx else None
    tt=sorted(t for t,_ in r["tecs2"] if isinstance(t,(int,float)))
    r["tec_gap_max"]=max([b-a for a,b in zip([0]+tt, tt+[D])])/60 if True else None
    r["tec_last_rel"]=tt[-1]/D if tt else None
print("still >1.05 after fix:", sum(r["maxrel2"]>1.05 for r in R))
def med(v):
    v=[x for x in v if x is not None]; return (round(st.median(v),2),len(v)) if v else None
G={"todos":R,"out":[r for r in R if r["x"]>=2],"ctrl":[r for r in R if r["x"]<2],"ES":[r for r in R if r["lang"]=="es"],"EN":[r for r in R if r["lang"]!="es"],"top15":sorted(R,key=lambda r:-r["x"])[:15]}
for k,g in G.items():
    print(k,len(g),{f:med([r[f] for r in g]) for f in ["gir1c","pos_giro","pos_climax","pos_cta","fin_gancho_sec","tec_gap_max","tec_last_rel"]})
    print("   % con cta seccion", round(100*sum(r["pos_cta"] is not None for r in g)/len(g)),
          "% primera seccion no-gancho <=30s", round(100*sum((r['fin_gancho_sec'] or 999)<=30 for r in g)/len(g)),
          "% hueco max tecnicas >3min", round(100*sum(r['tec_gap_max']>3 for r in g)/len(g)))
json.dump(R,open(sys.argv[2],"w"),ensure_ascii=False)
