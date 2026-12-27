import numpy as np
from ri1 import load
from ri2 import zlow, hit
b=load("cam_ba_ri")
X=np.array([5.1,-1.5,1.05])
for n,d in (('arm',(1,0,0)),('|y| outboard',(0,-1,0)),('z',(0,0,1))): print("RIAT px/m",n,np.round(b.proj(b.cam,[X+.5*np.array(d)])[0]-b.proj(b.cam,[X-.5*np.array(d)])[0],1))
def ony(uv,y):
    P,d=b.ray(uv); t=(-y-P[1])/d[1]; return P+t*d
print("points of the closed leg door: position along the ray for several |y|")
for n,uv in [("inboard fwd corner",(2597,2649)),("inboard edge mid",(2670,2644)),("inboard aft corner",(2741,2637)),("aft step",(2697,2535)),("aft edge above step",(2680,2503)),("S corner fwd",(2575,2545)),("outer edge aft",(2630,2447)),("outer edge fwd",(2480,2459))]:
    q=hit(b,uv); print("  %-20s skin hit arm %.3f |y| %.3f z %.3f ::"%(n,q[0],-q[1],q[2]),end=" ")
    for y in (-q[1]+.05,-q[1]+.10,-q[1]+.13):
        r=ony(uv,y); print(" |y| %.3f arm %.3f z %.3f (%.0f mm vs skin)"%(y,r[0],r[2],1000*(r[2]-zlow(r[0],y))),end=";")
    print()
