import numpy as np, sys
from lm import least_squares
from sfm_core import rot,B
L=open('fa/tracks.txt').read().split('\n'); T=[float(x) for x in L[0].split(',')]
obs={}
for l in L[1:]:
    a=l.split(); obs[a[0]]=[None if s=='-' else tuple(map(float,s.split(','))) for s in a[1:]]
KN=dict(boltU=(-.184,-.051,1.691),boltL=(-.154,-.052,1.585),hol=(-.126,-.131,1.471),hoR=(-.130,.092,1.471),redC=(-.086,-.0075,1.486),clampB=(-.152,.115,1.591),dR=(.071,-.335,1.699))
MV=dict(plug=(.030,-.007,1.104),foot=(.104,.280,.480))   # moving group, rigid with the piston
AP=dict(apW1=(.256,-.040,1.332),apW2=(.256,.010,1.332))
ax=np.array([-np.sin(np.radians(17)),0,np.cos(np.radians(17))])  # strut axis upwards
def proj(cam,f,X):
    C=cam[:3]; R=rot(cam[3:6])@B; P=(np.atleast_2d(X)-C)@R.T; return np.c_[1920+f*P[:,0]/P[:,2],1080+f*P[:,1]/P[:,2]]
# 1. resection on frame 110 with known TBM 700C2 points
i0=T.index(110.0)
names=list(KN)+list(MV)
def r0(p,i=i0,full=False):
    f=p[6]; ds=p[7]; X=np.array([KN[n] for n in KN]+[np.array(MV[n])+ds*ax for n in MV]); uv=proj(p[:6],f,X); o=np.array([obs[n][i] for n in names]); return (uv-o) if full else ((uv-o)/6).ravel()
best=None
for d in(2.5,3.5,5):
    for yy in(.3,1.):
        s=least_squares(lambda p:np.r_[r0(p),(p[6]-2600)/600,p[7]/.15],[d,yy,1.5,0,0,0,2600,0],x_scale=[.3,.3,.3,.1,.1,.1,300,.05],loss='soft_l1',max_nfev=300)
        if best is None or s.cost<best.cost: best=s
p=best.x; print('resection t=110 cost %.2f f %.0f ds %.3f cam'%(best.cost,p[6],p[7]),p[:6].round(3)); print({n:tuple(np.round(e,1)) for n,e in zip(names,r0(p,full=True))})
np.save('fa/res110.npy',p)
cams={i0:p[:6]}; f0,ds=p[6],p[7]
for seq in(range(i0+1,len(T)),range(i0-1,-1,-1)):
    prev=cams[i0]
    for i in seq:
        s=least_squares(lambda q:r0(np.r_[q,f0,ds],i),prev,x_scale=[.2,.2,.2,.05,.05,.05],loss='soft_l1',max_nfev=200); cams[i]=prev=s.x
        print(T[i],'cost %.2f'%s.cost,s.x.round(3))
np.save('fa/cams0.npy',np.array([cams[i] for i in range(len(T))]))
