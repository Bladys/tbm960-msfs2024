# -*- coding: utf-8 -*-
"""cassures du contour par niveau de detail, ecart au contour de la planche ; residus sur les deux vues de la video avec mes cotes"""
import sys, re, math; sys.dont_write_bytecode=True
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/"
import numpy as np, importlib.util
def m(p,n):
    s=importlib.util.spec_from_file_location(n,p); x=importlib.util.module_from_spec(s); sys.path.insert(0,p.rsplit("/",1)[0]); s.loader.exec_module(x); sys.path.pop(0); return x
B=m(S+"base/cotes.py","cb"); N=m(S+"helice/src/cotes.py","cn")
def stations(f):
    t=open(f,encoding="utf-8").read(); i=t.index("STATIONS = ["); j=t.index("CORDE = "); d={}
    return i,j,t[i:j]
def st(f,C):
    i,j,t=stations(f); g=dict(C=C); exec(t,g); return g["STATIONS"]
for nom,C,f in (("base",B,S+"base/pieces_pale.py"),("nouveau",N,S+"helice/src/pieces_pale.py")):
    L=st(f,C); print(nom,[len(l) for l in L])
    for q,l in enumerate(L[:3]):
        Q=[np.vstack(C.section(r,40)) for r in l]
        for bord,g in (("BA",lambda P:P[0]),("BF",lambda P:(P[40]+P[-1])/2)):
            X=np.array([[*g(P),r] for P,r in zip(Q,l)]); d=np.diff(X,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; a=np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1)))
            k=[i for i in range(len(a)) if l[i+1]<40]; w=sorted(k,key=lambda i:-a[i])[:5]; print("  LOD%d %s cassures les plus fortes sous R 40 :"%(q,bord)," ".join("%.1f a R %.1f"%(a[i],l[i+1]) for i in w))
for r in (9,10,11,12,13,14,15,16,17,18,20,22.5): print("R%5.1f vrillage base %5.2f nouveau %5.2f  epaisseur %.3f %.3f"%(r,B.vrillage(r),N.vrillage(r),B.epaisseur(r),N.epaisseur(r)), " contour BA/BF ecart planche nouveau", np.round([np.vstack(N.section(r,80))[:,0].max()-N.bords(r)[0],np.vstack(N.section(r,80))[:,0].min()-N.bords(r)[1]],3), "base", np.round([np.vstack(B.section(r,80))[:,0].max()-B.bords(r)[0],np.vstack(B.section(r,80))[:,0].min()-B.bords(r)[1]],3))
