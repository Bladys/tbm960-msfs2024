import numpy as np
exec(open("kar_tri3.py",encoding="utf8").read().split('g=(G,')[0])
def P(b,X,m=False):
    X=np.array(X,float).copy()
    if m: X[1]*=-1
    return b.proj(b.cam,X)[0]
print("RIAT inner edge points seen in D-FBNV (mirrored) and g42")
for a,y,z in ((6.461,.409,1.029),(6.579,.421,1.047),(6.715,.434,1.074),(6.820,.455,1.096),(6.934,.509,1.111)):
    print("  ",a,y,z,"D-FBNV",np.round(D.proj(D.cam,(a,y,z))[0],1),"g42",np.round(G.proj(G.cam,(a,-y,z))[0],1))
DU=np.array([(1637,1463),(1672.4,1454.6),(1690.1,1451.6),(1700.2,1450.1),(1720.4,1447.4),(1739.8,1445.4),(1760,1443.7),(1780.2,1442),(1799.6,1440.5),(1819.8,1440.1),(1840,1439.6),(1869.5,1439.5),(1899.8,1439)])
DL=np.array([(1670.7,1474.8),(1680.8,1476.9),(1690.1,1478.7),(1700.2,1482.1),(1710.3,1483.6),(1720.4,1485.3),(1739.8,1489.5),(1760,1495.1),(1780.2,1499.3),(1800.4,1503.1),(1819.8,1507.2),(1840,1512.2),(1860.2,1516.9),(1879.6,1520.8),(1899.8,1525.4)])
fDU=PchipInterpolator(DU[:,0],DU[:,1]); fDL=PchipInterpolator(DL[:,0],DL[:,1])
RU=[(3140,2585),(3180,2585.4),(3200,2585.6),(3240,2586.4),(3260,2586.8),(3301,2588.4),(3320,2590.5),(3340,2592.5),(3360,2595),(3380,2598),(3400,2600.5),(3420,2603.5),(3440,2607),(3460,2611.5),(3480,2616),(3493,2621),(3505.6,2628),(3511,2637),(3508,2645),(3494.7,2654.4)]
def solve(uv,f,a,b):
    out=[]
    def g(y):
        Q=R.aty(uv,y); q=D.proj(D.cam,(Q[0],-Q[1],Q[2]))[0]
        return (q[1]-float(f(q[0]))) if a<=q[0]<=b else np.nan
    ys=np.linspace(-.85,-.30,111); v=[g(y) for y in ys]
    for i in range(110):
        if np.isfinite(v[i]) and np.isfinite(v[i+1]) and v[i]*v[i+1]<0: y=brentq(g,ys[i],ys[i+1]); out.append(R.aty(uv,y))
    return out
print("upper edge: RIAT ray x D-FBNV curve -> (arm,y,z), then where it falls in g42")
for uv in RU:
    for Q in solve(uv,fDU,DU[0,0],DU[-1,0]): print("  ",uv,np.round(Q,3),"g42",np.round(G.proj(G.cam,Q)[0],1))
print("D-FBNV screws against RIAT screws")
for u,w in (((1723.8,1461.5),(3458,2627.5)),((1780.2,1454.5),(3390,2614.5))):
    X,e=tri([(D,u,True),(R,w,False)]); print("  ",np.round(X,3),np.round(e,0))
