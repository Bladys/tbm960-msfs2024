# -*- coding: utf-8 -*-
"""Calage d'une camera sur la planche A : points releves en pixels (planche 1536 x 1024) <-> points du chariot (s, h de planche B, lat)."""
import sys, json, numpy as np
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu")
from scipy.optimize import least_squares
import cotes_gpu as G
P=[ # nom, px, py, s, h, lat
("couture_marche_ext",955.8,309.2,1618,1443,372),("couture_marche_int",935.0,310.3,1540,1443,372),
("grille_hg",934.7,348.5,1569,1346,374),("grille_hd",1075.5,345.8,2018,1346,374),("grille_bd",1075.5,434.7,2018,1114,374),("grille_angle",963.5,441.9,1590,1114,374),
("blanc_bas_grille",830.4,612.9,1150,681,372),("couture_bas_av",456.7,640.0,60,681,372),("porte_bas_av",458.9,558.9,63,896,372),("porte_bas_ar",834.5,546.4,1168,896,372),
("porte_cassure",457.5,375.0,60,1251,372),("montant_g_bord",415.0,375.0,0,1251,316),("montant_d_bord",180.8,385.0,0,1251,-316),
]
def lire(P): return [p[0] for p in P],np.array([p[1:3] for p in P],float),np.array([p[3:6] for p in P],float)
noms,uv,Q=lire(P); W,H=1536,1024
def euler(r):
    a=np.linalg.norm(r); K=np.array([[0,-r[2],r[1]],[r[2],0,-r[0]],[-r[1],r[0],0]]); return np.eye(3)+ (np.sin(a)/a if a>1e-9 else 1)*K + ((1-np.cos(a))/a**2 if a>1e-9 else .5)*K@K
def monde(Q,k,mode):
    s,h,l=Q.T
    y=G.hauteur(h) if mode=="G" else 600+k*(h-600)
    return np.stack([l,y,-s],1)/25.4
def proj(p,X):
    f=p[0]; R=euler(p[1:4]); c=X@R.T+p[4:7]; return np.stack([W/2+f*c[:,0]/c[:,2],H/2+f*c[:,1]/c[:,2]],1),c[:,2]
def initial(cam,cible,f):
    cam=np.array(cam,float); z=np.array(cible,float)-cam; z/=np.linalg.norm(z); x=np.cross(z,[0,1.0,0]); x/=np.linalg.norm(x); y=np.cross(z,x); R=np.stack([x,y,z]); # y vers le bas
    from scipy.spatial.transform import Rotation as Ro
    return np.r_[f,Ro.from_matrix(R).as_rotvec(),-R@cam]
def ajuste(mode,uv=uv,Q=Q):
    best=None
    for az in (25,35,45):
        for d in (150,250):
            cam=[d*np.sin(np.radians(az))+10,45,d*np.cos(np.radians(az))]; p0=initial(cam,(0,30,-30),2000)
            q0=np.r_[p0,.85]
            fu=lambda q:(proj(q[:7],monde(Q,q[7],mode))[0]-uv).ravel()
            r=least_squares(fu,q0,x_scale=np.r_[1000,np.ones(3)*.1,np.ones(3)*50,.1],max_nfev=4000)
            if best is None or r.cost<best.cost: best=r
    return best
if __name__=="__main__":
    for mode in ("k","G"):
        r=ajuste(mode); e=r.fun.reshape(-1,2); print("mode",mode,"rms %.2f px"%np.sqrt((e**2).sum(1).mean()),"f %.0f"%r.x[0],"k %.3f"%r.x[7]); R=euler(r.x[1:4]); print("  camera (pouces H)",np.round(-R.T@r.x[4:7],1))
        for n,d in zip(noms,e): print("   %-20s %6.1f %6.1f"%(n,*d))
def vue():
    r=ajuste("k"); p=r.x; R=euler(p[1:4]); cam=-R.T@p[4:7]; z=R[2]; k=p[7]; t=((np.array([10.,30,-20])-cam)@z); c=cam+z*t; return cam,z,c,t,p[0],k,R
