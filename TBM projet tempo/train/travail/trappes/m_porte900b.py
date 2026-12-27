# -*- coding: utf-8 -*-
"""Comme m_porte900, avec (u, v) des vis de latte libres, distorsion radiale, axe de charniere et pas avant libre ou impose."""
import numpy as np, sys, itertools
from scipy.optimize import least_squares
from importlib import util
def R_(d,roll):
    d=d/np.linalg.norm(d); up=np.array([0,-1.0,0]); r=np.cross(d,up); r/=np.linalg.norm(r); dn=np.cross(d,r); c,s=np.cos(roll),np.sin(roll); return np.array([c*r+s*dn,-s*r+c*dn,d])
PP=np.array([640.,360.])
def proj(cam,P):
    C=cam[:3]; d=np.array([np.cos(cam[3])*np.cos(cam[4]),np.sin(cam[4]),np.sin(cam[3])*np.cos(cam[4])]); M=R_(d,cam[5]); Q=(np.atleast_2d(P)-C)@M.T; q=Q[:,:2]/Q[:,2:]; r2=(q**2).sum(1,keepdims=True); return PP+cam[6]*q*(1+cam[7]*r2)
RA=[(919.7,282),(872.8,311),(833.5,335.5),(799.5,355.5),(771,374),(746.7,389)]; MI=[(736.3,401.3),(718,411.7),(703,420.7),(688.7,429.3),(676.3,437.3),(664.8,443.7)]; AV=[(637,459.7),(629.2,464.3),(622,468.7),(613.7,472.7),(607.3,476),(601.7,479.3),(596,482.7),(590.7,485.7)]
BR=[(1049,224),(1000,252),(955,276.5)]; BM=[(659,450.3),(651,455)]; BORD=[(1151,480),(1014.5,500.5),(878,521),(741.8,540)]
uf=lambda a: 5.95+(-a-45.05)*.75/42.25-.03
N=8
def res(x,pav,detail=False):
    cam=x[:N]; g={}; pj=lambda P: proj(cam,np.array(P,float)); y=x[N:]; ul=y[8]; vl=y[9]
    g["coin"]=(pj([(-87.2,.03,.14)])-[(1166,133)]).ravel(); p_=pav if pav else y[11]
    g["lame_ar"]=(pj([(y[0]+y[1]*i,.66,.24) for i in range(3)])-BR).ravel(); g["latte_ar"]=(pj([(y[2]+y[3]*i,ul,vl) for i in range(6)])-RA).ravel(); g["latte_mi"]=(pj([(y[4]+y[5]*i,ul,vl) for i in range(6)])-MI).ravel()
    g["lame_mi"]=(pj([(y[6]+y[1]*i,.66,.24) for i in range(2)])-BM).ravel(); g["latte_av"]=(pj([(y[7]+p_*i,ul,vl) for i in range(len(AV))])-AV).ravel(); g["axe"]=(pj([(y[10],0,0)])-[(1067,200)]).ravel()
    A=np.linspace(-86.5,-46,28); Q=pj([(a,uf(a),.14) for a in A]); r=[]
    for p in np.array(BORD):
        k=np.argmin(np.abs(Q[:,0]-p[0])); k=min(max(k,1),len(Q)-2); e=Q[k+1]-Q[k-1]; w=p-Q[k-1]; r.append((e[0]*w[1]-e[1]*w[0])/np.linalg.norm(e))
    g["bord"]=np.array(r); g["reg"]=np.array([(ul-.5)/.05,(vl-.25)/.05,cam[7]/.05]); return g if detail else np.concatenate(list(g.values()))
if __name__=="__main__":
    lo=np.array([-125,-12,.5,-1.2,-1.4,-3.2,250,-.4,-88,.6,-84,.7,-79,.7,-74,-72,.2,.1,-88,.6]); hi=np.array([-70,16,16,1.2,1.2,3.2,3000,.4,-80,1.7,-74,1.9,-64,1.6,-58,-54,.8,.6,-82,1.6])
    for pav in (1.06,None):
        S=[]
        for a0,f0,v0,u0,ro in itertools.product((-90,-98),(450,900),(7,),(0,8),(-.35,)):
            x0=np.array([a0,u0,v0,-.3,-.3 if u0>5 else 0,ro,f0,0,-85,1.0,-80.5,1.3,-73,1.06,-67.5,-64.0,.5,.25,-85.6,1.06])
            try: q=least_squares(lambda x:res(x,pav),x0,bounds=(lo,hi),x_scale=[5,2,2,.2,.2,.2,300,.1,1,.1,1,.1,1,.1,1,1,.1,.1,1,.1],loss="soft_l1",max_nfev=120); S.append((q.cost,q.x))
            except Exception as e: pass
        S.sort(key=lambda t:t[0]); c,x=S[0]; print("\npas avant",pav,"| couts",np.round([s[0] for s in S[:6]],1)); print("camera a %.1f u %.1f v %.1f lacet %.2f tangage %.2f roulis %.2f f %.0f k1 %.3f"%tuple(x[:8])); y=x[N:]
        for k,v in res(x,pav,True).items(): print("  %-9s"%k,np.round(v,1))
        print("  lame arriere vis %s pas %.3f ; bout d'axe %.2f"%(np.round(y[0]+y[1]*np.arange(3),2),y[1],y[10])); print("  latte arriere vis %s pas %.3f"%(np.round(y[2]+y[3]*np.arange(6),2),y[3])); print("  latte milieu vis %s pas %.3f"%(np.round(y[4]+y[5]*np.arange(6),2),y[5])); print("  lame milieu vis %s"%np.round(y[6]+y[1]*np.arange(3),2)); p_=pav or y[11]; print("  latte avant vis %s pas %.3f"%(np.round(y[7]+p_*np.arange(8),2),p_),"| (u, v) vis",np.round(y[8:10],2))
