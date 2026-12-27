import json, numpy as np
from faisceau_b import *
from scipy.optimize import brentq
v = np.load("faisceau_b.npy"); P, i = unpack(v); ca = cam(v[i:i+7], CA); R=np.asarray(ca.R); t=np.asarray(ca.t); f=float(ca.f); c=np.asarray(ca.c,float)
O=-R.T@t
def proj(p): q=R@np.asarray(p,float)+t; return np.array([q[0]/q[2]*f+c[0], q[1]/q[2]*f+c[1]]) if q[2]>0 else np.array([-q[0]/-q[2]*f+c[0], -q[1]/-q[2]*f+c[1]])
def peau(px):
    d=R.T@np.array([(px[0]-c[0])/f,(px[1]-c[1])/f,1.0]); g=lambda k:(lambda p:p[1]-yp(abs(p[0]),p[2]))(O+k*d)
    K=np.linspace(5,400,4000); G=[g(k) for k in K]
    for a,b,ga,gb in zip(K[:-1],K[1:],G[:-1],G[1:]):
        if ga*gb<0 and -90<(O+a*d)[2]<-20: return O+brentq(g,a,b)*d
if __name__=="__main__":
    print("camera",O.round(1),"f",round(f),"c",c)
    joint=[(0,53.5),(100,56),(200,57),(300,54),(400,49),(500,44),(572,42.7),(672,31),(772,19.3),(872,5.3)]
    for p in joint:
        q=peau(p); print("joint photo",p,"->",q.round(2),"s",round(-3.85-q[2],2))
    for n,p in (("vis av droite",(12,32)),("vis ar droite",(28,72)),("vis ar gauche",(895,23)),("bord av ouverture g",(945,232)),("bord av centre",(500,268)),("bord av d",(75,262))):
        q=peau(p); print(n,p,"->",q.round(2),"s",round(-3.85-q[2],2))
