# -*- coding: utf-8 -*-
"""camera N2PD directement dans H : points de l'escalier (poses moyennes ho/dh) et bord de la baie de cabine (contour commun)"""
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, profil2 as Q, calage as C, cotes_fuselage as F
from scipy.optimize import least_squares
AV=[(1340,1753),(1260,1773),(1207,1833),(1160,1920),(1120,2013),(1087,2107),(1060,2213),(1040,2320),(1024,2427),(1013,2533),(1007,2627),(993,2827),(992,3040),(991,3267),(992,3440),(995,3600)]
AR=[(3081,1650),(3064,1736),(3036,1814),(3014,1886),(2996,1971),(2980,2071),(2969,2214),(2961,2329),(2954,2443),(2947,2586),(2940,2729),(2934,2871),(2927,3700),(2930,3775),(2944,3862),(2960,3950),(2962,4012),(2944,4069),(2900,4106)]
k,Ct=F.contour("cabine"); P=k.point(Ct); P=np.concatenate([P,P[:1]]); D=np.concatenate([np.linspace(a,b,max(2,int(np.linalg.norm(b-a)/.15)),endpoint=False) for a,b in zip(P[:-1],P[1:])])
bord=np.array(AV+AR,float)
def proj(c,X):
    """c : position H, 3 angles, f, k1"""
    R=C.rx("z",c[5])@C.rx("x",c[4])@C.rx("y",c[3]); Y=(X-c[:3])@R.T; x=Y[...,0]/Y[...,2]; y=Y[...,1]/Y[...,2]; r2=x*x+y*y; g=1+c[7]*r2
    return np.stack([1920+c[6]*x*g,2880+c[6]*y*g],-1)
# points de l'escalier en H : moyenne des deux poses
def escalier():
    q=np.load("calage.npy"); G,w,c,ph,pd=C.decode(q); obs=[]; X=[]
    for o in C.OB:
        if o[0]!="n2": continue
        W_=w[o[2][1:]]*(1 if o[2][0]=="+" else -1); obs.append((o[3],o[4],o[5])); X.append([G[o[1]][0],G[o[1]][1],-W_])
    return np.array(obs),np.array(X),ph,pd
OBS,XL,ph,pd=escalier(); Pm=(ph+pd)/2; Pm[5]=ph[5]
def total(q,sig=8.):
    c=q[:8]; R,o=C.pose(q[8:14]); u=proj(c,XL@R.T+o); e=((u-OBS[:,:2])/np.maximum(OBS[:,2:],3)).ravel(); v=proj(c,D); d=np.sqrt(((bord[:,None]-v[None])**2).sum(-1)).min(1)/sig
    pr=np.r_[(q[8:11]-Pm[:3])/.25,(q[11:14]-Pm[3:])/.7,(c[6]-5280)/60,c[7]/.05]; return np.r_[e,d,pr]
if __name__=="__main__":
    c=Q.c; R,o=C.pose(Pm); pos=R@c[:3]+o; Rc=C.rx("z",c[5])@C.rx("x",c[4])@C.rx("y",c[3])@R.T; e=C.euler(Rc) if False else None
    from scipy.optimize import least_squares as ls
    f=lambda a:(C.rx("z",a[2])@C.rx("x",a[1])@C.rx("y",a[0])-Rc).ravel(); best=min((ls(f,[a,b,g]) for a in np.arange(-3,3.2,1.) for b in (-1,0,1) for g in (0,3.1)),key=lambda r:r.cost); print("euler",best.x,best.cost)
    q0=np.r_[pos,best.x,c[6],0.,Pm]; r=least_squares(total,q0,loss="soft_l1",x_scale=np.maximum(np.abs(q0),.05),max_nfev=4000); q=r.x; print("cout",r.cost,"camera",np.round(q[:8],4),"pose",np.round(q[8:],3),"depart",np.round(Pm,3)); np.save("cam_n2.npy",q)
    R,o=C.pose(q[8:14]); print("escalier ecarts px",np.round(np.hypot(*(proj(q[:8],XL@R.T+o)-OBS[:,:2]).T),1)); print("bord ecarts px",np.round(np.sqrt(((bord[:,None]-proj(q[:8],D)[None])**2).sum(-1)).min(1),1))
