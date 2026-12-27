# solution de compromis : sortie = N2PD (profondeurs choisies), rangee = place laissee par la porte ; tube libre de bouger de quelques centiemes
import sys; sys.path.insert(0,".")
import numpy as np
from scipy.optimize import least_squares
from rampe7 import rot, inter, ang
LB=19.75
def lire(q): P,s,K,I,b,da,dt=q[:2],q[2],q[3:5],q[5:7],q[7],q[8],q[9]; p=np.radians(34.1+dt); T=np.array([np.cos(p),-np.sin(p)]); n=np.array([-T[1],T[0]]); A0=np.array([25.65,8.75])+da*n; return P,A0+s*T,K,I,b,A0,T
def etat(q,L=None):
    P,S,K,I,b,A0,T=lire(q); L1,L2=np.hypot(*(K-S)),np.hypot(*(I-K)); S2=rot(S,P,-b); a,c,h2=inter(S2,L1,I,L2); k=a if a[0]<c[0] else c; A2=rot(A0,P,-b); u=rot(A0+T,P,-b)-A2; n=np.array([-u[1],u[0]]); d=lambda X:(X-A2)@n
    arc=max((rot(X,P,-b))[0] for X in np.array([(24.1,9.80),(24.6,9.70),(25.2,9.52),(26.0,9.15)])); xt=np.array([A2[0]+(y-A2[1])*u[0]/u[1]+.492/abs(u[1]) for y in (6.5,0,-10,-12)])
    return dict(P=P,S=S,K=K,I=I,b=b,A0=A0,S2=S2,K2=k,h2=h2,L1=L1,L2=L2,dI=-d(I),dK=-d(k),arc=arc,xt=xt,incl=np.degrees(np.arctan2(-u[0],-u[1])),SK=ang(S,K)+180,KI=ang(K,I)+180)
def res(q,sp=(.10,.08),marge=.91,mk=.95,xl=(24.12,24.10,24.0,23.65),arcmax=24.12,sk=.2,kt=(27.15,2.30),it=(22.23,-1.03),pt=(22.61,9.0)):
    e=etat(q); return np.r_[(e["P"]-pt)/np.array(sp),(q[2]-6.33)/.06,(e["K"]-kt)/np.array([sk,.10]),(e["I"]-it)/np.array([sk,.10]),(e["SK"]-e["KI"]-3.2)/1.0,max(e["arc"]-arcmax,0)/.03,np.maximum(e["xt"]-xl,0)/.03,max(marge-e["dI"],0)/.02,max(mk-e["dK"],0)/.02,min(e["h2"]-.6,0)/.2,(e["b"]-64)/8.,q[8]/.04,q[9]/.35]
def resout(**kw):
    best=None
    for b in (56,62,68,74):
        for iy in (-1.0,-1.5):
            r=least_squares(res,[22.6,9.0,6.32,27.0,2.3,22.05,iy,b,0,0],x_scale=[.1,.1,.2,.2,.2,.2,.2,3,.05,.3],max_nfev=4000,kwargs=kw)
            if best is None or r.cost<best.cost: best=r
    return best
if __name__=="__main__":
    for nom,kw in (("base",{}),("K I serres",dict(sk=.12)),("P serre",dict(sp=(.06,.05))),("porte +.1",dict(xl=(24.22,24.2,24.1,23.75),arcmax=24.22))):
        r=resout(**kw); e=etat(r.x); print("%-11s cout %.2f da %.3f dt %.2f"%(nom,r.cost,r.x[8],r.x[9])," ".join("%s=%s"%(k,np.round(v,2).tolist()) for k,v in e.items())); np.save("rampe10_%s.npy"%nom.split()[0],r.x)
