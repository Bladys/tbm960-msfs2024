# -*- coding: utf-8 -*-
"""inscriptions de l'ancien avion encore visibles des places de l'equipage : ou, et devant quoi"""
import os,sys; ICI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); sys.path[:0]=[ICI+"/../outils",ICI+"/../../socle"]
import numpy as np, croquis as C
A=C.charge(["FUSELAGE"],set()); B=C.charge(["COCKPIT"],set()); E=[a for a in A if "ETIQ" in a[1]]; k=len(E); print([(a[0],a[1],len(a[2])) for a in E]); R=[a for a in A if "ETIQ" not in a[1]]; n=360
for no,o in {"pilote":(12.6,22.3,-142.5),"copilote":(-12.6,22.3,-142.5)}.items():
    for ax,d in {"gauche":(1,.001,0),"droite":(-1,.001,0),"arriere":(0,0,-1)}.items():
        o=np.array(o,float); Q,Z,(dr,h,a,f)=C.tire(E+R+B,o,o+np.array(d,float),1.0,n,n,None); y,x=np.nonzero((Q>=0)&(Q<k)); z=Z[y,x]; X=o+z[:,None]*(a+((x+.5-n/2)/f)[:,None]*dr+((n/2-y-.5)/f)[:,None]*h)
        if not len(X): continue
        c=np.round(X/3).astype(int); u,inv=np.unique(c,axis=0,return_inverse=True); inv=inv.reshape(-1); print(no,ax,[(int((inv==j).sum()),X[inv==j].mean(0).round(1).tolist(),E[Q[y,x][inv==j][0]][0]) for j in range(len(u))])
