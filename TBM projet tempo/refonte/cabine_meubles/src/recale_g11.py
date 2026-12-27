# -*- coding: utf-8 -*-
"""Recale la camera de la photo London (21) sur des reperes de la paroi droite deja verifies sur F-HAHF (02) et N960MR (06, 07), puis mesure la paroi gauche."""
import json, numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import RegularGridInterpolator as RG
T="H:/TBM 980/TBM 960/TBM projet tempo"; q0=json.load(open(T+"/cockpit_d/cabine/travail/g11_cam.json",encoding="utf-8")); q0=q0["p"] if "p" in q0 else q0; q0=np.array(q0,float)
m=json.load(open(T+"/refonte/cabine_meubles/images/proj/mur.json")); G={1:RG((m["Y"],m["A"]),np.array(m["g"]),bounds_error=False,fill_value=None),-1:RG((m["Y"],m["A"]),np.array(m["d"]),bounds_error=False,fill_value=None)}
def rot(r):
    t=np.linalg.norm(r); k=r/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return (np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K)@np.diag([-1,-1,1.0])
def pr(q,P):
    C=rot(q[3:6])@(np.array(P,float)-q[:3]); x,y=C[0]/C[2],C[1]/C[2]; r2=x*x+y*y; d=1+q[9]*r2+q[10]*r2*r2 if len(q)>10 else 1; return np.array([q[6]*x*d+q[7],q[6]*y*d+q[8]])
S=lambda c,a,y,e=0.0: (float(G[c]([[y,a]])[0])-c*e,y,a)
def inv(q,px,c,e=0.0):
    best=None
    for a0 in (-205,-192,-180):
        s=least_squares(lambda v: pr(q,S(c,v[0],v[1],e))-px,(a0,2.0)); best=s if best is None or s.cost<best.cost else best
    return best.x
kd=1800/570; kg=1800/520; pd=lambda u,v: np.array([150+u/kd,460+v/kd]); pg=lambda u,v: np.array([940+u/kg,460+v/kg])
print("avant : joint de tablette (attendu a -193,03)", inv(q0,pd(478,372),-1), " bord avant de la cavite (attendu -195,4)", inv(q0,pd(519,420),-1), inv(q0,pd(521,690),-1), inv(q0,pd(540,960),-1), "anneau")
# reperes : (pixel, cote, a, y ou None) : y inconnu -> seule la distance au plan compte
ligne=[(pd(478,372),-1,-193.03),(pd(519,420),-1,-195.43),(pd(521,690),-1,-195.43),(pd(538,950),-1,-195.43)]
haut=[(pd(150,515),-1),(pd(300,452),-1),(pd(400,410),-1)]          # bas du chant de la tablette a droite : y_haut
dy=np.array([.25,.25,.25,.012,.012,.012,.01*q0[6]])
def yh(a): return a
def F(d):
    q=q0.copy(); q[:3]+=d[:3]; q[3:6]+=d[3:6]; q[6]+=d[6]; r=[]
    for px,c,a in ligne: v=inv(q,px,c); r.append((v[0]-a)/.15)
    return np.r_[r,d/dy]
s=least_squares(F,np.zeros(7),diff_step=1e-3); q=q0.copy(); q[:3]+=s.x[:3]; q[3:6]+=s.x[3:6]; q[6]+=s.x[6]; print("correction",np.round(s.x,4)); print("apres :",[np.round(inv(q,px,c),2) for px,c,a in ligne])
json.dump(q.tolist(),open(T+"/refonte/cabine_meubles/images/proj/g11_recale.json","w"))
print("--- paroi gauche, avant -> apres recalage")
for n,(u,v) in dict(volet_haut_ar=(768,440),volet_bas_ar=(762,603),volet_bas_av=(1016,688),volet_haut_av=(1020,515),niche_haut_ar=(828,428),niche_haut_av=(1020,470),joint_haut=(686,398),joint_couture=(690,695),joint_bas=(712,1050),couture_a=(830,775),couture_b=(1060,870),couture_c=(1270,945),couture_d=(1440,1045),accoudoir_pointe=(945,868),fumer=(1370,670),garniture=(858,330)).items():
    a,b=inv(q0,pg(u,v),1),inv(q,pg(u,v),1); print("%-18s a %8.2f y %6.2f   ->   a %8.2f y %6.2f"%(n,*a,*b))
