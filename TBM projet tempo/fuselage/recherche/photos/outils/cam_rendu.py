# Virtual camera of the official side render. Frame: X aft from nose tip, Y left, Z up (render attitude, roll=0)
import numpy as np
from scipy.optimize import least_squares
cx,cy=1200.0,675.0
def proj(P,p):
    Xc,Yc,Zc,yaw,pit,f=p[:6]
    d=np.asarray(P,float)-np.array([Xc,Yc,Zc])
    # base camera looks along -Y : right = +X, up = +Z, forward = -Y
    r=np.array([1,0,0.]);u=np.array([0,0,1.]);w=np.array([0,-1,0.])
    c,s=np.cos(yaw),np.sin(yaw); r1=c*r-s*w; w1=c*w+s*r
    c,s=np.cos(pit),np.sin(pit); w2=c*w1+s*u; u2=c*u-s*w1
    z=d@w2; return np.array([cx+f*(d@r1)/z, cy-f*(d@u2)/z])
def res(p,full=False):
    Xm,zm,zn=p[6:9]; e=[]
    def add(n,P,x=None,y=None,sg=1.0):
        q=proj(P,p)
        if x is not None: e.append((n+" x",(q[0]-x)/sg))
        if y is not None: e.append((n+" y",(q[1]-y)/sg))
    add("nose",(0,0,0),184,693.5); add("tail",(10.736,0,0.6),2227)
    add("near wheel",(Xm,1.937,zm),1049.6,978,1.5); add("far wheel",(Xm,-1.937,zm),1050.6,958,1.5); add("nose wheel",(Xm-2.914,0,zn),501,960,1.5)
    add("tailplane tip TE",(10.30,2.46,0.8),2205,None,1.5); add("winglet TE tip",(5.115,6.41,0.55),1172,None,3); add("pod nose",(3.335,4.497,-0.2),786.5,None,2); add("winglet LE tip",(4.85,6.40,0.55),1127,None,4)
    if full: return e
    return np.array([v for _,v in e]+[(p[2]-0)/200.0])
best=None
for D in (20,40,80,200):
    p0=[5.3,D,0,0,0,190.4*D,4.55,-1.45,-1.40]
    r=least_squares(res,p0,x_scale=[1,10,1,.02,.02,2000,.1,.1,.1],max_nfev=4000)
    if best is None or r.cost<best.cost: best=r
p=best.x; print("cost",round(best.cost,4)); print("camera X %.3f  Y(distance from centreline) %.2f  Z %.2f m ; yaw %.3f deg pitch %.3f deg ; f %.1f px (hfov %.2f deg)"%(p[0],p[1],p[2],np.degrees(p[3]),np.degrees(p[4]),p[5],2*np.degrees(np.arctan(1200/p[5]))))
print("main wheel X %.3f, ground z main %.3f nose %.3f"%tuple(p[6:9]))
for n,v in res(p,True): print("  %-20s residual %.2f px(weighted)"%(n,v))
J=best.jac; cov=np.linalg.pinv(J.T@J)*max(1,2*best.cost/max(1,J.shape[0]-J.shape[1])); print("1-sigma: X %.2f Y %.1f Z %.2f"%tuple(np.sqrt(np.diag(cov))[:3]))
np.save(__file__.replace("cam_rendu.py","cam_rendu.npy"),p)
def ray_to_Y(x,y,Y):
    Xc,Yc,Zc,yaw,pit,f=p[:6]
    r=np.array([1,0,0.]);u=np.array([0,0,1.]);w=np.array([0,-1,0.])
    c,s=np.cos(yaw),np.sin(yaw); r1=c*r-s*w; w1=c*w+s*r
    c,s=np.cos(pit),np.sin(pit); w2=c*w1+s*u; u2=c*u-s*w1
    d=w2+((x-cx)/f)*r1+((cy-y)/f)*u2; t=(Y-Yc)/d[1]; return Xc+t*d[0], Zc+t*d[2]
print("LEFT-SKIN FEATURES corrected (Y assumed)")
for n,x,y,Y in [("front cowl seam (side)",450,723,0.53),("rear cowl seam (side)",631,727,0.64),("baggage door bottom edge",676,763,0.63),("baggage door front edge",643,745,0.64),("baggage door rear edge",713,745,0.65),("GPU door front",603,794,0.45),("GPU door rear",625,794,0.45),("GPU door top",614,782,0.48),("GPU door bottom",614,805,0.42),("pilot door front edge upper",829.5,620,0.63),("pilot door front edge lower",834,700,0.67),("cockpit window rear edge",976,600,0.60),("window1 centre",1050,591,0.60),("window2 centre",1168,593,0.60),("window3 centre",1320,597,0.58),("cabin door front edge",1229,640,0.62),("cabin door rear edge",1442,640,0.58),("cabin door top",1335,530,0.33),("cabin door bottom",1335,774,0.55)]:
    X,Z=ray_to_Y(x,y,Y); print("  %-28s st %.3f  z %+.3f"%(n,X,Z))
print("CENTRELINE (Y=0) silhouette correction examples")
for st_app,z_app in [(1,0.313),(2,0.391),(3,0.523),(4,0.922),(5,0.922),(6,0.901),(7,0.911),(8.42,1.29),(9.98,2.68),(10.62,2.68),(1,-0.58),(3,-0.649),(6,-0.633),(8,-0.397)]:
    X,Z=ray_to_Y(184+st_app*190.39,693.5-z_app*190.39,0.0); print("  app (%.2f,%+.3f) -> (%.3f,%+.3f)"%(st_app,z_app,X,Z))
