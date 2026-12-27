import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from scipy.optimize import least_squares
def charge(n):
    f,C,R,cx,cy,m=pickle.load(open(f"{sys.argv[1]}/{n}.pkl","rb")); c=Cam(2*cx,2*cy,m); c.f,c.C,c.R=f,C,R; return c
c=charge("980")
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3,10.9,11.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25,.12,.05])
bx=np.array([0,5.98,6.71,7.10,7.49,7.87,8.26,8.65,9.03,9.42,9.81,10.2,10.58,10.97,11.3]); bz=np.array([0,0.0,.05,.12,.20,.30,.41,.53,.66,.79,.92,1.05,1.17,1.29,1.38])
tx=np.array([0,7.2,8.36,10.32,11.3]); tz=np.array([1.62,1.616,1.588,1.54,1.42])
def Y(z,x):
    b,t=np.interp(x,bx,bz),np.interp(x,tx,tz); u=(z-b)/(t-b)*1.62 if x>6.5 else z
    return H(np.clip(u,0,1.62))*np.interp(x,xa,fa)/.96
def cote(p,x0=5.,z0=.9,off=0.):
    r=least_squares(lambda q:c.proj((q[0],-(Y(q[1],q[0])-off),q[1]))-np.array(p,float),[x0,z0]); x,z=r.x; return np.array([x,-(Y(z,x)-off),z]),np.abs(r.fun).max()
def plan(p,y=0.,x0=5.,z0=1.):
    r=least_squares(lambda q:c.proj((q[0],y,q[1]))-np.array(p,float),[x0,z0]); return np.array([r.x[0],y,r.x[1]])
def toit(p,x0=5.,y0=-.1):
    # peau du dessus : (x,y)->z
    zz=np.linspace(.9,1.62,400)
    def zt(x,y):
        hh=np.array([Y(z,x) for z in zz]); 
        return float(np.interp(-abs(y),-hh,zz))
    r=least_squares(lambda q:c.proj((q[0],q[1],zt(q[0],q[1])))-np.array(p,float),[x0,y0],diff_step=1e-3); x,y=r.x; return np.array([x,y,zt(x,y)]),np.abs(r.fun).max()
def L(titre,items,**k):
    print("==",titre); out={}
    for n,p in items:
        q,e=cote(p,**k); out[n]=q; print(f"  {n:34s} bras {q[0]:.3f}  y {q[1]:.3f}  Z {q[2]:.3f}"+("" if e<1 else f"  (ecart {e:.1f}px)"))
    return out
if __name__=="__main__" and True:
    L("issue de secours",[("haut AR (debut arrondi)",(1820,957)),("haut milieu",(1850,959)),("haut AV (fin arrondi)",(1890,962)),("coin haut AV",(1902,972)),("AR haut",(1780,1000)),("AR milieu",(1772,1050)),("AR bas",(1773,1110)),("coin bas AR",(1785,1168)),("bas AR",(1805,1190)),("bas milieu",(1840,1192.5)),("bas AV",(1872,1195.5)),("coin bas AV",(1886,1187)),("AV bas",(1888,1150)),("AV milieu",(1882,1070)),("AV haut",(1891,1005)),("fente poignee AR",(1842,970.5)),("fente poignee AV",(1860,971.5)),("petit repere goutte haut",(1843.5,985)),("petit repere goutte bas",(1843.5,992))],x0=5.7,z0=1.2)
    L("panneau de visite avant droit",[("coin haut AR",(2417,1268)),("haut vis 1",(2422,1267)),("vis h2",(2434,1264)),("vis h3",(2448,1264.5)),("vis h4",(2461,1265.5)),("vis h5",(2475,1266.5)),("vis h6",(2489,1267)),("vis h7",(2503,1269)),("coin haut AV",(2518,1276)),("vis AR 1",(2416,1280)),("vis AR 2",(2418,1297)),("vis AR 3",(2422,1314)),("vis AR 4",(2426,1331)),("vis AR 5",(2430.5,1348)),("vis AR 6",(2435,1364)),("vis AR 7",(2440,1381)),("vis AR 8",(2445.5,1397)),("vis AR 9",(2455,1412)),("vis bas 1",(2469,1422)),("vis bas 2",(2483,1424)),("vis bas 3",(2496,1425.5)),("vis bas 4",(2509,1427)),("vis bas 5",(2523,1428)),("vis bas 6",(2536.5,1429)),("vis bas 7",(2548,1426)),("vis AV 1",(2516,1280)),("vis AV 2",(2521,1296)),("vis AV 3",(2525.5,1314.5)),("vis AV 4",(2529.5,1333)),("vis AV 5",(2534,1349)),("vis AV 6",(2538.5,1366)),("vis AV 7",(2543.5,1382)),("vis AV 8",(2549,1399)),("vis AV 9",(2552.5,1415)),("bord bas",(2520,1432)),("bord AV bas",(2556,1412)),("trait cloison pare-feu haut",(2538,1280)),("trait cloison pare-feu milieu",(2550,1348)),("trait cloison pare-feu bas",(2570,1408)),("point laiton",(2536.5,1299)),("grosse vis blanche",(2572,1409)),("grille capot AR",(2576,1370)),("grille capot AV",(2606,1373))],x0=3.2,z0=.6)
    L("porte service oxygene (carenage : peau + 4 cm)",[("haut AR",(1741,1369)),("haut AV",(1767,1373)),("bas AR",(1739,1412)),("bas AV",(1767,1422)),("verrou",(1752.5,1404)),("etiquette",(1754,1386))],x0=6.,z0=.3,off=-.04)
    L("carenage aile : bord sup et vis (peau)",[("pointe AR",(1629,1341)),("bord sup milieu",(1740,1333)),("bord sup joint",(1922,1341)),("joint vertical bas",(1920,1420))]+[(f"vis {i+1}",p) for i,p in enumerate([(1648,1353),(1674,1352),(1702.5,1350),(1735.5,1349.5),(1771.5,1349.5),(1809.5,1350.5),(1822,1351),(1854.5,1352.5),(1888,1355),(1921,1355.5),(1925.5,1355.5),(1966,1359)])],x0=6.,z0=.4)
