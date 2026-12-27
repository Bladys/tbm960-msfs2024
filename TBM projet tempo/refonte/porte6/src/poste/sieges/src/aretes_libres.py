# -*- coding: utf-8 -*-
"""aretes_libres.py : bords ouverts (une seule face), par noeud et par ilot, apres soudure a 0,05 mm ; dit ou ils sont."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, sans_blender, construire as K
K.finitions()
for n in K.tous():
    V=[];F=[];I=[];k=0
    for l in n.lots: V.append(np.asarray(l["v"],float)); F+=[tuple(i+k for i in f) for f in l["f"]]; I+=[x.split("#")[0] for x in l["il"]]; k+=len(l["v"])
    V=np.vstack(V); r=np.unique(np.round(V/.05).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); E={}
    for f,i in zip(F,I):
        for a,b in zip(f,f[1:]+f[:1]):
            a,b=int(r[a]),int(r[b])
            if a!=b: E.setdefault((min(a,b),max(a,b)),[]).append(i)
    pos={}; 
    for i,x in enumerate(r): pos[int(x)]=V[i]
    L={}
    for (a,b),q in E.items():
        if len(q)==1: L.setdefault(q[0],[]).append((pos[a]+pos[b])/2)
    M=sum(1 for q in E.values() if len(q)>2)
    if L or M: print("%-22s multiples %d "%(n.nom,M)," ; ".join("%s %d (x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f)"%((c,len(p))+tuple(f(np.array(p)[:,i]) for i in range(3) for f in (np.min,np.max))) for c,p in sorted(L.items(),key=lambda x:-len(x[1]))))
