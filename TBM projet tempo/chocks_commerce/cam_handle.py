# camera of the 2016 catalogue photo (893x616), section known by proportion, size = catalogue 300 x 155 x 130
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
L=300.
# (x across, y along: 0 near .. L far, z up) , photo px , weight
F=[(( 0,0,130),(646,210.5),1),((0,L,130),(126,55),1),
   ((-34.6,0,82.0),(597,341),1),((-51.5,0,53.7),(568,420),1),
   ((-34.6,L,82.0),(89.5,147),1),((-51.5,L,53.7),(73,200.5),1),
   ((34.6,0,82.0),(677,292),1),((51.5,0,53.7),(684,332),1),
   ((-77.5,0,10),(522.5,544),1),((-77.5,L,10),(42,283),1),
   ((-68,0,0),(533,557.5),1),((-68,L,0),(50,299),1),
   ((-12.8,L,123),(112,66),1),((-11.6,L,120),(112.5,78),0.5)]
P=np.array([f[0] for f in F],float); U=np.array([f[1] for f in F],float); w=np.array([f[2] for f in F],float)
def cam(p): return p[0],p[1],p[2],Rot.from_rotvec(p[3:6]).as_matrix(),p[6:9]
def proj(P,p):
    f,cx,cy,R,t=cam(p); q=(R@np.atleast_2d(P).T).T+t
    return np.c_[cx+f*q[:,0]/q[:,2], cy+f*q[:,1]/q[:,2]]
best=None
for f0 in (900,1500,2500):
  for pp in ((446,308),(300,200),(600,400)):
    d=f0/500*150
    for az in (30,45,60):
        a=np.deg2rad(az); C=np.array([-np.cos(a)*d*1.3,-np.sin(a)*d*1.3,d*0.8]); T=np.array([-20,100,60.])
        zc=(T-C)/np.linalg.norm(T-C); xc=np.cross(zc,[0,0,1.]); xc/=np.linalg.norm(xc); yc=np.cross(zc,xc); R=np.stack([xc,yc,zc])
        x0=np.concatenate([[f0,*pp],Rot.from_matrix(R).as_rotvec(),-R@C])
        r=lambda p: np.concatenate([((proj(P,p)-U)*w[:,None]).ravel(),[(p[1]-446)/400.,(p[2]-308)/400.,(p[0]-1500)/3000.]])
        s=least_squares(r,x0,x_scale='jac',max_nfev=600)
        if best is None or s.cost<best.cost: best=s
p=best.x; e=proj(P,p)-U
print('rms',np.sqrt((e**2).mean()).round(2),'f',p[0].round(0),'pp',p[1:3].round(0)); print(e.round(1).tolist())
f,cx,cy,R,t=cam(p); C=-R.T@t; print('camera',C.round(0))
np.save(__file__.replace('cam_handle.py','cam_handle.npy'),p)
def ray(u): u=np.atleast_2d(np.array(u,float)); return (R.T@np.c_[(u[:,0]-cx)/f,(u[:,1]-cy)/f,np.ones(len(u))].T).T
def onY(u,y0): d=ray(u); s=(y0-C[1])/d[:,1]; Q=C+s[:,None]*d; return Q[:,[0,2]]
# disc outline: outer rim visible on the left / top
disc=[(594,430),(592,440),(594,420),(597,408),(602,394),(608,381),(617,366),(627,353),(638,341),(649,331),(659,326),(666,327),(671,331),(673,338),(674,346)]
for y0 in (0,-4):
    q=onY(disc,y0); A=np.c_[2*q,np.ones(len(q))]; s=np.linalg.lstsq(A,(q**2).sum(1),rcond=None)[0]; r=np.sqrt(s[2]+s[0]**2+s[1]**2)
    print('disc at y',y0,'centre x,z',s[:2].round(1),'radius',r.round(1),'residual',(np.hypot(*(q-s[:2]).T)-r).round(1))
# near contour back to mm
for nm,u in {'cap left':(635,232),'rib line 1':(631,245),'cap right':(653,230),'ledge right':(666,238),'rib1 right':(674,260),'rib2 right':(677,286),'G right':(677,292),'H right':(684,332),'rib4 right':(691,345),'toe':(523,545)}.items(): print(nm,onY([u],0).round(1))
