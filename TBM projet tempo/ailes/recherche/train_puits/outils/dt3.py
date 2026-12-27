import numpy as np
from ri1 import load
from ri2 import zlow, LE, TE, hit
b=load("cam_dt2")
print("expected px of left outboard drain",np.round(b.proj(b.cam,[[5.262,-2.097,zlow(5.262,2.097)]])[0],1))
# leg door plane from hinge edge to lower corner
Yd=dict(zip(b.sk,b.Y))
top=Yd["leg door fwd top extreme"]; lo=Yd["leg door lower fwd corner"]
print("leg door",np.round(top,3),np.round(lo,3))
def plane_y(z,y0,z0,k): return y0+k*(z0-z)
def onplane(uv,y0,z0,k,side=1):
    P,d=b.ray(uv); P=np.array(P); d=np.array(d)
    # side*y = y0+k*(z0-z)
    # side*(P1+t d1) = y0+k*(z0-P2-t d2)
    t=(y0+k*(z0-P[2])-side*P[1])/(side*d[1]+k*d[2]); return P+t*d
k=(lo[1]-top[1])/(top[2]-lo[2]); print("leg door slope dy/dz %.3f -> %.1f deg outward at the foot"%(k,np.degrees(np.arctan(k))))
LD=[("top edge aft corner start",(2168,1394)),("top edge mid",(2220,1397.5)),("top edge fwd corner start",(2281,1403)),("fwd rounding 1",(2297,1411)),("fwd extreme",(2302.5,1425)),("fwd rounding 2",(2300,1438)),("fwd oblique start",(2292,1446)),("oblique mid",(2262,1467)),("oblique end",(2240,1481)),("kink",(2231.5,1497)),
    ("fwd edge mid",(2232,1560)),("lower fwd corner",(2233,1627)),("lower edge mid",(2170,1621)),("lower aft corner",(2110.5,1616)),("aft edge low",(2116,1560)),("aft edge step low",(2124,1498)),("aft edge step high",(2128,1493)),("aft edge up",(2137,1440)),("aft rounding",(2144,1412)),("aft rounding 2",(2153,1400))]
print("LEG DOOR (TBM 940, right side, deployed)")
for n,uv in LD:
    q=onplane(uv,top[1],top[2],k); print("  %-28s arm %.3f |y| %.3f z %.3f"%(n,*q))
lf=Yd["low door lower fwd corner"]; la=Yd["low door lower aft corner"]; fe=Yd["low door fwd extreme"]; ae=Yd["low door aft extreme"]
yl=np.mean([lf[1],la[1]]); zl=np.mean([lf[2],la[2]]); yu=np.mean([fe[1],ae[1]]); zu=np.mean([fe[2],ae[2]]); kk=(yl-yu)/(zu-zl)
print("low door slope dy/d(-z) %.3f"%kk)
for kk2 in (kk,0.0,k):
    print("LOW DOOR (deployed), plane y=%.3f at z=%.3f slope %.3f"%((yl+yu)/2,(zl+zu)/2,kk2))
    LO=[("lower fwd corner",(2211.5,1692.5)),("fwd edge 1",(2220,1679)),("fwd edge 2",(2227.5,1662)),("fwd extreme",(2230.5,1642)),("fwd edge at leg door",(2229,1628)),("lower edge mid",(2140,1688)),("lower aft corner virt",(2071,1684)),("aft edge 1",(2067,1665)),("aft extreme",(2066,1650)),("aft edge 2",(2069.5,1630)),("aft edge 3",(2075,1613)),("aft edge 4",(2083,1599)),("aft concave corner",(2096,1586)),("neck mid",(2101,1572)),("neck top aft",(2105,1557)),("neck top fwd (at leg door edge)",(2115.5,1557)),
        ("screw pair 1a",(2128,1638.5)),("screw 1b",(2134.7,1639)),("screw 2a",(2172.7,1642.5)),("screw 2b",(2179.5,1643)),("screw 3a",(2125.2,1661.5)),("screw 3b",(2131.6,1661.7)),("screw 4a",(2169.5,1664)),("screw 4b",(2175.8,1664.5))]
    for n,uv in LO:
        q=onplane(uv,(yl+yu)/2,(zl+zu)/2,kk2); print("  %-32s arm %.3f |y| %.3f z %.3f"%(n,*q))
