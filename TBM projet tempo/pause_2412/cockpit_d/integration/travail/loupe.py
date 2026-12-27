# -*- coding: utf-8 -*-
"""loupe.py <sortie.jpg> <oeil x,y,a> <but x,y,a> <champ> <pixel x,y sur LxH> <LxH> <champ de la loupe> [oeil2 x,y,a]  : agrandit un endroit d'une image deja faite, et dit quelles pieces on y voit, a quelle place"""
import os,sys; ICI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); sys.path[:0]=[ICI+"/../outils",ICI+"/../../socle"]
import numpy as np, croquis as C
L=C.charge(["FUSELAGE","COCKPIT"],set()); v3=lambda s: np.array([float(x) for x in s.split(",")])
def une(so,o,b,ch,px,t,loupe,o2=None):
    W,H=map(int,t.split("x")); a=b-o; a/=np.linalg.norm(a); d=np.cross(a,[0,1.,0]); d/=np.linalg.norm(d); h=np.cross(d,a); f=H/2/ch; r=a+(px[0]-W/2)/f*d+(H/2-px[1])/f*h; Q,Z,_=C.tire(L,o,o+r,loupe/3,60,60,None); z=np.median(Z[25:35,25:35]); P=o+r/np.linalg.norm(r)*z; print(so,"point vise",P.round(2).tolist())
    e=o if o2 is None else o2; w,k=900,640; Q,Z,(d,h,a,f)=C.tire(L,e,P,loupe,w,k,so)
    for q,c in sorted(zip(*np.unique(Q,return_counts=True)),key=lambda x:-x[1])[:12]:
        if q<0: continue
        y,x=np.nonzero(Q==q); z=Z[y,x]; X=e+z[:,None]*(a+((x+.5-w/2)/f)[:,None]*d+((k/2-y-.5)/f)[:,None]*h); print("  %5.2f %% (%3d,%3d) %s [%s] %s..%s"%(100*c/w/k,np.median(x),np.median(y),L[q][0],L[q][1],X.min(0).round(1).tolist(),X.max(0).round(1).tolist()))
A=sys.argv[1:]; une(A[0],v3(A[1]),v3(A[2]),float(A[3]),v3(A[4]),A[5],float(A[6]),v3(A[7]) if len(A)>7 else None)
