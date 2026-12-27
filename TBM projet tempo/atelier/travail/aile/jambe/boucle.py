# boucle du flexible : relevee sur la photo b, puis courbe d'energie minimale a longueur constante
import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import redresse as rd, cotes_aile as G, mouv_aile_jambe as MV
from scipy.optimize import minimize
np.set_printoptions(suppress=True,precision=3,linewidth=190)
f,n,A,s,O=rd.CB; R=np.stack([n,A,s]); c=-R@O-np.array([0,0,rd.H0B])
def plan_u(p,g):
    a,b=g; v=R@np.array([(p[0]-750)/f,-(p[1]-500.5)/f,1.0]); t=(a+b*c[2]-c[0])/(v[0]-b*v[2]); return c+t*v      # u = a + b h
def seg(z,pts): return [(x/2.448+790,y/2.448+90) for x,y in pts]
pts=seg(0,[(447,715),(490,725),(530,770),(553,820),(552,870),(530,905),(490,930),(455,950),(441,975),(440,995)])
b=(3.45-2.25)/(-4.52-.48); Q=np.array([plan_u(p,(2.25-.48*b,b)) for p in pts]); print('boucle photo b (u,d,h)'); print(Q); print('longueur anneau -> collier %.2f'%np.linalg.norm(np.diff(Q,axis=0),axis=1).sum())
H0,B0=MV.H0,MV.B0
def cadre(v): S=G._coude(H0,B0+np.array([0,6.5*v,0]),G.L_COMPAS,(0,0,1)); s_=MV._u(S-H0); w=np.cross([1.0,0,0],s_); w=w if (w[2]>0 or w[1]>0) else -w; return S,s_,w
S,s_,w=cadre(.64); p=np.array([2.25,.48,5.97])-H0; print('s,w a .64',s_,w,'anneau local (u,s,w)',p[0],p@s_,p@w)
for v in (0,.64,.8,.88,1): S,s_,w=cadre(v); print(v,'S',S,'s',s_,'w',w)
