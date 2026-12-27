import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import verin_fit as V
from scipy.optimize import least_squares
from ri2 import zlow
c,b,nb,m,TP=V.c,V.b,V.nb,V.m,V.TP
from verin_fit import act,ldist,pb
# where do the image axes of N850BN point?  px per 0.1 m
for side,P0 in (("left",np.array([5.27,-1.5,1.07])),("right",np.array([5.27,1.5,1.07]))):
    q=pb([P0])[0]; print(side,"ref px",np.round(q,1),*["d%s +0.1m -> %s"%(n,np.round(pb([P0+.1*np.array(d)])[0]-q,1)) for n,d in (("arm",(1,0,0)),("|y|",(0,-1 if side=="left" else 1,0)),("z",(0,0,1)))])
# sight-line intersections with the plane z = za + slope*(|y|-1.2), slope from the CAD: rod falls about .04 m over .7 m
def plane(uv,side,z0,sl):
    P,d=b.ray(uv); P=np.array(P); d=np.array(d)
    # z = z0+sl*(side*y-1.2)
    t=(z0-sl*1.2+sl*side*P[1]-P[2])/(d[2]-sl*side*d[1]); return P+t*d
print("points of the actuator on the plane z=1.080 at |y| 1.2, falling 0.05 per m of |y|")
R=[("R gland",(1399,1633)),("R rod mid",(1372,1644)),("R rod at strut",(1347,1655)),("R bronze outboard",(1436,1618)),("R bronze mid",(1450,1611)),("R bronze inboard end",(1463,1604)),("R aft tooth of opening",(1500,1610)),("R edge at gland",(1409,1639))]
L=[("L gland?",(2168,1313)),("L rod mid",(2183,1319)),("L rod at strut",(2198,1326)),("L bronze outboard",(2148,1309)),("L bronze mid",(2133,1314)),("L bronze inboard",(2120,1319)),("L grey body",(2112,1322)),("L bright box",(2098,1330)),("L light spot 1",(2110,1304)),("L light spot 2",(2162,1285)),("L light tube 1 top",(2107,1266)),("L light tube 1 foot",(2130,1295)),("L light tube 2 top",(2163,1239)),("L light tube 2 foot",(2178,1256))]
for n,uv in R+L:
    s=1 if n[0]=="R" else -1
    out=[]
    for dz in (-.04,0,.04):
        q=plane(uv,s,1.08+dz,-.05); out.append("arm %.3f |y| %.3f z %.3f"%(q[0],abs(q[1]),q[2]))
    print("  %-24s"%n," || ".join(out))
