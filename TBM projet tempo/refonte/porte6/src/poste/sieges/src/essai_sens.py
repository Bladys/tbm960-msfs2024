# -*- coding: utf-8 -*-
"""essai_sens.py : aretes ou deux faces voisines ne tournent pas dans le meme sens, piece par piece (sans Blender)."""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, construire as K
K.finitions()
for n in K.casque() + (K.siege() + K.masques() if "tout" in sys.argv else []):
    V=[];F=[];I=[]
    for l in n.lots:
        d=sum(map(len,V)); V.append(l["v"]); F+=[tuple(i+d for i in f) for f in l["f"]]; I+=list(l["il"])
    V=np.concatenate(V); k=np.unique(np.round(V*500).astype(int),axis=0,return_inverse=True)[1].ravel(); E={}
    for i,f in enumerate(F):
        g=[k[a] for a in f]
        for a,b in zip(g,g[1:]+g[:1]):
            if a!=b: E.setdefault((min(a,b),max(a,b)),[]).append((i,a<b))
    C={}
    for e,l in E.items():
        if len(l)==2 and l[0][1]==l[1][1]: c=tuple(sorted((I[l[0][0]].split("#")[0],I[l[1][0]].split("#")[0]))); C.setdefault(c,[]).append(l)
    if C: print(n.nom,{c:len(v) for c,v in C.items()})
    for c,v in C.items():
        for (i,_),(j,_) in v[:3]:
            for q in (i,j): p=V[list(F[q])]; m=np.cross(p[1]-p[0],p[2]-p[0]); print("  ",I[q],len(F[q]),"centre",p.mean(0).round(1),"n",np.round(m/max(np.linalg.norm(m),1e-9),2))
