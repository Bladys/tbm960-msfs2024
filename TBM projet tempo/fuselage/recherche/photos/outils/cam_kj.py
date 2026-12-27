# Camera of the N90KJ right-side photo (mirrored, so it reads as a left view); then right-skin stations. Frame X aft of nose tip, Y outboard (right side), Z up in the render attitude
import numpy as np, importlib.util, os
from scipy.optimize import least_squares
D=os.path.dirname(os.path.abspath(__file__))
def load(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(D,n+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
cp=load("cam_photo"); an=load("angles")
cx,cy=3400,2267.5; zF=float(cp.zF[2]); zG=float(cp.zG[2])
ctl=[("nose tip",(0,0,0),(186,2420),10),("fin TE top",(10.63,0,2.69),(6552,918),12),("horn joint top",(9.99,0,2.69),(6170,915),12),("horn rear corner",(10.23,0,2.465),(6335,1052),12),("horn front low",(9.86,0,2.475),(6090,1045),14),("boot low front",(8.40,0,1.27),(5200,1745),15),
 ("tailplane tip TE",(10.30,2.46,zF),(6648,2004),25),("winglet TE tip",(5.115,6.41,zG),(3239,2059),45),("far main hub",(4.555,-1.87,"zm"),(2985,3053),20),("nose hub",(1.69,0.10,"zn"),(1240,3137),20)]
near=("near main wheel x",(4.555,1.98),2880,20)
def res(p,full=False):
    e=[]
    for n,P,uv,sg in ctl:
        P=[p[7] if v=="zm" else p[8] if v=="zn" else v for v in P]; q=cp.proj(P,p[:3],p[3],p[4],p[5],p[6],cx,cy); e.append((n,q[0]-uv[0],q[1]-uv[1],sg))
    q=cp.proj([near[1][0],near[1][1],p[7]],p[:3],p[3],p[4],p[5],p[6],cx,cy); e.append((near[0],q[0]-near[2],0.0,near[3]))
    if full: return e
    return np.array([v for n,a,b,s in e for v in (a/s,b/s)]+[(p[6]-14500)/2500,(p[7]+1.1)/.3,(p[8]+1.1)/.3])
best=None
for y0 in (20,24,28):
    for yw in (-0.05,0,0.05):
        r=least_squares(res,[5,y0,0,yw,0,0,14500,-1.1,-1.1],loss="soft_l1",x_scale=[1,1,1,.05,.05,.05,1000,.1,.1],max_nfev=5000)
        if best is None or r.cost<best.cost: best=r
p=best.x; J=best.jac; dof=J.shape[0]-J.shape[1]; cov=np.linalg.pinv(J.T@J)*max(1,2*best.cost/dof)
print("cost %.2f camera X %.2f Y %.2f Z %.2f | yaw %.2f pitch %.2f roll %.2f | f %.0f (70 mm resized 13222, cropped 15929) | hub z main %.3f nose %.3f"%(best.cost,*p[:3],*np.degrees(p[3:6]),p[6],p[7],p[8])); print("1-sigma",np.sqrt(np.diag(cov))[:7].round(3))
for n,a,b,s in res(p,True): print("   %-20s dx %+6.1f dy %+6.1f px (tol %d)"%(n,a,b,s))
np.save(os.path.join(D,"cam_kj.npy"),p); cam=an.Cam(p[:7],cx,cy)
W=np.array([[0.10,.149],[.2,.246],[.3,.33],[.7,.567],[1.5,1.081],[1.6,1.125],[1.75,1.191],[2,1.265],[2.25,1.292],[2.5,1.309],[2.75,1.331],[3,1.34],[3.25,1.344],[3.4,1.344],[5.75,1.34],[6,1.296],[6.25,1.265],[6.5,1.217],[6.75,1.169],[7,1.116],[7.25,1.054],[7.5,.993],[7.75,.918],[8,.839],[8.25,.76],[8.5,.677],[8.75,.598],[9,.514],[9.25,.431]])
hw=lambda X: np.interp(X,W[:,0],W[:,1])/2
def skin(x,y,k=1.0):
    X=5.
    for _ in range(12): q=cam.planeY(x,y,k*hw(X)); X=q[0]
    return q
F=[("front cowl seam mid",1063,2450,1),("front cowl seam top",1093,2225,.55),("rear cowl seam mid",1605,2450,1),("rear seam top",1650,2188,.4),("flat latch 1 front",1100,2487,1),("flat latch 1 rear",1164,2487,1),("vertical latch",1329,2500,1),("flat latch 2 front",1498,2501,1),("flat latch 2 rear",1564,2501,1),
 ("panel 32 screws: front edge",1638,2480,1),("panel: rear edge",1890,2480,1),("panel: top edge",1764,2332,.9),("panel: bottom edge",1764,2630,.97),("white bar front end",1640,2762,.8),("white bar rear end",1869,2766,.8),
 ("windshield front base",1995,2145,.55),("windshield lower middle",2125,2205,.85),("windshield top front",2396,1956,.45),("windshield top rear corner",2456,2000,.7),("frame V point",2105,2295,.97),
 ("side window front corner",2245,2215,.9),("side window bottom front",2276,2289,.96),("side window rear low",2695,2209,.93),("side window rear top",2701,2040,.78),("side window top front",2511,2028,.76),("window frame line rear",2735,2150,.88),("frame line low front",2276,2320,.98),("frame line low rear",2729,2245,.95),
 ("exit front edge",3145,2150,.93),("exit rear edge",3429,2150,.93),("exit top edge",3300,1970,.66),("exit bottom edge",3300,2341,1),("exit window centre",3296,2146,.93),("exit placard centre",3291,1997,.7),
 ("window 3 centre",3666,2157,.93),("window 4 centre",4037,2167,.93),
 ("root fairing tip",4043,2724,.9),("oxygen door front low",3560,2789,1.05),("oxygen door rear top",3652,2700,1.05),("fairing screw 1",3329,2643,1.05),("fairing screw 8",3969,2730,.95),
 ("grille front low",4748,2604,.9),("grille rear top",4922,2480,1),("ELT door front",5095,2200,.95),("ELT door rear",5191,2200,.95),("ELT door bottom",5143,2236,1),("static port",5242,2359,.95),("data plate front",5808,2228,.9),("data plate rear",5868,2228,.9),
 ("ventral fin front top",4648,2707,.45),("ventral fin front low",4704,2786,.6),("ventral fin rear low",5451,2589,.8),("ventral fin rear top",5497,2500,.6),("ventral fin joint top",5257,2538,.7),("ventral fin joint low",5290,2635,.8),("belly white pad front",4548,2722,0),("belly white pad rear",4614,2718,0),
 ("belly small blade front",2202,2796,0),("belly small blade rear",2266,2796,0),("belly trapezoid 1 front",3449,2868,0),("belly trapezoid 1 rear",3486,2868,0),("belly trapezoid 2 front",3746,2830,0),("belly trapezoid 2 rear",3831,2830,0),("belly big blade front",4050,2797,0),("belly big blade tip",4295,2935,0),
 ("roof blade front",2793,1888,0),("roof blade rear",2837,1892,0),("roof blade top",2815,1837,0),("roof disc 1 front",2947,1895,0),("roof disc 1 rear",3014,1897,0),("roof block front",3335,1912,0),("roof block rear",3399,1914,0),("roof block top",3367,1867,0),("roof disc 2 front",3716,1928,0),("roof disc 2 rear",3766,1930,0),("COM base front",3900,1942,0),("COM base rear",3990,1946,0),("COM top rear (blade)",4050,1798,0),("COM rod end",4157,1798,0),("dorsal fairing start",4191,1950,0),("whip base",4750,1990,-.25),("whip tip",4893,1803,-.25),("ice detector front",5788,1366,.1),("ice detector rod end",6012,1366,.3)]
for n,x,y,k in F:
    q=skin(x,y,k); print("  %-30s X %.3f  Y %.3f  Z %+.3f"%(n,*q))
s=[cam.planeY(x,2546,.63*0.98)[0] for x in (4660,5000)]
a=skin(5229,2359,.95); b=skin(5255,2359,.95); print("static port diameter %.3f m"%(b[0]-a[0])); a=skin(5242,2355,.95); b=skin(5242,2363,.95); print("static holes spacing %.3f m"%(a[2]-b[2]))
