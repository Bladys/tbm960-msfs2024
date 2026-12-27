import numpy as np
from scipy.optimize import least_squares
from ri1 import load
from ri2 import zlow, hit
b=load("cam_bn")
def pair(n,l,r,g=(5.0,2.,.8)):
    l=np.array(l,float); r=np.array(r,float)
    f=lambda q: np.r_[b.proj(b.cam,[[q[0],-q[1],q[2]]])[0]-l, b.proj(b.cam,[[q[0],q[1],q[2]]])[0]-r]
    s=least_squares(f,g); print("  %-36s arm %.3f |y| %.3f z %.3f  resid px %s  (skin z %.3f)"%(n,*s.x,np.round(f(s.x),1),zlow(s.x[0],s.x[1]))); return s.x
print("check on known pairs")
pair("drain near root",(1849,1325.5),(1459.5,1495),(4.66,.8,.98))
pair("LE root",(1772.5,1291),(1414,1448.5),(4.4,.8,1.))
print("gear")
pair("arm end where it meets the skin",(2168,1195),(1246,1594))
pair("arm lower end on strut",(2205,1268),(1318,1678))
pair("leg door fwd top",(2183,1195),(1209,1618))
pair("leg door kink",(2230,1287),(1245,1705))
pair("leg door lower fwd corner",(2221.5,1390),(1214.5,1830))
pair("lower collar of strut (chrome end)",(2212,1335),(1327,1706))
def ony(uv,y,side):
    P,d=b.ray(uv); t=(side*y-P[1])/d[1]; return P+t*d
print("leg door outer face, left, on plane |y|=2.08 -> 2.12")
for n,uv in [("top fwd",(2183,1195)),("top edge fwd",(2193,1184)),("top edge mid",(2240,1206)),("top aft",(2280,1228)),("aft edge up",(2292,1250)),("aft edge mid",(2297,1300)),("seam fwd",(2228,1320)),("seam aft",(2302,1360)),("lower aft corner",(2304,1440)),("lower fwd corner",(2221.5,1390)),("kink",(2230,1287))]:
    for y in (2.08,2.12):
        q=ony(uv,y,-1); print("  %-16s y %.2f: arm %.3f z %.3f"%(n,y,q[0],q[2]),end=" ")
    print()
