"""Leg axis: joint fit (deployed low door, wheel, diagonal arm line, closed crescent, pocket circle)"""
import numpy as np
from scipy.optimize import least_squares
from ri2 import zlow
def R(u,t):
    u=u/np.linalg.norm(u); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def ax(q): return np.array([5.06,q[0],q[1]]), np.array([1,q[2],q[3]])
def move(q,X): A,u=ax(q); return (np.atleast_2d(X)-A)@R(u,q[4]).T+A
cd=(5.202,.319)
def yp(a,z,p): return p[0]+p[1]*(a-5.2)+p[2]*(z-.3)
def build(p): g=lambda a,z:(a,yp(a,z,p),z); return np.array([g(*cd),g(4.994,.190),g(5.418,.176),g(5.206,.183)])
def res(v,det=False):
    q=v[:5];p=v[5:8];w=v[8:11]
    C=move(q,build(p)); wc=move(q,w)[0]; A,u=ax(q); fj=A+u*(4.78-5.06)
    r=[(C[0,0]-5.067)/.010,(C[0,1]-1.035)/.012,(C[3,1]-.909)/.015,(C[1,0]-4.852)/.02,(C[1,1]-.927)/.02]
    r+=list((C[:,2]-np.array([zlow(a,max(y,.76)) for a,y in C[:,:2]]))/.010)
    r+=[(p[0]-2.085)/.025,(p[1]+.08)/.05,(p[2]-.14)/.10]
    r+=[(w[0]-5.175)/.020,(w[1]-1.925)/.020,(w[2]-.302)/.010]
    r+=[(wc[0]-5.067)/.025,(wc[1]-1.035)/.020]
    r+=[(fj[1]-1.965)/.03,(fj[2]-1.170)/.03]
    r+=[(q[3])/.10,(q[2])/.10]
    return np.array(r)
best=None
for th in (75,85,95):
    s=least_squares(res,[1.95,1.18,-.05,0,-np.radians(th),2.085,-.08,.1,5.175,1.925,.302])
    if best is None or s.cost<best.cost: best=s
v=best.x; cov=np.linalg.pinv(best.jac.T@best.jac); sd=np.sqrt(np.diag(cov))
print("chi2 %.1f for %d residuals, %d unknowns"%(2*best.cost,len(res(v)),len(v)))
A,u=ax(v)
print("axis at arm 5.06 |y| %.3f+-%.3f z %.3f+-%.3f  dy/darm %.3f+-%.3f dz/darm %.3f+-%.3f swing %.1f+-%.1f"%(v[0],sd[0],v[1],sd[1],v[2],sd[2],v[3],sd[3],-np.degrees(v[4]),np.degrees(sd[4])))
for a,n in ((4.78,"front ball joint"),(5.06,"mid"),(5.31,"rear ball joint"),(5.35,"rear spar")):
    p=A+u*(a-5.06); print("  %-16s arm %.3f |y| %.3f z %.3f | a %.1f x %.1f y %.1f | above lower skin %.0f mm"%(n,*p,43.25-p[0]/.0254,p[1]/.0254,39.8203*p[2]-.9306*p[0]-58.68,1000*(p[2]-zlow(p[0],p[1]))))
w=v[8:11]; wc=move(v[:5],w)[0]
print("axle down",np.round(w,3),"-> up",np.round(wc,3)," a %.1f x %.1f y %.1f"%(43.25-wc[0]/.0254,wc[1]/.0254,39.8203*wc[2]-.9306*wc[0]-58.68),"above lower skin %.0f mm"%(1000*(wc[2]-zlow(wc[0],wc[1]))))
rr=np.linalg.norm(np.cross(w-A,u/np.linalg.norm(u))); print("radius axis->axle %.3f m"%rr)
C=move(v[:5],build(v[5:8])); print("low door closed: centre, fwd corner, aft corner, edge mid\n",np.round(C,3))
for f in (0,.25,.5,.75,1):
    q=v[:5].copy(); q[4]=v[4]*f; m=move(q,w)[0]; print("  axle at %3.0f %% of the swing: arm %.3f |y| %.3f z %.3f | a %.1f x %.1f y %.1f"%(100*f,*m,43.25-m[0]/.0254,m[1]/.0254,39.8203*m[2]-.9306*m[0]-58.68))
np.save("axe_jambe2.npy",v)
print("residuals",np.round(res(v),1))
