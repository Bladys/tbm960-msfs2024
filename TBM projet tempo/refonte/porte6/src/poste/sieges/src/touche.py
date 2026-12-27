# -*- coding: utf-8 -*-
"""touche.py : quelle piece voit-on au bout d'un rayon (repere S, siege gauche)."""
import sys,io,contextlib; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import sans_blender, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import construire as K; K.finitions(); N=K.siege()
T,L=[],[]
for n in N:
    for l in n.lots:
        for f,m,il in zip(l["f"],l["m"],l["il"]):
            for i in range(1,len(f)-1): T.append([l["v"][f[0]],l["v"][f[i]],l["v"][f[i+1]]]); L.append((n.nom,m,il))
T=np.array(T)
def tir(o,d,k=4):
    o,d=np.array(o,float),np.array(d,float); d/=np.linalg.norm(d); a,b,c=T[:,0],T[:,1],T[:,2]; e1,e2=b-a,c-a; p=np.cross(d,e2); det=(e1*p).sum(1); ok=np.abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0); s=o-a; u=(s*p).sum(1)*inv; q=np.cross(s,e1); v=(q@d)*inv; t=(e2*q).sum(1)*inv; h=ok&(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(t>1e-3); i=np.nonzero(h)[0]; i=i[np.argsort(t[i])][:k]; return [(round(float(t[j]),1),"face" if det[j]>0 else "DOS",L[j],np.round(o+d*t[j],1).tolist()) for j in i]
if __name__=="__main__":
    o=(-8,356,356)
    for c in ((75,-107,-3),(75,-107,-6),(75,-107,-9),(0,-107,-6),(110,-107,-4)): print(c); [print("    ",r) for r in tir(o,np.array(c)-np.array(o))]
