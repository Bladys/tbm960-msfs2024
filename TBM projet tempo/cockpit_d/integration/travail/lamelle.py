# -*- coding: utf-8 -*-
"""la lamelle noire du montant gauche : quel morceau, quels triangles, de combien devant"""
import os,sys; ICI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); sys.path[:0]=[ICI+"/../outils",ICI+"/../../socle"]
import numpy as np, croquis as C
A=C.charge(["FUSELAGE"],set()); B=C.charge(["COCKPIT"],set()); A=[a for a in A if a[0] in("FUSELAGE_MESH","PORTE_PILOTE_MESH")]; k=len(A)
o=np.array((12.6,22.3,-142.5)); 
for but in ((19.2,24.6,-129.4),(-19.2,24.6,-129.4)):
    W,H=800,600; Q,Z,(dr,h,a,f)=C.tire(A+B,o,but,.17,W,H,None); _,Zn,_=C.tire(B,o,but,.17,W,H,None)
    for q in np.unique(Q[(Q>=0)&(Q<k)]):
        y,x=np.nonzero(Q==q); z=Z[y,x]; X=o+z[:,None]*(a+((x+.5-W/2)/f)[:,None]*dr+((H/2-y-.5)/f)[:,None]*h); e=(Zn[y,x]-z)*25.4
        c=np.round(X/1.5).astype(int); u,inv=np.unique(c,axis=0,return_inverse=True); inv=inv.reshape(-1)
        for j in np.argsort(-np.bincount(inv))[:6]: m=inv==j; print(A[q][0],A[q][1],"pixels",m.sum(),"autour de l'image",int(x[m].mean()),int(y[m].mean()),"point",X[m].mean(0).round(2).tolist(),"devant de %.1f a %.1f mm"%(e[m].min(),min(e[m].max(),9999)))
