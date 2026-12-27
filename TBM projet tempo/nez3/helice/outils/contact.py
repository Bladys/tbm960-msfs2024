# -*- coding: utf-8 -*-
"""jeu entre les contrepoids (pale 1) et le moyeu selon le pas ; maillage LOD0 livre"""
from maille import *
import collections
from scipy.spatial import cKDTree, Delaunay
S1=OS==iL; idx=np.where(S1)[0]; key={}; w=np.empty(len(P),int)
for i,p in enumerate(np.round(P,3)): w[i]=key.setdefault(tuple(p),len(key))
par=list(range(len(key)))
def f(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for t in F:
    a,b,c=(f(w[k]) for k in t); par[b]=a; par[f(c)]=a
comp=np.array([f(a) for a in w])
