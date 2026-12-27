# -*- coding: utf-8 -*-
"""limite_hab.py : profondeur que l'habillage de la porte ne doit pas depasser pour rester derriere ma casquette, place par place (abscisse s de leur contour)."""
import sys; sys.dont_write_bytecode=True
import numpy as np
from croise import coque, par_noeud
from coupe_porte import coupe
z=np.load("levre_porte.npz"); P,H,w,s=z["P"],z["prof"],z["w"],z["s"]; w=w/np.linalg.norm(w,axis=1)[:,None]
from noyau import *
N=norm_peau(*sad(P)[:,:2].T)
A=coque(); C=np.concatenate([t for k,t in A.items() if k[0]=="COQ_CASQUETTE"])
v=np.load("voisins.npz"); V=par_noeud(v["planche_cotes|v"],v["planche_cotes|t"],v["planche_cotes|n"])
Vt=np.concatenate(list(V.values()))
E=np.arange(-.9,1.21,.3)
print("s      y      a     | casquette : d limite (cote peau) aux e "+" ".join("%5.1f"%e for e in E)+" | crete habillage actuelle (e,d) | planche_cotes d max")
for i in range(0,1600):
    if abs((s[i]*1.0)%1.0-.5)>.04 or not (86<s[i]%120.26+ (120.26 if s[i]<12 else 0)<108): continue
    t=np.roll(P,-3,0)[i]-np.roll(P,3,0)[i]; t/=np.linalg.norm(t); r=[]
    for T in (C,Vt):
        q=T[(np.abs(T-P[i]).max(2).min(1)<8)]; S=coupe(q,P[i],t) if len(q) else np.zeros((0,2,3)); lim=np.full(len(E),np.nan)
        if len(S):
            G=np.stack([(S-P[i])@w[i],(S-P[i])@N[i]],-1)
            for a,b in G:
                if abs(b[0]-a[0])<1e-9: continue
                k=(E-a[0])/(b[0]-a[0]); m=(k>=0)&(k<=1); d=a[1]+k*(b[1]-a[1]); d=np.where(m&(d>-6),d,np.nan); lim=np.fmax(lim,d)
        r.append(lim)
    j=H[i,:10,1].argmin(); print("%.1f %6.2f %7.2f | %s | (%.2f %.2f) | %s"%(s[i],P[i,1],P[i,2]," ".join("%5.2f"%x if x==x else "  .  " for x in r[0]),H[i,j,0],H[i,j,1]," ".join("%5.2f"%x if x==x else "  .  " for x in r[1])))
