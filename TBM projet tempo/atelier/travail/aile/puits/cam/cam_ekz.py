"""camera of OE-EKZ (TBM 960 MSN 1528) from below left, gear up, 1024x682; drawing frame: X arm, Y right +, Z up"""
import numpy as np
from scipy.optimize import least_squares
from ri1 import load
from ri2 import zlow, LE, TE, hit
W,H=1024,682
b=load("cam_ba_ri")
# wing points taken from the RIAT photo on the lower skin
def w(uv): q=hit(b,uv); return (q[0],q[1],q[2])
A=w((2437,2738)); B1=w((2619,2243)); B2=w((2647,2290)); C=w((2887,2693)); D=w((2338,1778)); E=w((2533,2272)); F_=w((2230,1755))
for n,p in zip("A B1 B2 C D E F".split(),(A,B1,B2,C,D,E,F_)): print(n,np.round(p,3),'frac',round((p[0]-LE(-p[1]))/(TE(-p[1])-LE(-p[1])),3))
m=lambda p:(p[0],-p[1],p[2])
Q={
 "rudder TE top":((11.157,0,4.350),(.012,.02,.012),(875.5,246.5),.7),
 "horn LE bottom":((10.40,0,4.13),(.03,.01,.012),(822,246),1.),
 "hinge top":((10.782,-.04,4.11),(.015,.01,.015),(849.5,255.5),.8),
 "mid slot":((10.108,-.084,3.045),(.015,.012,.015),(792,317),1.),
 "grommet/hinge foot":((9.70,-.09,2.45),(.02,.02,.03),(759.5,349.5),1.),
 "nose tip":((.567,0,1.493),(.015,.005,.012),(95,232),1.),
 "static port L":((9.030,-.349,1.861),(.012,.012,.012),(715.5,372.5),.8),
 "strake rear root":((4.080,-.462,.97),(.02,.02,.03),(359.0,329.5),1.),
 "strake front root":((3.900,-.462,.97),(.02,.02,.03),(346.0,325.5),1.),
 "cowl latch f":((2.155,-.50,1.41),(.02,.04,.03),(228.5,253.5),1.),
 "cowl latch r":((2.89,-.55,1.415),(.02,.04,.03),(283.5,266.0),1.),
 "door handle":((4.595,-.63,1.725),(.02,.03,.03),(405.5,279),1.),
 "wing A LE root":(A,(.02,.02,.02),(393.5,326.5),1.),
 "wing B1":(B1,(.02,.03,.03),(544,281),1.),
 "wing B2":(B2,(.02,.03,.03),(538.5,288.5),1.),
 "wing C":(C,(.02,.02,.02),(481,352),1.),
 "wing D":(D,(.03,.04,.06),(611,209),1.),
 "wing C right":(m(C),(.02,.02,.02),(415,398),1.2),
}
def rot(a):
    yaw,pit,rol=a
    f=np.array([-np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)])
    r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol)
    return np.array([c*r+s*u,-s*r+c*u,f])
def proj(p,X):
    d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; F=np.exp(p[6])
    return np.c_[W/2+F*d[:,0]/d[:,2],H/2-F*d[:,1]/d[:,2]]
keys=list(Q); PR=np.array([Q[k][0] for k in keys]); SG=np.array([Q[k][1] for k in keys]); UV=np.array([Q[k][2] for k in keys]); PS=np.array([Q[k][3] for k in keys])
def res(x):
    X=x[7:].reshape(-1,3); return np.r_[(x[6]-np.log(9000.))/.5,((X-PR)/SG).ravel(),((proj(x[:7],X)-UV)/PS[:,None]).ravel()]
best=None
for Ds in (60,120,200):
  for yaw in (70,90,110):
    for pit in (15,30,45):
      for rol in (-20,0,20):
        y=np.radians(yaw); p=np.radians(pit); d=np.array([-np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)])
        x0=np.r_[np.array([5.5,0,1.5])-Ds*d,y,p,np.radians(rol),np.log(75*Ds),PR.ravel()]
        try: s=least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.05),max_nfev=60)
        except Exception: continue
        if best is None or s.cost<best.cost: best=s
best=least_squares(res,best.x,x_scale=np.maximum(np.abs(best.x),.05),max_nfev=3000)
x=best.x; cam=x[:7]; X=x[7:].reshape(-1,3)
def ray(uv):
    F=np.exp(cam[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.]); return cam[:3],d@rot(cam[3:6])
if __name__=="__main__":
    print("chi2 %.1f"%(2*best.cost),"cam",np.round(cam[:3],1),np.round(np.degrees(cam[3:6]),1),"F",round(np.exp(cam[6])))
    for k,q,p0,a,u in zip(keys,X,PR,proj(cam,X),UV): print("  %-20s arm %.3f y %.3f z %.3f  shift mm %s  px resid %s"%(k,*q,np.round(1000*(q-p0),0),np.round(a-u,2)))
