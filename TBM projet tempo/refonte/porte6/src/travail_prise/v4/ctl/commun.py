import sys,pickle; T="H:/TBM 980/TBM 960/TBM projet tempo/"; W_=T+"refonte/porte6/"; C=W_+"src/travail_prise/v4/ctl/"; sys.dont_write_bytecode=True; sys.path.insert(0,W_+"src")
import numpy as np, peau as K
IN=25.4
c0=K.C("vitre_porte")
def u(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-30)
def repere(x):
    """point du bord de la face cabine, tangente, vers la glace, vers la cabine"""
    q=c0.a(np.array([x],float)); P=K.point(q)[0]; M=K.normale(q)[0]
    t=u(K.point(c0.a(np.array([x+1.0])))[0]-K.point(c0.a(np.array([x-1.0])))[0])
    Wd=u(np.cross(M,t)); n=c0.normale(np.array([x],float))[0]
    Si=u(K.point(q-n[None]*.3)[0]-P)
    if Wd@Si<0: Wd=-Wd
    M=u(M-(M@t)*t)
    return P,t,Wd,M
def coupe(V,F,x,boite=(-30,80,-15,80)):
    """segments (n,2,2) en mm (w vers la glace, z sous la face cabine) de la coupe du maillage a la station x"""
    P,t,Wd,M=repere(x)
    d=(V-P)@t; s=d[F]; g=(s.min(1)<0)&(s.max(1)>=0)
    seg=[]; idx=[]
    for i in np.flatnonzero(g):
        pts=[]
        for a,b in ((0,1),(1,2),(2,0)):
            i0,i1=F[i,a],F[i,b]
            if (d[i0]<0)!=(d[i1]<0): k=d[i0]/(d[i0]-d[i1]); p=V[i0]+k*(V[i1]-V[i0]); pts.append(p)
        if len(pts)==2:
            q=[(((p-P)@Wd)*IN,-((p-P)@M)*IN) for p in pts]
            if any(boite[0]<a<boite[1] and boite[2]<b<boite[3] for a,b in q): seg.append(q); idx.append(i)
    return np.array(seg).reshape(-1,2,2),np.array(idx,int)
