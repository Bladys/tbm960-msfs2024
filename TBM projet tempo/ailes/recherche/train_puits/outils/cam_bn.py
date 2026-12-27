"""camera of N850BN (TBM 850) from below left, gear down, 3764x2541; drawing frame: X arm, Y right +, Z up"""
import numpy as np
from scipy.optimize import least_squares
from ri2 import zlow
W,H=3764,2541
def r(x,y,z): return (x,-y,z+2.505)
Q={
 "rudder top TE":(r(11.117,0,1.857),(.03,.02,.02),(3129,1224),2),
 "horn gap foot front":(r(10.362,.03,1.643),(.03,.02,.02),(2968,1190),2),
 "boot lower front":(r(8.91,.03,.381),(.02,.02,.02),(2636,1371),2),
 "rudder mid hinge":(r(10.088,.06,.562),(.02,.02,.02),(2903,1453),2),
 "rudder foot hinge":(r(9.70,.07,.012),(.02,.02,.02),(2817,1571),2),
 "front cowl latch":(r(2.155,.50,-1.09),(.02,.03,.03),(1207,921),2),
 "rear cowl latch":(r(2.89,.55,-1.085),(.02,.03,.03),(1401,999),2),
 "static port":(r(9.038,.349,-.624),(.02,.015,.02),(2724,1628),2),
 "RA1":(r(4.625,0,-1.62),(.03,.01,.03),(1652,1411),2),
 "RA2":(r(5.228,0,-1.62),(.03,.01,.03),(1800,1487),2),
 "DME":(r(6.066,0,-1.61),(.03,.01,.03),(1972,1592),2),
 "LE root L":((4.392,-.757,1.013),(.015,.015,.015),(1772.5,1291),1.5),
 "drain root L":((4.662,-.817,zlow(4.662,.817)),(.015,.015,.015),(1849,1325.5),1.5),
 "drain out L":((5.262,-2.097,zlow(5.262,2.097)),(.015,.015,.02),(2294,1222.5),1.5),
 "flap gap L":((5.552,-.871,.970),(.02,.02,.02),(2066,1433),2),
 "LE root R":((4.392,.757,1.013),(.015,.015,.015),(1414,1448.5),1.5),
 "drain root R":((4.662,.817,zlow(4.662,.817)),(.015,.015,.015),(1459.5,1495),1.5),
}
def rot(a):
    yaw,pit,rol=a
    f=np.array([-np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)])
    rr=np.cross(f,[0,0,1.]); rr/=np.linalg.norm(rr); u=np.cross(rr,f); c,s=np.cos(rol),np.sin(rol)
    return np.array([c*rr+s*u,-s*rr+c*u,f])
def proj(p,X):
    d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; F=np.exp(p[6])
    return np.c_[W/2+F*d[:,0]/d[:,2],H/2-F*d[:,1]/d[:,2]]
keys=list(Q); PR=np.array([Q[k][0] for k in keys]); SG=np.array([Q[k][1] for k in keys]); UV=np.array([Q[k][2] for k in keys]); PS=np.array([Q[k][3] for k in keys])
def res(x):
    X=x[7:].reshape(-1,3); return np.r_[(x[6]-np.log(30000.))/.7,((X-PR)/SG).ravel(),((proj(x[:7],X)-UV)/PS[:,None]).ravel()]
best=None
for Ds in (60,120):
  for yaw in (60,90,120):
    for pit in (30,45,60):
      for rol in (-30,0,30):
        y=np.radians(yaw); p=np.radians(pit); d=np.array([-np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)])
        x0=np.r_[np.array([5.5,0,1.2])-Ds*d,y,p,np.radians(rol),np.log(270*Ds),PR.ravel()]
        try: s=least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.05),max_nfev=60)
        except Exception: continue
        if best is None or s.cost<best.cost: best=s
best=least_squares(res,best.x,x_scale=np.maximum(np.abs(best.x),.05),max_nfev=3000)
x=best.x; cam=x[:7]; X=x[7:].reshape(-1,3)
def ray(uv):
    F=np.exp(cam[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.]); return cam[:3],d@rot(cam[3:6])
if __name__=="__main__":
    print("chi2 %.1f"%(2*best.cost),"cam",np.round(cam[:3],1),np.round(np.degrees(cam[3:6]),1),"F",round(np.exp(cam[6])))
    for k,q,p0,a,u in zip(keys,X,PR,proj(cam,X),UV): print("  %-20s arm %.3f y %.3f z %.3f  shift mm %s  px resid %s"%(k,*q,np.round(1000*(q-p0),0),np.round(a-u,1)))
    for n,d in (('arm',(1,0,0)),('y',(0,1,0)),('z',(0,0,1))): print(n,np.round(proj(cam,[np.array([5.1,-1.5,1.05])+.5*np.array(d)])[0]-proj(cam,[np.array([5.1,-1.5,1.05])-.5*np.array(d)])[0],1))
