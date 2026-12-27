# -*- coding: utf-8 -*-
"""Porte droite d'un TBM 900 (z1ljcq) : camera calee dans le repere de la porte (a, u, v), puis abscisses des charnieres, des vis et des coupes de la latte."""
import numpy as np, sys
from scipy.optimize import least_squares
def R_(d,roll):
    d=d/np.linalg.norm(d); up=np.array([0,-1.0,0]); r=np.cross(d,up); r/=np.linalg.norm(r); dn=np.cross(d,r); c,s=np.cos(roll),np.sin(roll); return np.array([c*r+s*dn,-s*r+c*dn,d])
PP=np.array([632.,360.])
def proj(cam,P):
    # repere (a, u, v) droitier ? a x u = avant x bas ; v vers le milieu de l'avion
    C=cam[:3]; d=np.array([np.cos(cam[3])*np.cos(cam[4]),np.sin(cam[4]),np.sin(cam[3])*np.cos(cam[4])]); M=R_(d,cam[5]); Q=(np.atleast_2d(P)-C)@M.T; return PP+cam[6]*Q[:,:2]/Q[:,2:]
RA=[(919.7,282),(872.8,311),(833.5,335.5),(799.5,355.5),(771,374),(746.5,389)]; MI=[(736,401),(718,411.5),(702.5,420.5),(688.5,429.5),(676,437),(664.5,443.5)]; AV=[(637.5,459.5),(629,464.5),(621.5,468.5),(614.5,473),(608.5,476),(603,479.5),(597,483)]
BR=[(1049,224),(1000,252),(955,276.5)]; BM=[(658.5,450),(650.5,455)]; BORD=[(1151,480),(1014.5,500.5),(878,521),(741.8,540),(651,548)]
uf=lambda a: 5.95+(-a-45.05)*.75/42.25-.03
def res(x,pav=1.06,mir=1,detail=False):
    cam=x[:7]; g={}; pj=lambda P: proj(cam,np.array(P,float)*[1,1,mir])
    g["coin"]=(pj([(-87.2,.03,.14)])-[(1166,133)]).ravel()
    g["lame_ar"]=(pj([(x[7]+x[8]*i,.66,.24) for i in range(3)])-BR).ravel(); g["latte_ar"]=(pj([(x[9]+x[10]*i,.50,.25) for i in range(6)])-RA).ravel(); g["latte_mi"]=(pj([(x[11]+x[12]*i,.50,.25) for i in range(6)])-MI).ravel()
    g["lame_mi"]=(pj([(x[13]+x[8]*i,.66,.24) for i in range(2)])-BM).ravel(); g["latte_av"]=(pj([(x[14]+pav*i,.50,.25) for i in range(7)])-AV).ravel()
    A=np.linspace(-86.5,-46,28); Q=pj([(a,uf(a),.14) for a in A]); r=[]
    for p in np.array(BORD):
        k=np.argmin(np.abs(Q[:,0]-p[0])); k=min(max(k,1),len(Q)-2); e=Q[k+1]-Q[k-1]; w=p-Q[k-1]; r.append((e[0]*w[1]-e[1]*w[0])/np.linalg.norm(e))
    g["bord"]=np.array(r); return g if detail else np.concatenate(list(g.values()))
best=None; mir=1; import itertools
lo=np.array([-125,-12,.5,-1.2,-1.2,-3.2,250,-88,.7,-84,.8,-79,.8,-74,-72]); hi=np.array([-86,14,16,1.2,1.2,3.2,3000,-80,1.7,-74,1.9,-66,1.5,-60,-58])
for a0,f0,v0,u0,ro in itertools.product((-92,-100),(500,900,1500),(4,9),(-1,4),(0,.4,-.4)):
    x0=np.array([a0,u0,v0,-.3,.0,ro,f0,-85,1.1,-80.5,1.3,-73,1.06,-68,-63.0])
    try: q=least_squares(lambda x:res(x,1.06,mir),x0,bounds=(lo,hi),x_scale=[5,2,2,.2,.2,.2,300,1,.1,1,.1,1,.1,1,1],loss="soft_l1",max_nfev=400)
    except Exception as e: continue
    if best is None or q.cost<best[0]: best=(q.cost,q.x,mir)
c,x,mir=best; print("cout %.2f miroir %d"%(c,mir)); print("camera a %.1f u %.1f v %.1f lacet %.2f tangage %.2f roulis %.2f f %.0f"%tuple(x[:7]))
for k,v in res(x,1.06,mir,True).items(): print("  %-9s"%k,np.round(v,1))
print("lame arriere : vis %s pas %.3f"%(np.round(x[7]+x[8]*np.arange(3),2),x[8])); print("latte arriere : vis %s pas %.3f"%(np.round(x[9]+x[10]*np.arange(6),2),x[10])); print("latte milieu : vis %s pas %.3f"%(np.round(x[11]+x[12]*np.arange(6),2),x[12])); print("lame milieu : vis %s"%np.round(x[13]+x[8]*np.arange(3),2)); print("latte avant : premieres vis %s"%np.round(x[14]+1.06*np.arange(7),2))
np.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes/cam_z1.npy",np.r_[x,mir])
