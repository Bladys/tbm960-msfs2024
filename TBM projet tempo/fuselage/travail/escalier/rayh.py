# -*- coding: utf-8 -*-
"""rayons en H : n2 (N2PD, camera recalee sur la baie : cam_n2*.npy) et vues calees ; triangulation"""
import numpy as np, profil2 as Q, calage as C
c2=np.load("cam_n2_8_4.npy")[:8]
def camera(n): global c2; c2=np.load(n)[:8]
def ray(v,p):
    if v=="n2":
        c=c2; R=C.rx("z",c[5])@C.rx("x",c[4])@C.rx("y",c[3]); x,y=(p[0]-1920)/c[6],(p[1]-2880)/c[6]; X,Y=x,y
        for _ in range(8): g=1+c[7]*(X*X+Y*Y); X,Y=x/g,y/g
        d=np.array([X,Y,1.])@R; return c[:3],d/np.linalg.norm(d)
    q=C.PH["vues"][v]; K=C.PH["cameras"][q["photo"]]; k=1200/q["w"]; X=np.array([(p[0]/k+q["x0"]-K["w"]/2)/K["f"],(p[1]/k+q["y0"]-K["h"]/2)/K["f"],1.])@np.array(K["R"]); return np.array(K["pos"]),X/np.linalg.norm(X)
def tri(*obs,poids=None):
    A=np.zeros((3,3)); b=np.zeros(3); poids=poids or [1]*len(obs)
    for (v,p),w in zip(obs,poids): O,d=ray(v,p); M=(np.eye(3)-np.outer(d,d))*w; A+=M; b+=M@O
    X=np.linalg.solve(A,b); return X,[round(float(np.linalg.norm(np.cross(X-ray(v,p)[0],ray(v,p)[1]))),2) for v,p in obs]
def plan(v,p,n,c):
    """intersection avec le plan n.X = c"""
    O,d=ray(v,p); n=np.asarray(n,float); return O+d*(c-n@O)/(n@d)
