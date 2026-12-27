import sys; sys.path.insert(0,".")
import numpy as np
from rangee3 import Rm, proj, ray
def plan(q,p,a0=-197.06,psi=3.64,x0=24.2,z=0.):
    o,d=ray(q,p); c,s=np.cos(np.radians(psi)),np.sin(np.radians(psi)); n=np.array([-s,0,c]); P0=np.array([x0,0,a0])-n*z; l=((P0-o)@n)/(d@n); X=o+l*d; return np.array([x0+(X-P0)@np.array([c,0,s]),X[1]])
import os
for f in ("cam_rangee.npy","cam_rangee_a.npy","cam_rA_tout.npy","cam_rA_trou.npy","cam_rB_tout.npy","cam_rB_trou.npy","cam_rangee_b.npy"):
    q=np.load(f); A="_b" not in f and "rB" not in f; print("%-18s cam %s"%(f,np.round(q[:3],0)))
    P=dict(haut=(22,220),bas=(158,740),pointe=(158,745)) if A else dict(haut=(205,970),bas=(313,1336))
    for z in (0,-.3) if A else (0,):
        T=[plan(q,P[k],z=0) for k in ("haut","bas")]; u=(T[1]-T[0])/np.linalg.norm(T[1]-T[0]); n=np.array([-u[1],u[0]]); inc=np.degrees(np.arctan2(-u[0],-u[1])); print("   tube haut %s bas %s inclinaison %.1f"%(np.round(T[0],2),np.round(T[1],2),inc),end="")
        if A:
            for nom,p in (("K'",(125,250)),("I",(117,455)),("bielle bas",(92,378)),("bielle haut",(114,275)),("barre haut",(126,280)),("barre bas",(118,440))): X=plan(q,p,z=z); print("  %s %s (tube %.2f)"%(nom,np.round(X,2),(X-T[0])@n),end="")
        print()
