import json, statistics as st, sys
from collections import Counter
R = json.load(open(sys.argv[1]))
bad=[r for r in R if r["tec_last"] and r["tec_last"]>1.0]
print("videos con t_s>duracion:", len(bad), "lite:", sum(r["lite"] for r in bad))
print("canales:", Counter(r["ch"] for r in R).most_common(12))
print("canales ctrl:", Counter(r["ch"] for r in R if r["x"]<2).most_common())
L=[r for r in R if r["lite"]]
for nm,G in [("lite_out",[r for r in L if r["x"]>=2]),("lite_ctrl",[r for r in L if r["x"]<2])]:
    print(nm,len(G),"tec_pm",round(st.median(r["tec_pm"] for r in G),2),"ngir",st.median(r["ngir"] for r in G),"nsec",st.median(r["nsec"] for r in G),"hfin",st.median(r["hfin"] for r in G),"gir1",round(st.median(r["gir1"] for r in G if r["gir1"]),2),
      Counter(r["htipo"] for r in G).most_common(3))
# spearman x vs metrics
def rank(v):
    s=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v)
    for k,i in enumerate(s): r[i]=k
    return r
def sp(a,b):
    ra,rb=rank(a),rank(b); n=len(a); ma=sum(ra)/n; mb=sum(rb)/n
    num=sum((x-ma)*(y-mb) for x,y in zip(ra,rb)); den=(sum((x-ma)**2 for x in ra)*sum((y-mb)**2 for y in rb))**.5
    return round(num/den,2)
for f in ["tec_pm","ngir","nsec","hfin","gir1","dur"]:
    G=[r for r in R if r[f] is not None]
    Gl=[r for r in G if r["lite"]]
    print("spearman x~",f,"all",sp([r["x"] for r in G],[r[f] for r in G]),"lite-only",sp([r["x"] for r in Gl],[r[f] for r in Gl]))
# early technique: técnica en primeros 30s
for nm,G in [("out",[r for r in R if r["x"]>=2]),("ctrl",[r for r in R if r["x"]<2])]:
    print(nm,"% con tecnica <=30s", round(100*sum(any(isinstance(t,(int,float)) and t<=30 for t,_ in r["tecs"]) for r in G)/len(G)),
          "% gancho pregunta+in_media", round(100*sum(r["htipo"]=="pregunta_hipotetica" for r in G)/len(G)))
# positions of giro sections relative
print("estructura giro rel pos (out):", [round(r["tstarts"][i]/(r["dur"]*60),2) for r in R if r["x"]>=2 for i,f in enumerate(r["funcs"]) if f=="giro" and isinstance(r["tstarts"][i],(int,float))][:60])
# cta section position
ctas=[(r["tstarts"][i]/(r["dur"]*60)) for r in R for i,f in enumerate(r["funcs"]) if f=="cta" and isinstance(r["tstarts"][i],(int,float))]
print("cta rel pos:", sorted(round(c,2) for c in ctas))
print("% con seccion contexto:", round(100*sum('contexto' in r['funcs'] for r in R)/len(R)))
# end type x technique cliffhanger
print("top table")
for r in sorted(R,key=lambda r:-r["x"])[:20]:
    print(f'{r["x"]:7.1f} {r["lang"]} {r["dur"]:5.1f} {"L" if r["lite"] else "F"} {r["htipo"]:22} h{r["hfin"]:>3} sec{r["nsec"]:>2} tec{r["ntec"]} gir{r["ngir"]} g1={r["gir1"] and round(r["gir1"],1)} fin={r["fin"]} | {r["ch"][:22]} | {r["title"][:60]}')
