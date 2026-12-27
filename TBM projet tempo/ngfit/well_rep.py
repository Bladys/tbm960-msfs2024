import numpy as np
import well_con as w
from well_con import *
Z=np.load('well/con0.npz'); q=Z['q']; r,e,lab=resid(q,2.,1.,True); X=q[6*nc:6*nc+3*npt].reshape(npt,3); cam=q[:6*nc].reshape(nc,6); n_=np.linalg.norm(e,axis=1)
print('I',q[-5:].round(4))
for l,v in lab: print('  %-14s'%l,np.round(np.asarray(v),3).ravel().tolist())
print('cams',[(FR[k],cam[k].round(2).tolist()) for k in range(nc)])
# formal sigma of every point: numerically, from the full jacobian
import time
t=time.time(); m=len(q); J=np.empty((len(r),m)); 
for a in range(m):
    h=1e-5*max(1,abs(q[a])); d=np.zeros(m); d[a]=h; J[:,a]=(resid(q+d,2.)-resid(q-d,2.))/(2*h)
C=np.linalg.pinv(J.T@J+1e-9*np.eye(m)); sd=np.sqrt(np.maximum(np.diag(C),0)); SX=sd[6*nc:6*nc+3*npt].reshape(npt,3)
print('sd intr',sd[-5:].round(4),'%.0fs'%(time.time()-t))
for j,n in enumerate(N):
    m_=pi==j; print('%-6s n%2d err %.1f  x %7.3f y %7.3f z %7.3f   +- %.3f %.3f %.3f'%(n,m_.sum(),np.median(n_[m_]),*X[j],*SX[j]))
np.savez('well/con_rep.npz',X=X,SX=SX,N=np.array(N),q=q)
