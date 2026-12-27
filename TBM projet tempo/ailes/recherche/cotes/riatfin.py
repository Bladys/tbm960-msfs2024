"""conversion finale des lectures RIAT (TBM 700A no 125) : trappes, puits, pitot, vidanges, trappe aileron"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
sys.argv=['riatpts.py','riat_cam2.npy']
from riatpts import *
import numpy as np
# grille rapide : zinf interpole
_Y=np.linspace(.3,6.1,30)
def grille(f):
    return np.array([[zinf(A.LE(min(y,6.08))+u*A.c(min(y,6.08)),min(y,6.08),0.,f) for u in np.linspace(0,1,41)] for y in _Y])
G={-1:grille(fg),1:grille(fd)}
def zi(arm,y,cote):
    f=np.clip((arm-A.LE(y))/A.c(y),0,.9999)*40; i=np.clip((y-_Y[0])/(_Y[1]-_Y[0]),0,len(_Y)-1.001); i0,j0=int(i),int(f); u,v=i-i0,f-j0; g=G[cote]
    return z0+(1-u)*((1-v)*g[i0,j0]+v*g[i0,j0+1])+u*((1-v)*g[i0+1,j0]+v*g[i0+1,j0+1])
def S(uv,dz=0.):
    z=1.2; C,d=rayon(uv)
    for _ in range(90):
        q=C+(z-C[2])/d[2]*d; z=.6*z+.4*(zi(q[0],abs(q[1]),-1 if q[1]<0 else 1)+dz)
    return q
L=[('TRAPPE bord ext coin av',(2472,2470),-.01),('TRAPPE bord ext av-haut',(2490,2457),-.01),('TRAPPE bord ext ar',(2640,2447),-.01),('TRAPPE coin ext ar',(2655,2453),-.01),('TRAPPE bord ar haut',(2690,2520),-.01),('TRAPPE bord ar',(2700,2533),-.01),('TRAPPE bord ar bas',(2735,2607),-.01),('TRAPPE bord int av',(2592,2640),-.01),('TRAPPE bord int ar',(2740,2637),-.01),('TRAPPE bord av 1',(2472,2475),-.01),('TRAPPE bord av 2',(2575,2540),-.01),('TRAPPE bord av 3',(2592,2640),-.01),
 ('PUITS av',(2565,2684),0),('PUITS ar',(2778,2684),0),('PUITS ext',(2670,2636),0),('PUITS int',(2670,2733),0),
 ('pastille rouge ext',(2620,2411),0),('trou rond ext',(2628,2427),0),('pastille rouge emplanture',(2531,2715),0),('trou rond emplanture',(2538,2729),0),
 ('vidange volet ext (sur volet)',(2650,2127),0),('vidange volet int (sur volet)',(2798,2364),0),('pitot int pied',(2460,2040),0),('pitot int bout du tube',(2412,2071),-.12),('pitot ext pied (700A)',(2046,1628),0),
 ('trappe aileron av',(2250,1720),0),('trappe aileron ar',(2340,1712),0),('trappe aileron ext',(2295,1695),0),('trappe aileron int',(2295,1737),0)]
for k,uv,dz in L:
    q=S(uv,dz); y=abs(q[1]); print('%-34s bras %.3f |y| %.3f  c %.3f   a %.1f x %.1f'%(k,q[0],y,(q[0]-A.LE(y))/A.c(y),43.25-q[0]/.0254,y/.0254))
