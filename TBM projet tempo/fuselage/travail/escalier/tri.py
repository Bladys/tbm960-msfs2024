# -*- coding: utf-8 -*-
"""triangulation : un meme point (ou une meme droite parallele a w) vu sur plusieurs photos -> (u, v, w) dans le repere local"""
import numpy as np, profil2 as Q
def point(*obs):
    A=np.zeros((3,3)); b=np.zeros(3)
    for v,p in obs: o,d=Q.rayon(v,p); d=d/np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@o
    X=np.linalg.solve(A,b); r=[np.linalg.norm(np.cross(X-Q.rayon(v,p)[0], Q.rayon(v,p)[1]/np.linalg.norm(Q.rayon(v,p)[1]))) for v,p in obs]
    return np.array([X[0],X[1],-X[2]]), np.round(r,2)
def droite(*obs):
    """droite parallele a w : intersection des plans (rayon, w) dans le plan (u, v)"""
    N=[];c=[]
    for v,p in obs: o,d=Q.rayon(v,p); n=np.array([-d[1],d[0]]); n/=np.linalg.norm(n); N.append(n); c.append(n@o[:2])
    x,*_=np.linalg.lstsq(np.array(N),np.array(c),rcond=None); return x
if __name__=="__main__":
    h=lambda x,y:(651+x/1.0625, 3720+y/1.0625)
    print("trou 2 n2+ho", point(("n2",h(753,1017)),("ho",(552.5,549))))
    print("trou 1 n2 ; plan ?")
    for nm,a,b in (("bas",("n2",(1300,4779)),("ho",(570,602))),("haut",("n2",(1300,4600)),("ho",(570,504)))): print(nm, np.round(droite(a,b),2))
    L=[("n2",(949,4717)),("n2",(1590,4843)),("n2",(1003,4540))]
