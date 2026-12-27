# solution with principal point at the image centre, then section scaled to the catalogue 155 x 130
import numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
L=300.
near=np.array([(1719,717),(1706,750),(1686,787),(1673,820),(1652,860),(1634,897),(1615,940),(1550,1085),(1527,1130),(1509,1161),(1498,1194),(1480,1222),(1468,1258),(1451,1284)],float)
far =np.array([(665.5,342),(661.5,372),(653.5,407),(645,421),(636,441),(628,468),(625,500),(590.5,602),(580,639),(571,647.5),(566.5,672),(559.5,690),(553,721),(547.5,738)],float)
right=np.array([(1783.5,688),(1793,696),(1789.5,731),(1798.5,739),(1795,772),(1804,785),(1799,815),(1812,893),(1813.5,918),(1818,930),(1818.5,955),(1822,961),(1822.5,984),(1826,992)],float)
base=np.array([(1446,1333.5),(1470,1319),(1500,1296),(1540,1263),(1561,1250),(1600,1219),(1650,1180),(1699,1140),(1761,1094),(1780,1080),(1800,1061)],float)
n=len(near)
def cam(p): return p[0],1000.,1000.,Rot.from_rotvec(p[1:4]).as_matrix(),p[4:7]
def proj(P,p):
    f,cx,cy,R,t=cam(p); q=(R@P.T).T+t
    return np.c_[cx+f*q[:,0]/q[:,2], cy+f*q[:,1]/q[:,2]]
def onY(u,p,y0):
    f,cx,cy,R,t=cam(p); C=-R.T@t; u=np.atleast_2d(np.array(u,float)); d=(R.T@np.c_[(u[:,0]-cx)/f,(u[:,1]-cy)/f,np.ones(len(u))].T).T
    s=(y0-C[1])/d[:,1]; P=C+s[:,None]*d; return P[:,[0,2]]
v0=np.load(sys.argv[1]); x0=np.concatenate([[v0[0]],v0[3:9],v0[9:9+2*n],v0[9+2*n:9+2*n+len(base)],[120.]])
def res(v,Lfree=False):
    p=v[:7]; x,z,bx=v[7:7+n],v[7+n:7+2*n],v[7+2*n:7+2*n+len(base)]
    N=np.c_[-x,0*x,z]; F=np.c_[-x,0*x+L,z]; Rg=np.c_[x,0*x,z]
    return np.concatenate([(proj(N,p)-near).ravel(),(proj(F,p)-far).ravel(),(proj(Rg,p)-right).ravel(),(proj(np.c_[bx,0*bx,0*bx],p)-base).ravel(),((proj(np.array([[0,0,v[-1]]]),p)-np.array([[1763,654.3]])).ravel()*[0.2,1])])
s=least_squares(res,x0,max_nfev=3000,x_scale='jac',loss='soft_l1',f_scale=2.0); v=s.x; p=v[:7]
f,cx,cy,R,t=cam(p); C=-R.T@t
print('f',f.round(0),'camera',C.round(0),'H',v[-1].round(1)); np.save(sys.argv[2],v)
x,z=v[7:7+n],v[7+n:7+2*n]
ex=onY([(1440,1318),(1825.5,1000),(1763,654.3)],p,0); W=ex[1,0]-ex[0,0]; H=v[-1]; print('W',W.round(1),'x range',ex[:2,0].round(1))
k=0.5*(155/W+130/H); xc=(ex[0,0]+ex[1,0])/2; print('scale',155/W,130/H,'k',k,'xc',xc)
def S(P): P=np.array(P,float).copy(); P[:,0]=(P[:,0]-xc)*155/W; P[:,1]*=130/H; return P
src=open(sys.argv[3]).read(); ns={}
for name in ('left','right','far','hole','seam'):
    i=src.index(name+'=['); j=src.index(']',i); ns[name]=eval(src[i+len(name)+1:j+1])
Ln=S(onY(ns['left'],p,0)); Rn=S(onY(ns['right'],p,0)); Fr=S(onY(ns['far'],p,L)); Ho=S(onY(ns['hole'],p,0)); Se=S(onY(ns['seam'],p,0))
np.savez(sys.argv[4],Ln=Ln,Rn=Rn,Fr=Fr,Ho=Ho,Se=Se)
print('LEFT'); print(' '.join(f'({a:.1f},{b:.1f})' for a,b in Ln))
print('RIGHT'); print(' '.join(f'({a:.1f},{b:.1f})' for a,b in Rn))
print('FAR'); print(' '.join(f'({a:.1f},{b:.1f})' for a,b in Fr))
print('HOLE'); print(' '.join(f'({a:.1f},{b:.1f})' for a,b in Ho)); print('SEAM',' '.join(f'({a:.1f},{b:.1f})' for a,b in Se))
def sn(P,G,Hh,sgn):
    e=(Hh-G)/np.linalg.norm(Hh-G); nn=np.array([-e[1],e[0]])*sgn; m=(G+Hh)/2; return (P-m)@e,(P-m)@nn,np.degrees(np.arctan2(-e[1],abs(e[0])))
for nm,P,a,b,sgn in (('near-left',Ln,(1613,944),(1550,1085),-1),('near-right',Rn,(1799,816),(1812,893),1)):
    G=S(onY([a],p,0))[0]; Q=S(onY([b],p,0))[0]; q=sn(P,G,Q,sgn); print(nm,'angle',q[2].round(1),'recess',np.linalg.norm(Q-G).round(1)); print('  '.join(f'({i:.1f},{j:.1f})' for i,j in zip(q[0],q[1])))
G=S(onY([(625,500)],p,L))[0]; Q=S(onY([(590.5,602)],p,L))[0]; q=sn(Fr,G,Q,-1); print('far-left','angle',q[2].round(1),'recess',np.linalg.norm(Q-G).round(1)); print('  '.join(f'({i:.1f},{j:.1f})' for i,j in zip(q[0],q[1])))
