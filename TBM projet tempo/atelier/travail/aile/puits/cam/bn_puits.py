import numpy as np
from scipy.optimize import least_squares
from ri1 import load
from ri2 import zlow, LE, TE, hit
b=load("cam_bn")
def show(t,L,side):
    print(t)
    for n,uv in L:
        q=hit(b,uv,side=side); a,y=q[0],abs(q[1]); print("  %-40s arm %.3f |y| %.3f z %.3f | a %.1f x %.1f"%(n,a,y,q[2],43.25-a/.0254,y/.0254))
L=[("pocket inboard extreme",(1909,1352)),("pocket 2",(1916,1333)),("pocket 3",(1932,1318)),("pocket 4",(1960,1305)),("pocket top flat start",(1990,1301)),("pocket top, seam corner",(2016,1300)),
 ("pocket aft-inb",(1914,1371)),("pocket bottom-left",(1935,1387)),("pocket bottom",(1955,1394)),("pocket bottom 2",(1985,1396)),("pocket 5",(2025,1385)),("pocket 6",(2055,1370)),("pocket 7",(2072,1355)),("pocket end aft",(2080,1346)),
 ("trough fwd edge start",(2030,1296)),("trough fwd edge mid",(2085,1273)),("trough fwd edge end",(2140,1249)),("trough corner",(2146,1243)),("trough fwd side low",(2147,1225)),("trough fwd side high",(2147,1202)),("trough fwd rounding",(2152,1192)),("trough front top",(2165,1187)),("trough front outboard",(2180,1187)),
 ("trough aft edge from pocket",(2078,1346)),("aft edge step 1",(2098,1339)),("aft edge step 2",(2112,1343)),("aft edge 3",(2140,1332)),("aft edge 4",(2165,1319)),("aft edge 5",(2190,1308)),
 ("dark cavity inboard end top",(2065,1306)),("dark cavity inboard end",(2066,1318)),
 ("door outer edge aft corner",(2287,1231)),("door outer edge fwd corner",(2196,1184))]
show("LEFT wing TBM 850",L,-1)
R=[("pocket fwd extreme",(1420,1552)),("pocket fwd rounding",(1425,1541)),("pocket 2",(1440,1533)),("pocket 3",(1465,1528)),("pocket 4",(1500,1528)),("pocket 5",(1548,1542)),("pocket 6",(1575,1555)),("pocket inboard",(1583,1571)),("pocket 7",(1576,1585)),("pocket 8",(1555,1594)),("pocket aft",(1530,1597)),("pocket aft 2",(1505,1597)),
 ("trough fwd edge from pocket",(1424,1565)),("fwd edge 2",(1390,1576)),("fwd edge 3",(1355,1592)),("fwd edge bend",(1335,1599)),("fwd edge 4",(1310,1599)),("fwd edge 5",(1280,1595)),("fwd edge 6",(1250,1591)),("fwd outboard end",(1235,1593)),
 ("aft edge step inboard",(1490,1601)),("aft edge step tip",(1500,1611)),("aft edge 2",(1460,1622)),("aft edge 3",(1415,1638)),("aft edge step",(1400,1633)),("aft edge 4",(1370,1649)),("aft edge outboard end",(1345,1662)),
 ("arm end at skin",(1237,1595)),("door bracket end",(1254,1603)),("strut top at skin",(1325,1604)),("rear post top",(1322,1605))]
show("RIGHT wing TBM 850",R,1)
# circle fit on pocket points (left)
pts=np.array([hit(b,uv,side=-1)[:2] for n,uv in L[:14]]); pts[:,1]=-pts[:,1]
f=lambda q: np.hypot(pts[:,0]-q[0],pts[:,1]-q[1])-q[2]
s=least_squares(f,(5.06,1.04,.25)); print("left pocket circle",np.round(s.x,3),"resid mm",np.round(1000*f(s.x),0))
pts=np.array([hit(b,uv,side=1)[:2] for n,uv in R[:12]])
s=least_squares(f,(5.06,1.04,.25)); print("right pocket circle",np.round(s.x,3),"resid mm",np.round(1000*f(s.x),0))
