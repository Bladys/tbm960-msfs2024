# -*- coding: utf-8 -*-
"""orientation de l'axe du cone et du bord avant du capot d'apres leurs bords seuls (sans les pales)"""
from arete import *
from scipy.optimize import least_squares
def ip(P): P=np.array(P,float); return lambda y: np.interp(y,P[:,1],P[:,0])
def cercle(V,p,R,n=721):
    """p = a0, rx, ry, tx, ty"""
    t=np.linspace(0,2*np.pi,n); X=np.stack([R*np.cos(t),R*np.sin(t),0*t],1); Rm=rotv(p[1],p[2]); Y=X@Rm.T+[p[3],p[4],p[0]]; c=np.array([p[3],p[4],p[0]]); N=(Y-c); vis=((V['o']-Y)*N).sum(1)>0; q=vproj(V,Y); return q,vis
def ecart(V,p,R,P):
    q,vis=cercle(V,p,R); q=q[vis]; o=np.argsort(q[:,1]); return np.interp(P[:,1],q[o,1],q[o,0])-P[:,0]
def ajuste(V,P,R,p0=(-4,0,0,0,0),sig=(1e3,3,1e3,1,.5),f=1.0):
    p0=np.array(p0,float); s=np.array(sig,float); fun=lambda p: np.r_[ecart(V,p,R,P),(p-p0)/s*1.0]; r=least_squares(fun,p0,loss='soft_l1',f_scale=f); J=r.jac; n=len(P); res=ecart(V,r.x,R,P); cov=np.sqrt(np.diag(np.linalg.inv(J.T@J))*max(1,(res**2).mean())); return r.x,cov,res
