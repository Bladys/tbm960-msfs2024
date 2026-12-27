import numpy as np, importlib.util, io, contextlib
s=importlib.util.spec_from_file_location("b","ba_hf.py"); b=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
def ht(z): return np.interp(z,[2.45,2.6,2.9,3.1,3.5,3.85,4.12,4.35],[.10,.095,.084,.084,.071,.052,.046,.044])
def fin(uv,k=1.0):
    y=.07
    for _ in range(40): q=b.aty(uv,y); y=k*ht(q[2])
    return q
def hw(arm): return np.interp(arm,[6.0,6.875,7.52,8.04,8.56,8.86,9.33,9.92,10.01],[.677,.662,.58,.51,.44,.40,.31,.222,.190])
def fus(uv,k):
    a=8.5
    for _ in range(80): q=b.aty(uv,k*hw(a)); a=.5*a+.5*q[0]
    return q
def show(n,q): print("  %-36s arm %.3f y %.3f z %.3f"%(n,*q))
def ata(uv,a): P,d=b.ray(uv); t=(a-P[0])/d[0]; return P+t*d
print("ice detector panel (right side of the fin)")
c=fin((1955.5,1278)); show("panel centre",c)
for n,uv in (("panel L",(1936,1280)),("panel R",(1976,1276)),("panel T",(1957,1250)),("panel B",(1953,1306))): show(n,fin(uv))
for n,uv in (("body base R edge",(1963,1277)),("body L edge",(1948,1279)),("body top",(1955,1267)),("body bottom",(1954,1290))): show(n+" (on skin)",fin(uv)); show(n+" at centre arm",ata(uv,c[0]))
show("rod tip at centre arm",ata((1937,1276),c[0]))
for n,uv in (("screw",(1949,1258)),("screw",(1966,1258)),("screw",(1959,1262.5)),("screw",(1972,1276)),("screw",(1946,1290)),("screw",(1958,1294)),("screw",(1945,1299))): show(n,fin(uv))
print("rudder round panel"); 
for n,uv in (("L",(1968.5,1574)),("R",(1993.5,1566)),("T",(1981,1549)),("B",(1981,1588)),("screw",(1973,1557.5)),("screw",(1984,1554)),("screw",(1992,1567)),("screw",(1970,1575)),("screw",(1977,1588))): show(n,fin(uv,.8))
print("tab"); show("tab hinge top fitting",fin((1917,1564),.4)); show("tab hinge low",fin((1986.5,1789),.5)); show("screw near hinge 1",fin((1945,1639),.55)); show("screw near hinge 2",fin((1955,1671),.55))
print("VOR (R)")
for y in (.18,.20,.21,.22): show("rear tip y=%.2f"%y,b.aty((1937.6,1406.5),y)); 
for n,uv in (("root nose",(2057,1401)),("foot screw 1",(2006,1411)),("foot screw 2",(2025,1408)),("foot front",(2046,1408)),("foot rear",(1983,1412))): show(n,b.aty(uv,.06))
print("whip"); 
for y in (.18,.20,.22,.24): show("tip y=%.2f"%y,b.aty((2375,1618),y))
for n,uv in (("foot front",(2482,1736)),("foot rear",(2449,1741)),("cone top",(2447,1703))): show(n,b.aty(uv,.22))
print("fillet screws 10+"); show("s",b.aty((2535,1727),.075))
print("ELT + static")
for k in (.93,.97):
    for n,uv in (("tri tip",(2245.6,1876)),("tri TL",(2239.6,1860)),("tri TR",(2255.5,1860)),("door L",(2224,1865)),("door R",(2261,1850)),("door T",(2245,1841)),("door B",(2238,1888)),("static",(2204.8,1960))): show(n+" k%.2f"%k,fus(uv,k))
print("plate R"); show("plate",b.aty((2006,1886),.18)); show("plate L",b.aty((1999,1886),.18)); show("plate R",b.aty((2013,1886),.18)); show("T",b.aty((2006,1879),.18)); show("B",b.aty((2006,1893),.18))
print("tail cone joint right",b.aty((1943.5,1910),.16),b.aty((1946,1931),.10))
print("stab root R screw row"); 
for uv in ((2009,1831),(2001,1870),(1977,1872),(1960,1880)): show(str(uv),b.aty(uv,.2))
