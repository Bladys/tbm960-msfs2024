"""D-FBNV (TBM 940) camera re-solved with drains and symmetric gear corners"""
import numpy as np, io, contextlib
from scipy.optimize import least_squares
from ri1 import load
from ri2 import zlow
b0=load("cam_ba_dt")
W,H=4032,2688
proj=b0.proj; rot=b0.rot
Q=dict(b0.Q)
Q["drain root R"]=((4.662,.817,zlow(4.662,.817)),(.012,.012,.015),(2387,1577),2)
Q["drain root L"]=((4.662,-.817,zlow(4.662,.817)),(.012,.012,.015),(2430,1737),2)
Q["drain out R"]=((5.262,2.097,zlow(5.262,2.097)),(.012,.012,.02),(2160,1386),2)
S={ # symmetric unknown points (right px, left px, sigma)
 "leg door lower fwd corner":((2233,1627),(2348.5,2036.5),1.5),
 "low door lower fwd corner":((2211.5,1692.5),(2325,2091),1.5),
 "low door lower aft corner":((2071,1684),(2187,2076),2.5),
 "low door fwd extreme":((2230.5,1642),(2342.5,2046),2.5),
 "low door aft extreme":((2066,1653),(2181.5,2048),2.5),
 "leg door fwd top extreme":((2302.5,1425),(2412.5,1828),3),
}
keys=list(Q); PR=np.array([Q[k][0] for k in keys]); SG=np.array([Q[k][1] for k in keys]); UV=np.array([Q[k][2] for k in keys]); PS=np.array([Q[k][3] for k in keys])
sk=list(S); SR=np.array([S[k][0] for k in sk],float); SL=np.array([S[k][1] for k in sk],float); SS=np.array([S[k][2] for k in sk],float)
n=len(keys)
def split(x): return x[:7],x[7:7+3*n].reshape(-1,3),x[7+3*n:].reshape(-1,3)
def res(x):
    c,X,Y=split(x); M=Y*np.array([1,-1,1.])
    return np.r_[((X-PR)/SG).ravel(),((proj(c,X)-UV)/PS[:,None]).ravel(),((proj(c,Y)-SR)/SS[:,None]).ravel(),((proj(c,M)-SL)/SS[:,None]).ravel()]
x0=np.r_[b0.cam,PR.ravel(),np.tile([5.1,2.06,.3],len(sk))]
s=least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.05),max_nfev=4000)
cam,X,Y=split(s.x)
def ray(uv):
    F=np.exp(cam[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.0]); return cam[:3],d@rot(cam[3:6])
if __name__=="__main__":
    print("chi2 %.1f nres %d"%(2*s.cost,len(res(s.x))),"cam",np.round(cam[:3],1),np.round(np.degrees(cam[3:6]),2),"F",round(np.exp(cam[6])))
    for k,q,p0,a,u in zip(keys,X,PR,proj(cam,X),UV):
        if k.startswith(("drain","nose","rudder","static","cockpit","W4 rear")): print("  %-20s arm %.3f y %.3f z %.3f  shift mm %s  px resid %s"%(k,*q,np.round(1000*(q-p0),0),np.round(a-u,1)))
    for k,q in zip(sk,Y): print("  %-28s arm %.3f |y| %.3f z %.3f  resid R %s L %s"%(k,*q,np.round(proj(cam,q)[0]-S[k][0],1),np.round(proj(cam,q*np.array([1,-1,1]))[0]-S[k][1],1)))
