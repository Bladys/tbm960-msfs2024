# camera avec distorsion radiale k1 et, au besoin, decentrement
import numpy as np
from scipy.optimize import least_squares
from camera import rot, base
class Cam2:
    def __init__(s,W,Hh,m): s.W,s.H,s.m=W,Hh,m; s.k=0.; s.cx,s.cy=W/2,Hh/2
    def set(s,p,B0):
        s.f=np.exp(p[0]); s.C=np.array(p[1:4]); s.R=rot(np.array(p[4:7]))@B0; s.k=p[7]; s.cx=s.W/2+p[8]*100; s.cy=s.H/2+p[9]*100
    def proj(s,P):
        q=s.R@(np.array(P,float)-s.C); x,y=q[0]/q[2],q[1]/q[2]; g=1+s.k*(x*x+y*y); return np.array([s.cx+s.m*s.f*x*g,s.cy+s.f*y*g])
def ajuste(pts,W,Hh,pos0,cible0,f0,m,pk=.15,pc=.5,extra=None):
    B0=base(pos0,cible0); c=Cam2(W,Hh,m)
    P3=[p[1] for p in pts]; P2=np.array([p[2] for p in pts],float); w=np.array([p[3] if len(p)>3 else 1. for p in pts])
    def res(p):
        c.set(p,B0); r=list(((np.array([c.proj(a) for a in P3])-P2)*w[:,None]).ravel()); r+=[p[7]/pk,p[8]/pc,p[9]/pc]
        if extra: r+=list(extra(c))
        return np.array(r)
    s=least_squares(res,[np.log(f0),*pos0,0,0,0,0,0,0],loss="soft_l1",f_scale=3.,max_nfev=5000)
    c.set(s.x,B0); return c,np.array([c.proj(a) for a in P3])-P2,s
