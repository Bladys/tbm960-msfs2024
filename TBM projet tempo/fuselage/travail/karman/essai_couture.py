import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, pieces_fus_karman as K
np.set_printoptions(precision=3,suppress=True,linewidth=200)
sauve={}
def faux(nom,L,*a,**k): sauve["L"]=L; raise SystemExit
K.coque=faux
try: K.carenage_arriere_g()
except SystemExit: pass
L=sauve["L"]; c=np.array([16.5,-24.6,-198.95])
for i,b in enumerate(L):
    P=b["P"]; d=np.linalg.norm(P-c,axis=1)
    print("morceau",i,len(P),[ (int(j),P[j].round(3).tolist(), None if b.get("TS") is None else b["TS"][j].round(3).tolist()) for j in np.argsort(d)[:6] if d[j]<.9])
S_=K._soude(L); P,N,UV,G,C,M=S_; us=np.unique(np.concatenate([np.array(g) for g in G]))
d=np.linalg.norm(P[us]-c,axis=1); print("soude",[(int(us[j]),P[us[j]].round(3).tolist()) for j in np.argsort(d)[:8]])
P,N,UV,G,C,M=K._affine(L,S_); us=np.unique(np.concatenate([np.array(g) for g in G])); d=np.linalg.norm(P[us]-c,axis=1); print("affine",len(us)); 
for j in np.argsort(d)[:16]: print("   ",int(us[j]),P[us[j]].round(3).tolist(), sorted({int(UV[q,0]//300) for g,cc in zip(G,C) for k,q in zip(g,cc) if k==us[j]}))
