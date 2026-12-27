# Absolute camera of the N2PD door photograph (1X7A4211, 33 mm) from points already measured on two TBM 960s, then the stairs in the same frame
import numpy as np, importlib.util, os
from scipy.optimize import least_squares
D=os.path.dirname(os.path.abspath(__file__))
def load(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(D,n+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
an=load("angles"); cx,cy=1920,2880; f0=33/36*5760
ctl=[("left window 2 centre",(5.19,.635,.518),(648,2258),25),("right exit window centre",(5.185,-.63,.524),(1662,2385),35),("right window 3 centre",(5.79,-.62,.516),(2363,2365),35),
     ("belly blade rod, aft end",(6.88,0,-.753),(3790,4558),35),("front strut, fuselage end",(5.49,.485,.72),(1240,1935),45),("aft strut, fuselage end",(6.50,.58,.29),(2922,2625),60),
     ("rail pivot",(5.48,.635,.24),(1120,2730),45),("rail tip",(5.47,1.025,-.06),(520,3310),60)]
P=np.array([c[1] for c in ctl],float); U=np.array([c[2] for c in ctl],float); S=np.array([c[3] for c in ctl],float)
def proj(P,p):
    r,u,w=an.basis(*p[3:6]); d=P-p[:3]; z=d@w; z=np.where(z<1e-3,1e-3,z); return np.c_[cx+p[6]*(d@r)/z,cy-p[6]*(d@u)/z]
def R(p): return np.append(((proj(P,p)-U)/S[:,None]).ravel(),(p[6]-f0)/60)
best=None
for x in (6,7,8):
    for y in (3,4,5):
        for yw in (-.5,-.2,.1):
            r=least_squares(R,[x,y,.3,yw,0,0,f0],loss="soft_l1",x_scale=[1,1,.5,.2,.1,.1,100],max_nfev=500)
            if best is None or r.cost<best.cost: best=r
p=best.x; e=proj(P,p)-U
J=best.jac; cov=np.linalg.pinv(J.T@J)*max(1,2*best.cost/max(1,J.shape[0]-7)); print("camera X %.2f Y %.2f Z %.2f yaw %.1f pitch %.1f roll %.1f f %.0f (nominal %.0f) cost %.2f, 1-sigma position %s m"%(*p[:3],*np.degrees(p[3:6]),p[6],f0,best.cost,np.sqrt(np.diag(cov))[:3].round(2)))
for c,q in zip(ctl,e): print("   %-28s %+5.0f %+5.0f px"%(c[0],*q))
cam=an.Cam(p,cx,cy); np.save(os.path.join(D,"cam_n2pd.npy"),p)
print("sill: X where the strings cross, for Y = .62/.66/.70")
for n,xy in (("front string outer edge",(1217.5,3902.5)),("front string inner edge",(1252.5,3920)),("aft string inner edge",(1849,4002.5)),("aft string outer edge",(1900,3975)),("pin 1 (behind the top step)",(1535,3885)),("pin 2",(2085,3945)),("pin 3",(2690,4005)),("polished sill plate front end",(1195,3870)),("polished sill plate aft end",(2880,4035)),("opening aft lower corner",(2965,4060)),("hinge shaft front end",(1232,3861)),("hinge shaft aft cap",(1998,3950))):
    print("   %-32s"%n+"  ".join("X %.3f Z %+.3f"%tuple(cam.planeY(*xy,Y)[[0,2]]) for Y in (.62,.66,.70)))
Xf=cam.planeY(1235,3911,.70)[0]; Xa=cam.planeY(1870,3990,.70)[0]; print("string planes: front %.3f aft %.3f spacing %.3f"%(Xf,Xa,Xa-Xf))
for dn,Xf_,Xa_ in (("as found",Xf,Xa),("3 cm wider",Xf-.015,Xa+.015)):
    print("--",dn)
    for n,xy,X in (("front string, corner of the bend",(1217.5,3902.5),Xf_),("aft string, corner of the bend",(1870,3975),Xa_),("middle tread nosing, front",(1033.1,4444.2),Xf_+.01),("middle tread nosing, aft",(1629.7,4545.7),Xa_-.02),("middle tread rear, front",(1213.6,4347.1),Xf_+.01),("middle tread rear, aft",(1738.1,4434.2),Xa_-.01),
        ("bottom tread nosing, front",(749.6,5126.7),Xf_+.01),("bottom tread nosing, aft",(1384.1,5271.0),Xa_-.02),("bottom tread rear, front",(1009.9,4950),Xf_+.01),("bottom tread rear, aft",(1565.8,5070.9),Xa_-.01),
        ("middle pivot, front",(1191,4343.3),Xf_+.01),("middle pivot, aft",(1746,4419),Xa_-.01),("bottom pivot, front",(1018.7,4867.2),Xf_+.01),("bottom pivot, aft",(1615.9,4987.6),Xa_-.01),("aft link upper pivot",(1662.9,4565.8),Xa_-.01),("aft link lower pivot",(1520.6,5205),Xa_-.01),("roller",(1671,5001.3),Xa_+.02),("front string lower end",(888,4765),Xf_),("aft string lower end",(1612,4935),Xa_),("cross plate, front lower",(958,4722),Xf_+.01),("cross plate, aft lower",(1590,4843),Xa_-.01)):
        q=cam.planeX(*xy,X); print("   %-34s X %.3f Y %.3f Z %+.3f"%(n,*q))
