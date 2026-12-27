# meme probleme que rampe7, cibles prises dans le repere propre a N2PD (tout decale de -.10 en y) ; poids sur la forme du col ; comparaison de plusieurs reglages
import sys; sys.path.insert(0,".")
import numpy as np
from scipy.optimize import least_squares
import rampe7 as Q
from rampe7 import rot, inter, range_, ang, T, LB
A0=Q.A0
def res(q,sp=(.12,.08),marge=.95,mk=.96,ps=1.0,xl=(24.03,24.03,24.0,23.62),arcmax=23.98,det=False,sk=.25):
    P,S,K,I,b=Q.lire(q); S2,k,h2,L1,L2=range_(P,S,K,I,b); u=rot(T+P,P,-b)-P; A2=rot(A0,P,-b); n=np.array([-u[1],u[0]]); d=lambda X:(X-A2)@n; dI,dK=-d(I),-d(k)
    arc=max((rot(X,P,-b))[0] for X in np.array([(24.1,9.80),(24.6,9.70),(25.2,9.52),(26.0,9.15)])); xt=[A2[0]+(y-A2[1])*u[0]/u[1]+.492/abs(u[1]) for y in (6.5,0,-10,-12)]
    r={"P":(P-(22.60,8.98))/np.array(sp),"s":[(q[2]-6.32)/.10],"K":(K-(27.0,2.30))/np.array([sk,.10]),"I":(I-(22.05,-1.03))/np.array([sk,.10]),"SK":[(ang(S,K)+180-37.0)/1.2],"KI":[(ang(K,I)+180-33.8)/.8],"casse":[((ang(S,K)-ang(K,I))-3.2)/.8],"arc":[max(arc-arcmax,0)/.04],"tube x":[max(x-m,0)/.04 for x,m in zip(xt,xl)],"I/tube":[max(marge-dI,0)/.03],"K/tube":[max(mk-dK,0)/.03],"pli":[min(h2-.6,0)/.2],"b":[(b-62)/8.]}
    if det: return r,dict(P=P,S=S,K=K,I=I,b=b,S2=S2,K2=k,h2=h2,L1=L1,L2=L2,dI=dI,dK=dK,arc=arc,xt=np.array(xt),incl=np.degrees(np.arctan2(-u[0],-u[1])),angSK=ang(S,K)+180,angKI=ang(K,I)+180)
    return np.concatenate([np.atleast_1d(np.asarray(v,float)).ravel() for v in r.values()])
def resout(**kw):
    best=None
    for b in (54,60,66,72):
        for iy in (-1.0,-1.5): 
            r=least_squares(res,[22.6,9.0,6.32,27.0,2.3,22.05,iy,b],x_scale=[.1,.1,.2,.2,.2,.2,.2,3],max_nfev=4000,kwargs=kw)
            if best is None or r.cost<best.cost: best=r
    return best
if __name__=="__main__":
    for nom,kw in (("base",{}),("marge I .80",dict(marge=.80)),("col fige",dict(sp=(.10,.03))),("K I libres",dict(sk=.5)),("porte +.1",dict(xl=(24.13,)*3+(23.7,),arcmax=24.05))):
        r=resout(**kw); e,m=res(r.x,det=True,**kw); print("%-12s cout %.2f"%(nom,r.cost)," ".join("%s=%s"%(k,np.round(v,2).tolist()) for k,v in m.items()))
        print("     "," ".join("%s %s"%(n,np.round(np.atleast_1d(np.asarray(v,float)),1).tolist()) for n,v in e.items() if np.abs(np.asarray(v,float)).max()>.6))
