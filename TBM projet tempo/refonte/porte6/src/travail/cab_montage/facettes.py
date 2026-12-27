# facettes.py : angle entre segments successifs des bords libres des pieces neuves (les vrais coins > 35 degres sont exclus)
import json, numpy as np
from collections import defaultdict
Z=np.load("neuf.npz"); P,I=Z["P"],Z["I"]; K=json.loads(str(Z["K"])); R=defaultdict(lambda:[])
noms=np.array([k["nom"] for k in K])[I]
for n in sorted(set(noms)):
    X=P[noms==n].reshape(-1,3); key=np.round(X/2e-5).astype(np.int64); u,inv=np.unique(key,axis=0,return_inverse=True); V=np.zeros((len(u),3)); V[inv]=X; T=inv.reshape(-1,3)
    E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); e,c=np.unique(E,axis=0,return_counts=True); b=e[(c==1)&(e[:,0]!=e[:,1])]
    adj=defaultdict(list)
    for i,j in b: adj[i].append(j); adj[j].append(i)
    ang=[]; lon=[]
    for v,l in adj.items():
        if len(l)!=2: continue
        a=V[v]-V[l[0]]; d=V[l[1]]-V[v]; la,ld=np.linalg.norm(a),np.linalg.norm(d)
        if la<2e-4 or ld<2e-4: continue
        th=np.degrees(np.arccos(np.clip(a@d/la/ld,-1,1)))
        if th<35: ang.append(th); lon.append(max(la,ld)*1000)
    if not ang: continue
    ang=np.array(ang); lon=np.array(lon); bad=(ang>4.5)&(lon>3)
    R[K[int(I[noms==n][0])]["src"]].append((int(bad.sum()),n,float(ang.max()),float(np.percentile(ang,95)),float(np.median(lon[bad])) if bad.any() else 0))
for s,l in R.items():
    print("==",s," pieces avec des segments > 4,5 deg (longueur > 3 mm) :",sum(x[0]>0 for x in l),"/",len(l),"; total",sum(x[0] for x in l))
    for x in sorted(l,reverse=True)[:6]: print("    %-22s %4d sommets, max %.1f deg, p95 %.1f, long. med %.1f mm"%(x[1],x[0],x[2],x[3],x[4]))
