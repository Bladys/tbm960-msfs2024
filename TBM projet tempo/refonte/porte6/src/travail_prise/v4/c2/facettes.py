import pickle as _p; ANN,FON,SURF=_p.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/c2/ids.pkl","rb"))
import pickle,numpy as np
D="refonte/porte6/src/travail_prise/v4/c2/"
A=pickle.load(open(D+"neuf.pkl","rb"))["PP_GARNITURE_HAUT"]; tp=pickle.load(open(D+"topo.pkl","rb")); R=pickle.load(open(D+"rep.pkl","rb"))
H=lambda v: np.stack([v[:,0],v[:,2],-v[:,1]],1)/0.0254
V=H(A["v"]); t=A["t"]; C=tp["C"]; fn=tp["fn"]; area=tp["area"]; c0,ax=R["c0"],R["ax"]
fnH=np.stack([fn[:,0],fn[:,2],-fn[:,1]],1)
for nom,sel in (("bossage (hors creux)",~np.isin(C,[ANN,FON])),("creux",np.isin(C,[ANN,FON]))):
    res=[]
    for (a,b),l in tp["E"].items():
        if len(l)!=2: continue
        f,g=l[0][0],l[1][0]
        if not (sel[f] and sel[g]) or area[f]<1e-9 or area[g]<1e-9: continue
        m=(V[a]+V[b])/2
        if not (-95<(m-c0)@ax*25.4<118) or np.linalg.norm(m-c0)*25.4>130: continue
        ang=np.degrees(np.arccos(np.clip(fnH[f]@fnH[g],-1,1)))
        res.append((ang,float((m-c0)@ax*25.4),float(np.linalg.norm(V[a]-V[b])*25.4)))
    r=np.array(res); print(nom,"aretes",len(r),"angle entre faces : mediane %.1f, 99e %.1f, max %.1f ; >12 deg : %d, >25 deg : %d"%(np.median(r[:,0]),np.percentile(r[:,0],99),r[:,0].max(),(r[:,0]>12).sum(),(r[:,0]>25).sum()))
    for x in sorted(res,reverse=True)[:8]: print("    %.0f deg a s=%.0f mm, arete %.1f mm"%x)
