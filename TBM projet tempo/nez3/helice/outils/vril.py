# -*- coding: utf-8 -*-
"""Ajuste pose + vrillage du pied et du bout sur les silhouettes (sections epaisses)."""
from cote import *
from obs import *
OBS=dict(oeemh=(OE,1500,50.0),n960dh=(DH,1500,50.0),fhahf651=(HF6,1500,50.0),fhahf554=(HF5,1500,50.0),n330kt=(KT,3000,None),n961pg=(PG,3000,None))
RS=np.concatenate([np.arange(8.0,44.6,.75),np.linspace(44.7,K.R_POINTE,6)])
SEC=[]
for r in RS:
    ex,inn=K.section(r,16); SEC.append(np.vstack([ex,inn]))
SEC=np.array(SEC)                      # (nr, m, 2)
NOEUDS=np.array([10.,14.,18.,24.,30.,38.,45.5])
def vue(k):
    O,n,demi=OBS[k]
    if demi: C,V=vue_zoom(k,n,demi)
    else: C,V=vue_photo(k,n)
    return O,C,V
def silh2(p,V,k,tw,ep=1.0):
    """courbes de silhouette (cote attaque, cote fuite) de la pale k ; tw = degres ajoutes aux noeuds"""
    a=np.radians(np.interp(RS,NOEUDS,tw)); c,s=np.cos(a)[:,None],np.sin(a)[:,None]; x=SEC[...,0]; y=SEC[...,1]*ep
    L=np.stack([x*c-y*s,x*s+y*c,np.repeat(RS[:,None],x.shape[1],1)],-1); Q=vproj(V,pose_pts(pale(p[0]+72*k,p[1],L.reshape(-1,3)),p)).reshape(*x.shape,2)
    m=Q.mean(1); t=np.gradient(m,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); h=((Q-m[:,None])*n[:,None]).sum(2)
    # cote attaque = cote du premier point (bord d'attaque) pour la moitie externe
    le=h[:,0]; sg=np.sign(np.median(le[RS>20])); A=h*sg; i=np.arange(len(RS)); return Q[i,A.argmax(1)],Q[i,A.argmin(1)]
def resid(p,V,O,tw,ep=1.0):
    E=[]
    for k,c,pts in O:
        A,F=silh2(p,V,k,tw,ep); L=A if c=='A' else F if c=='F' else np.vstack([A[-1:],F[-1:]]); E.append(dist(np.asarray(pts,float),L)[0])
    return E
def ajuste(k,libre_tw,ep=1.0,b0=86.1,sig=None,bfixe=False,prior=2.0):
    O,C,V=vue(k); p0=np.array(POSE[k],float); p0[1]=b0; f=np.array(libre_tw,bool)
    lib=np.array([1,not bfixe,1,1,1,1,1],bool); s=np.array([1e3,1e3,5,5,1,1,1.])
    def dec(v):
        p=p0.copy(); p[lib]=v[:lib.sum()]; tw=np.zeros(len(NOEUDS)); tw[f]=v[lib.sum():]; return p,tw
    def fun(v):
        p,tw=dec(v); return np.r_[np.concatenate(resid(p,V,O,tw,ep)),((p-p0)/s)[lib]*2,(tw[f]/20)*prior]
    r=least_squares(fun,np.r_[p0[lib],np.zeros(f.sum())],loss='soft_l1',f_scale=3,x_scale=np.r_[np.array([1,2,1,1,.3,.3,.3])[lib],np.ones(f.sum())*3]); p,tw=dec(r.x); J=r.jac; cov=np.sqrt(np.diag(np.linalg.inv(J.T@J))*max(1,2*r.cost/max(1,len(r.fun)-len(r.x))))
    E=resid(p,V,O,tw,ep); return p,tw,cov,E,O,V
def rms(E): e=np.concatenate(E); return float(np.sqrt((e**2).mean())),float(np.median(np.abs(e)))
