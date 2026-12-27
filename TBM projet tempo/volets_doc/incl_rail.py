# photo 2066626 : camera tiree de l homographie du plan de l intrados, puis position en plan du rail central en tenant compte de sa saillie sous l intrados
import json, numpy as np
from scipy.optimize import least_squares
R0="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
d=json.load(open(R0+'cotes/riat_panneaux.json',encoding='utf-8'))
P=dict(l=(954,415),i=(598.5,434.5),e=(317.5,449),c=(25,465),k=(953.5,600),h=(461,598),d=(183.5,608),m=(1162,602.5))
k=list(P); uv=np.array([P[q] for q in k],float); 
# repere plan : X = -|y| (vers la droite de la photo = vers l emplanture), Y = bras (vers le haut de la photo = vers l arriere), Z = vers la camera (sous l aile)
W=np.array([[-d[q][1],d[q][0],0.] for q in k])
def rv(r):
    t=np.linalg.norm(r); 
    if t<1e-12: return np.eye(3)
    a=r/t; K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
B=np.array([[1,0,0],[0,-1,0],[0,0,-1.]])    # camera regardant -Z, v vers le bas
def proj(x,Q):
    C=x[:3]; q=(np.atleast_2d(Q)-C)@(B@rv(x[3:6])).T; f=np.exp(x[6]); return np.c_[640+f*q[:,0]/q[:,2],480+f*q[:,1]/q[:,2]]
def inv(x,u,h):
    f=np.exp(x[6]); r=np.array([(u[0]-640)/f,(u[1]-480)/f,1.])@(B@rv(x[3:6])); s=(h-x[2])/r[2]; return x[:3]+s*r
for f0,sg in ((963,.03),(1100,.3)):
    s=least_squares(lambda x:np.r_[(proj(x,W)-uv).ravel(),(x[6]-np.log(f0))/sg],[-3.1,4.9,2.3,0,0,0,np.log(f0)]); x=s.x
    print('f %.0f px  camera |y| %.2f bras %.2f distance %.2f m  rms %.1f px'%(np.exp(x[6]),-x[0],x[1],x[2],np.sqrt((s.fun[:-1]**2).mean())))
    for n,u,hs in (('pied du rail (oreille basse)',(775,285),(0,-.02)),('boulon hexagonal',(781,232),(0,-.03)),('coupe du carenage, milieu',(815,183),(.05,.09)),('pointe du rail',(832,118),(.05,.08)),('galet',(816,152),(.02,.05))):
        for h in hs: q=inv(x,u,h); print('   %-30s saillie %+.2f : |y| %.3f bras %.3f'%(n,h,-q[0],q[1]))
