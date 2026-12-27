import numpy as np, importlib.util, io, contextlib
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
H=load("ba_hf"); G=load("ba_pg")
def ht(z): return np.interp(z,[2.45,2.6,2.9,3.1,3.5,3.85,4.12,4.35],[.10,.095,.084,.084,.071,.052,.046,.044])
def fin(b,uv):
    y=.07
    for _ in range(40): q=b.aty(uv,y); y=ht(q[2])
    return q
def tri(l):
    A=np.zeros((3,3)); B=np.zeros(3)
    for b,uv in l:
        P,d=b.ray(uv); d=d/np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A+=M; B+=M@P
    X=np.linalg.solve(A,B)
    return X,[float(np.linalg.norm(np.cross(X-b.ray(uv)[0],b.ray(uv)[1]/np.linalg.norm(b.ray(uv)[1])))) for b,uv in l]
def show(n,q,e=None): print("  %-44s arm %.3f y %.3f z %.3f %s"%(n,*q,"" if e is None else "miss "+" ".join("%.1f mm"%(1000*x) for x in e)))
print("PANEL on N961PG")
for n,uv in (("body centre on skin",(1394.3,1162.3)),("panel right edge",(1418.3,1151.9)),("panel bottom",(1386,1196)),("panel right lower",(1418.3,1175)),("screw",(1407.5,1137.6)),("screw",(1387,1137.6)),("screw",(1398.8,1143.2)),("screw",(1415,1160.2)),("screw",(1381.8,1175.7)),("screw",(1381.4,1187.4))): show(n,fin(G,uv))
print("TRIANGULATION F-HAHF + N961PG")
for n,a,b in (("rod tip",(1937,1276),(1370.7,1161.4)),("strut centre as seen",(1955,1279),(1393.5,1162.5)),("panel right edge",(1976,1276),(1418.3,1160)),("VOR rear tip",(1937.6,1406.5),None),("mid slot",(2010,1577),(1465,1522))):
    if b is None: continue
    X,e=tri([(H,a),(G,b)]); show(n,X,e)
print("SUN from VOR blade shadow, N961PG")
C=np.array([9.989,.210,3.582]); D=np.array([10.262,.210,3.573])
for n,P,uv,sh in (("front corner",C,(1522,1308),(1547,1509.5)),("rear corner",D,None,(1492.7,1545.7))):
    S=fin(G,sh); v=S-P; v/=np.linalg.norm(v); show(n+" shadow",S); print("     sun ray dir",np.round(v,3), "elev %.1f"%np.degrees(np.arcsin(-v[2])))
print("  check: outer front corner seen at",np.round(G.proj(G.cam,C)[0],1)," rear corner",np.round(G.proj(G.cam,D)[0],1))
S=fin(G,(1547,1509.5)); v=S-C; v/=np.linalg.norm(v)
def fromshadow(sh,uv):
    S=fin(G,sh); P,d=G.ray(uv); d=d/np.linalg.norm(d)
    # closest points of line S - t v and P + s d
    M=np.c_[-v,-d]; t=np.linalg.lstsq(M,P-S,rcond=None)[0]; a=S-t[0]*v; b=P+t[1]*d
    return (a+b)/2,np.linalg.norm(a-b)
for n,sh,uv in (("rod tip",(1419.2,1264),(1370.7,1161.4)),):
    X,e=fromshadow(sh,uv); show(n+" by shadow",X,[e])
for n,sh in (("strut end shadow left",(1400.7,1233)),("strut end shadow right",(1417,1227.8)),("rod tip shadow",(1419.2,1264))):
    S=fin(G,sh); show(n+" on skin",S)
    for yy in (.10,.12,.14,.16,.18): 
        t=(yy-S[1])/(-v[1]); show("     caster if |y|=%.2f"%yy,S-t*v)
