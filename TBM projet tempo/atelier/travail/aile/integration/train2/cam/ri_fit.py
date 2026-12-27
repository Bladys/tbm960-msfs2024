"""Closed leg door on TBM 700A no.125: rigid template of the deployed door (TBM 940) hinged on its outer edge"""
import numpy as np
from scipy.optimize import least_squares
from ri1 import load
from ri2 import zlow, hit
b=load("cam_ba_ri")
# template: arm, distance s along the door from the top edge (deployed measurements, TBM 940 D-FBNV)
T={"outer edge fwd":(4.896,.0),"outer edge aft":(5.238,.004),"fwd extreme":(4.822,.062),"S kink":(5.000,.31),"inner fwd corner":(4.947,.730),"inner aft corner":(5.319,.731),"aft step":(5.322,.335)}
PX={"outer edge fwd":(2480,2459),"outer edge aft":(2630,2447),"fwd extreme":(2466,2474),"S kink":(2574,2541),"inner fwd corner":(2597,2649),"inner aft corner":(2741,2637),"aft step":(2697,2535)}
W={"outer edge fwd":6,"outer edge aft":6,"fwd extreme":5,"S kink":6,"inner fwd corner":3,"inner aft corner":3,"aft step":5}
keys=list(T)
def door(v,scale_free=False):
    # v: yh, zh, fwd shift, skew (d arm / d s), closing angle psi (0 = parallel to the skin line of slope .1222; + = inner end hanging), slope of hinge line dz/darm, dy/darm
    yh,zh,da,sk,psi,k=v[:6]
    a0=np.arctan(.1222)
    out=[]
    for n in keys:
        a,s=T[n]; s=s*k
        out.append((a+da+sk*s, yh-s*np.cos(a0+psi), zh-s*np.sin(a0+psi)))
    return np.array(out)
def res(v):
    P=door(v); r=[]
    M=P*np.array([1,-1,1.])
    uv=b.proj(b.cam,M)
    for i,n in enumerate(keys): r+=list((uv[i]-np.array(PX[n]))/W[n])
    r+=[(v[1]-zlow(5.06,v[0]))/.015, (v[5]-1)/(.02 if fixed else 1.0)]
    return np.array(r)
for fixed,name in ((True,"door length fixed to the deployed value"),(False,"door length free")):
    best=None
    for psi in (-.05,0,.1):
        s=least_squares(res,[2.01,1.12,0,0,psi,1.0])
        if best is None or s.cost<best.cost: best=s
    v=best.x; sd=np.sqrt(np.diag(np.linalg.pinv(best.jac.T@best.jac)))
    print(name,"chi2 %.1f"%(2*best.cost)); print("  hinge edge |y| %.3f z %.3f da %.3f skew %.3f, hanging angle %.1f +- %.1f deg, length factor %.3f"%(v[0],v[1],v[2],v[3],np.degrees(v[4]),np.degrees(sd[4]),v[5]))
    P=door(v); uv=b.proj(b.cam,P*np.array([1,-1,1.]))
    for n,p,q in zip(keys,P,uv): print("   %-18s arm %.3f |y| %.3f z %.3f  below skin %.0f mm  resid px %s"%(n,*p,1000*(zlow(p[0],p[1])-p[2]),np.round(q-np.array(PX[n]),1)))
