import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
exec(open(__import__('sys').argv[1]).read().split("best=None")[0].split("# extra scale")[0].replace("import json, sys","")) if False else None
L=300.
near=np.array([(1719,717),(1706,750),(1686,787),(1673,820),(1652,860),(1634,897),(1615,940),(1550,1085),(1527,1130),(1509,1161),(1498,1194),(1480,1222),(1468,1258),(1451,1284)],float)
far =np.array([(665.5,342),(661.5,372),(653.5,407),(645,421),(636,441),(628,468),(625,500),(590.5,602),(580,639),(571,647.5),(566.5,672),(559.5,690),(553,721),(547.5,738)],float)
right=np.array([(1783.5,688),(1793,696),(1789.5,731),(1798.5,739),(1795,772),(1804,785),(1799,815),(1812,893),(1813.5,918),(1818,930),(1818.5,955),(1822,961),(1822.5,984),(1826,992)],float)
base=np.array([(1446,1333.5),(1470,1319),(1500,1296),(1540,1263),(1561,1250),(1600,1219),(1650,1180),(1699,1140),(1761,1094),(1780,1080),(1800,1061)],float)
n=len(near)
def cam(p):
    return p[0],p[1],p[2],Rot.from_rotvec(p[3:6]).as_matrix(),p[6:9]
def proj(P,p):
    f,cx,cy,R,t=cam(p); q=(R@P.T).T+t
    return np.c_[cx+f*q[:,0]/q[:,2], cy+f*q[:,1]/q[:,2]]
def mk(fixpp=None,H=None,ppsig=1e9,W=None):
    def res(v):
        p=v[:9].copy()
        if fixpp is not None: p[1:3]=fixpp
        x,z,bx=v[9:9+n],v[9+n:9+2*n],v[9+2*n:9+2*n+len(base)]
        N=np.c_[-x,np.zeros(n),z]; F=np.c_[-x,np.full(n,L),z]; Rg=np.c_[x,np.zeros(n),z]
        r=[(proj(N,p)-near).ravel(),(proj(F,p)-far).ravel(),(proj(Rg,p)-right).ravel(),(proj(np.c_[bx,0*bx,0*bx],p)-base).ravel()]
        r.append([(v[1]-1000)/ppsig,(v[2]-1000)/ppsig])
        h=v[-1]
        r.append((proj(np.array([[0,0,h]]),p)-np.array([[1763,654.3]])).ravel()*[0.2,1])
        if H is not None: r.append([(h-H)*5])
        if W is not None:
            # max half width at the corner, z about 11
            r.append((proj(np.array([[-W/2,0,v[-2]],[W/2,0,v[-2]]]),p)-np.array([[1440,1318.],[1825.5,1000.]])).ravel())
        return np.concatenate(r)
    return res
v0=np.load(__import__('sys').argv[2]); vv=np.concatenate([v0[:9+2*n+len(base)],[11.,130.]])
def onY(u,p,y0):
    f,cx,cy,R,t=cam(p); C=-R.T@t; u=np.atleast_2d(np.array(u,float)); d=(R.T@np.c_[(u[:,0]-cx)/f,(u[:,1]-cy)/f,np.ones(len(u))].T).T
    s=(y0-C[1])/d[:,1]; P=C+s[:,None]*d; return P[:,[0,2]]
for name,kw in {'all free':dict(),'pp at centre':dict(fixpp=(1000,1000)),'pp centre H130':dict(fixpp=(1000,1000),H=130),'free pp H130':dict(H=130),'pp (900,850) H130':dict(fixpp=(900,850),H=130),'free W155 H130':dict(H=130,W=155),'pp centre W155 H130':dict(fixpp=(1000,1000),H=130,W=155),'free W155':dict(W=155)}.items():
    s=least_squares(mk(**kw),vv,max_nfev=2000,x_scale='jac')
    v=s.x; p=v[:9].copy()
    if 'fixpp' in kw: p[1:3]=kw['fixpp']
    x,z=v[9:9+n],v[9+n:9+2*n]
    r=s.fun[:6*n]; ex=onY([(1440,1318),(1825.5,1000),(1763,654.3)],p,0)
    print(f"{name:22s} rms {np.sqrt(np.mean(r**2)):.2f} px f {p[0]:.0f} pp {p[1]:.0f},{p[2]:.0f} | left x {ex[0,0]:.1f} right x {ex[1,0]:.1f} -> W {ex[1,0]-ex[0,0]:.1f}  H {ex[2,1]:.1f} | recess G({x[6]:.1f},{z[6]:.1f}) H({x[7]:.1f},{z[7]:.1f}) len {np.hypot(x[7]-x[6],z[7]-z[6]):.1f} | A({x[0]:.1f},{z[0]:.1f}) N({x[-1]:.1f},{z[-1]:.1f}) slope {np.degrees(np.arctan2(z[0]-z[-1],x[-1]-x[0])):.1f}")
