import sys, runpy, io, contextlib, json, numpy as np
sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/src")
b=io.StringIO(); sys.argv=["apercu.py","bas"]
with contextlib.redirect_stdout(b): E=runpy.run_path("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/src/apercu.py",run_name="__main__")
import disj as DJ
def dehors(p,P):
    P=np.array(P); n=len(P); ins=False; dm=1e9
    for i in range(n):
        A,B=P[i],P[(i+1)%n]; e=B-A; t=np.clip((p-A)@e/(e@e),0,1); dm=min(dm,np.linalg.norm(p-A-t*e))
        if (A[1]>p[1])!=(B[1]>p[1]) and p[0]<(B[0]-A[0])*(p[1]-A[1])/(B[1]-A[1])+A[0]: ins=not ins
    return -dm if ins else dm
import gravures as G_
L=E.get("G_L") or json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/sortie/gravures.json",encoding="utf-8")); L=L["gravures"] if isinstance(L,dict) else L
T={"disj_plaque":DJ.tole_plaque(),"disj_bande":DJ.tole_bande()}
for e in L:
    if e["genre"]!="dessin" or not isinstance(e["plan"],str) or e["plan"] not in T or e.get("noeud"): continue
    c,s=np.cos(np.radians(e.get("tourne",0))),np.sin(np.radians(e.get("tourne",0))); m=-9; q=None
    for t in e["traces"]:
        for x,y in t.get("poly",[]):
            p=np.array([e["u"]+x*c-y*s,e["v"]+x*s+y*c]); d=dehors(p,T[e["plan"]])
            if d>m: m=d; q=p
    if m>-.4: print(e["plan"],"u%.0f v%.0f"%(e["u"],e["v"]),[t.get("couleur") for t in e["traces"]][:3],"bord : %+.2f mm"%m,"vers",np.round(q,1))
