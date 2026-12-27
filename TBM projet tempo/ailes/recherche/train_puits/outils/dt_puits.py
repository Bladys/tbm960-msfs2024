import numpy as np
from scipy.optimize import least_squares
from ri1 import load
from ri2 import zlow, hit
b=load("cam_dt2")
P=[("trough fwd edge at door",(2262,1470)),("",(2269,1488)),("",(2277,1505)),("junction trough/pocket",(2283,1512)),("pocket",(2300,1518)),("pocket",(2315,1525)),("pocket",(2326,1534)),("pocket fwd",(2333.5,1546)),("pocket",(2333,1555)),("pocket",(2325,1561)),("lip",(2310,1567)),("lip",(2290,1573)),("lip",(2270,1576)),("root seam",(2300,1583)),("root seam",(2400,1585)),("drain",(2388,1576))]
C=[]
for n,uv in P:
    q=hit(b,uv,side=1); print("  %-26s %s arm %.3f |y| %.3f z %.3f | a %.1f x %.1f"%(n,uv,q[0],abs(q[1]),q[2],43.25-q[0]/.0254,abs(q[1])/.0254))
    if n.startswith(("pocket","lip")): C.append((q[0],abs(q[1])))
C=np.array(C); f=lambda p: np.hypot(C[:,0]-p[0],C[:,1]-p[1])-p[2]
s=least_squares(f,(5.06,1.04,.25)); print("circle",np.round(s.x,3),"resid mm",np.round(1000*f(s.x),0))
X=np.array([5.0,1.3,1.0])
for n,d in (('arm',(1,0,0)),('|y|',(0,1,0)),('z',(0,0,1))): print("px/m",n,np.round(b.proj(b.cam,[X+.5*np.array(d)])[0]-b.proj(b.cam,[X-.5*np.array(d)])[0],1))
