import numpy as np
from scipy.optimize import least_squares
from ri1 import load
from ri2 import zlow, LE, TE, hit
b=load("cam_ba_dt")
print("cam",np.round(b.cam[:3],1),np.round(np.degrees(b.cam[3:6]),1),"F",round(np.exp(b.cam[6])))
X=np.array([5.2,2.0,.3])
for d,n in ((np.array([1,0,0.]),'arm'),(np.array([0,1,0.]),'y'),(np.array([0,0,1.]),'z')):
    print("px per m",n,np.round(b.proj(b.cam,[X+d*.5])[0]-b.proj(b.cam,[X-d*.5])[0],1),"at left gear",np.round(b.proj(b.cam,[X*[1,-1,1]+d*.5])[0]-b.proj(b.cam,[X*[1,-1,1]-d*.5])[0],1))
def pair(n,r,l,g=(5.2,2.,.3)):
    r=np.array(r,float); l=np.array(l,float)
    f=lambda q: np.r_[b.proj(b.cam,[[q[0],q[1],q[2]]])[0]-r, b.proj(b.cam,[[q[0],-q[1],q[2]]])[0]-l]
    s=least_squares(f,g); print("  %-34s arm %.3f |y| %.3f z %.3f  resid %s"%(n,*s.x,np.round(f(s.x),1))); return s.x
print("right wing skin checks")
for n,uv in [("drain outboard of gear",(2160,1386)),("door top edge aft",(2168,1394)),("door top edge mid",(2220,1397.5)),("door top edge fwd",(2275,1402)),("door top fwd corner",(2302,1420))]:
    q=hit(b,uv,side=1); print("  %-28s arm %.3f |y| %.3f z %.3f"%(n,*q))
print("symmetric pairs")
P={}
P['leg lo fwd']=pair("leg door lower fwd corner",(2233,1627),(2348.5,2036.5))
P['low fwd']=pair("low door lower fwd corner",(2211.5,1692.5),(2325,2091))
P['low aft']=pair("low door lower aft corner (virt)",(2071,1684),(2187,2076))
P['low fext']=pair("low door fwd extreme",(2230.5,1642),(2342.5,2046))
P['low aext']=pair("low door aft extreme",(2066,1653),(2181.5,2048))
P['leg top']=pair("leg door fwd top extreme",(2302.5,1425),(2412.5,1828))
P['leg kink']=pair("leg door fwd edge kink",(2231.5,1498),(2345,1893))
P['tyre low']=pair("tyre lowest point",(2157,1740),(2263,2106))
