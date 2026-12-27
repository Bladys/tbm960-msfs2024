# Calage d'une camera sur des points connus du fuselage (repere : x = bras, y = gauche +, z = hauteur au-dessus du ventre)
import numpy as np
from scipy.optimize import least_squares
zs=np.array([0,.03,.095,.19,.38,.60,.81,1.0,1.20,1.33,1.427,1.50,1.56,1.60,1.62])
hw=np.array([0,.25,.455,.55,.62,.65,.661,.65,.62,.59,.535,.46,.36,.22,0])
def H(z): return float(np.interp(z,zs,hw))
def rot(v):
    t=np.linalg.norm(v)
    if t<1e-12: return np.eye(3)
    k=v/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def base(pos,cible):
    f=np.array(cible,float)-np.array(pos,float); f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1.]); 
    # repere (bras vers l'arriere, gauche +, haut) : direct si x arriere, y droite... on verifie le signe avec les residus
    r/=np.linalg.norm(r); u=np.cross(r,f); return np.vstack([r,-u,f])
class Cam:
    def __init__(s,W,Hh,miroir=1): s.cx,s.cy=W/2,Hh/2; s.m=miroir
    def set(s,p,B0): s.f=np.exp(p[0]); s.C=np.array(p[1:4]); s.R=rot(np.array(p[4:7]))@B0
    def proj(s,P):
        q=s.R@(np.array(P,float)-s.C); return np.array([s.cx+s.m*s.f*q[0]/q[2], s.cy+s.f*q[1]/q[2]])
def fit(pts,W,Hh,pos0,cible0,f0,miroir=1,poids=None,fixf=None):
    B0=base(pos0,cible0); c=Cam(W,Hh,miroir)
    P3=[p[1] for p in pts]; P2=np.array([p[2] for p in pts],float); w=np.array([p[3] if len(p)>3 else 1. for p in pts])
    def res(p):
        q=np.array(p); 
        if fixf: q[0]=np.log(fixf)
        c.set(q,B0); return ((np.array([c.proj(a) for a in P3])-P2)*w[:,None]).ravel()
    p0=[np.log(f0),*pos0,0,0,0]
    s=least_squares(res,p0,loss="soft_l1",f_scale=3.0,max_nfev=4000)
    q=s.x; 
    if fixf: q[0]=np.log(fixf)
    c.set(q,B0); r=(np.array([c.proj(a) for a in P3])-P2)
    return c,r,s
