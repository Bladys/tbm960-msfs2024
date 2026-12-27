# -*- coding: utf-8 -*-
"""Cale la photo beige du guide 2025 (01d) dans le repere H, puis mesure l'assise."""
import json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
S0=np.array([[-1.,0,0],[0,-1,0],[0,0,1]])   # x image a droite = -x H ; y image vers le bas ; z = a
def proj(c,P):
    P=np.atleast_2d(np.asarray(P,float)); M=R.from_rotvec(c[3:6]).as_matrix()@S0; Q=(P-c[:3])@M.T; X,Y=Q[:,0]/Q[:,2],Q[:,1]/Q[:,2]; r2=X*X+Y*Y; g=1+c[9]*r2
    return np.stack([c[7]+c[6]*X*g,c[8]+c[6]*Y*g],1)
def rayon(c,uv):
    uv=np.atleast_2d(np.asarray(uv,float)); X=(uv[:,0]-c[7])/c[6]; Y=(uv[:,1]-c[8])/c[6]; x,y=X.copy(),Y.copy()
    for _ in range(25): r2=x*x+y*y; g=1+c[9]*r2; x,y=X/g,Y/g
    M=R.from_rotvec(c[3:6]).as_matrix()@S0; d=np.stack([x,y,np.ones(len(x))],1)@M; return d/np.linalg.norm(d,axis=1)[:,None]
def plan(c,uv,p0,n):
    d=rayon(c,uv); p0=np.asarray(p0,float); n=np.asarray(n,float); k=((p0-c[:3])@n)/(d@n); return c[:3]+d*k[:,None]
t=np.radians(6.2)
def gdu(x,y,a): 
    hw,hh=6.333,4.321; return [(x+hw,y+hh*np.cos(t),a+hh*np.sin(t)),(x-hw,y+hh*np.cos(t),a+hh*np.sin(t)),(x+hw,y-hh*np.cos(t),a-hh*np.sin(t)),(x-hw,y-hh*np.cos(t),a-hh*np.sin(t))]
P=[];U=[];W=[]
def add(p,u,w=1.): P.append(p);U.append(u);W.append(w)
g1=gdu(12.82,13.55,-113.17);g2=gdu(0,13.53,-113.18);g3=gdu(-12.81,13.53,-113.18)
for p,u in zip(g1,[(456,479),(656.5,479),(460,612.5),(656,612.5)]): add(p,u)
for p,u in zip(g2,[(660.5,479),(864,479),(660.5,612.5),(863,613.5)]): add(p,u)
add(g3[0],(866.5,478));add(g3[1],(1069,478));add(g3[3],(1066.5,611.5))
add((-0.01,22.66,-119.3),(762.5,396.5)); add((14.28,18.8,-114.03),(521,463)); add((13.08,18.8,-114.03),(541,463)); add((10.54,19.35,-113.97),(585.5,452.5)); add((0.93,6.85,-114.57),(744.5,655.5))
add((0.04,-2.77,-123.85),(765,891.5),.5); add((10.04,30.09,-133.75),(421.5,126.5),.7); add((8.85,30.37,-133.45),(461.5,122.5),.7); add((-3.41,30.92,-132.21),(869,120.5),.7); add((-5.66,30.75,-132.59),(942.5,121.5),.7)
P=np.array(P,float);U=np.array(U,float);W=np.array(W)
def res(v): return np.r_[((proj(v,P)-U)*W[:,None]).ravel(), (v[7]-761)/60,(v[8]-552)/80, v[9]/.05]
best=None
for f0 in (700,1000,1400):
  for a0 in (-165,-180,-195):
    v0=np.array([0,16,a0,.02,0,0,f0,761,552,0.]); s=least_squares(res,v0,x_scale=[1,1,1,.01,.01,.01,30,30,30,.02],max_nfev=400,loss="soft_l1")
    if best is None or s.cost<best.cost: best=s
c=best.x; e=proj(c,P)-U
if __name__=="__main__":
    print("cam",c.round(3).tolist()); print("rms px",np.sqrt((e**2).sum(1).mean()).round(2)); print(np.c_[P.round(1),U,e.round(1)])
    json.dump(c.tolist(),open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/mesures/cam01d.json","w"))
