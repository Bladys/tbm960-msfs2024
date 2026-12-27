# -*- coding: utf-8 -*-
"""verifie chaque dalle et chaque loft du module : aretes ouvertes, volume negatif, croisement des contours"""
import sys, traceback, numpy as np
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, pieces_fus_escalier as P
def etat(p):
    V=np.array(p.v,float); K=[tuple(np.round(v,5)) for v in V]; ed={}; vol=0.
    for f in p.f:
        for i in range(len(f)): a,b=K[f[i]],K[f[(i+1)%len(f)]]; k=(a,b) if a<b else (b,a); ed[k]=ed.get(k,0)+1
        for i in range(1,len(f)-1): vol+=np.dot(V[f[0]],np.cross(V[f[i]],V[f[i+1]]))/6
    return sum(n==1 for n in ed.values()),sum(n>2 for n in ed.values()),vol
def garde(nom):
    g=getattr(P,nom)
    def f(*a,**k):
        r=g(*a,**k); o,m,v=etat(r)
        if o or m or v<=0:
            l=[q for q in traceback.extract_stack() if q.filename.endswith("pieces_fus_escalier.py")][-1]; print("!!",nom,"ligne",l.lineno,l.name,"ouvertes",o,"multiples",m,"volume %.4f"%v,"z",a[1:3] if nom=="dalle" else "")
        return r
    setattr(P,nom,f)
for n in ("dalle","loft","revolution","tube","tige","balaye"): garde(n)
P.pieces(); print("VERIF FINIE")
