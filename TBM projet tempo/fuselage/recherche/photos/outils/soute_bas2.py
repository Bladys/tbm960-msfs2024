# Independent check of the baggage door opening angle on the second picture (1077x807, same phone lens, 13 mm equivalent)
import numpy as np, importlib.util, os
from scipy.optimize import least_squares
D=os.path.dirname(os.path.abspath(__file__))
def load(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(D,n+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
cp=load("cam_photo"); an=load("angles"); cx,cy=538.5,403.5
def und(x,y,k,f): X,Y=(x-cx)/f,(y-cy)/f; s=1+k*(X*X+Y*Y); return cx+f*X*s,cy+f*Y*s
def run(yb0=.572,zb=-.35,k0=-.04,hz=.206,Yh=.595,use_door=False,rb=(1082,785),ff=(613,64)):
    def door(X,yb,th): y,z=yb-Yh,zb-hz; a=np.radians(th); return np.array([X,Yh+y*np.cos(a)-z*np.sin(a),hz+y*np.sin(a)+z*np.cos(a)])
    def R(p,full=False):
        P=lambda X,Y,Z: cp.proj([X,Y,Z],p[:3],p[3],p[4],p[5],p[6],cx,cy); u=lambda x,y: und(x,y,k0,p[6]); e=[]
        for n,pt,uv,sx,sy in (("front top",(2.468,.592,.206),(734,322),4,4),("front bottom",(2.468,p[7],zb),(743,740),4,5),("rear bottom",(2.852,p[7],zb),rb,15,8),("top edge",(2.80,.597,.206),(1040,321.5),1e6,4),("rear seam mid",(2.41,.651,.05),(693,480),4,1e6),("rear seam top",(2.41,.60,.19),(698,320),6,1e6)):
            q=P(*pt); a=u(*uv); e.append((n,(q[0]-a[0]),(q[1]-a[1]),sx,sy))
        if use_door:
            q=cp.proj(door(2.468,p[7],p[8]),p[:3],p[3],p[4],p[5],p[6],cx,cy); a=u(*ff); e.append(("door front free corner",q[0]-a[0],q[1]-a[1],8,8))
        if full: return e
        return np.array([v for n,a,b,sx,sy in e for v in (a/sx,b/sy)]+[(p[6]-389)/12,(p[7]-yb0)/.02])
    best=None
    for x0 in (2.0,2.4,2.8):
        for y0 in (1.1,1.5,2.0):
            for yw in (-.3,0,.3):
                try: r=least_squares(R,[x0,y0,.1,yw,0,0,389,yb0,108],loss="soft_l1",x_scale=[.3,.3,.3,.2,.1,.1,20,.02,10],max_nfev=4000,bounds=([1.2,.85,-.6,-1.2,-.7,-.4,330,.45,50],[3.6,3.5,1.0,1.2,.7,.4,450,.68,170]))
                except Exception: continue
                if best is None or r.cost<best.cost: best=r
    p=best.x; cam=an.Cam(p[:7],cx,cy); w=cam.planeX(*und(*ff,k0,p[6]),2.468); v=w[1:]-np.array([Yh,hz]); c=np.array([p[7],zb])-np.array([Yh,hz]); ang=np.degrees(np.arctan2(v[0],-v[1])-np.arctan2(c[0],-c[1]))
    return best,p,R(p,True),(w,np.hypot(*v),np.hypot(*c),ang,v)
b,p,e,m=run(); print("cost %.2f camera X %.2f Y %.2f Z %.2f yaw %.1f pitch %.1f roll %.1f f %.0f"%(b.cost,*p[:3],*np.degrees(p[3:6]),p[6]))
for n,a,bb,sx,sy in e: print("   %-16s dx %+6.1f dy %+6.1f"%(n,a if sx<1e5 else 0,bb if sy<1e5 else 0))
print("free corner on plane of the front edge: Y %.3f Z %+.3f | chord open %.3f closed %.3f | opening %.1f deg | %.2f above hinge %.2f outboard"%(*m[0][1:],m[1],m[2],m[3],m[4][1],m[4][0]))
print("sensitivity:")
for kw in (dict(rb=(1100,790)),dict(rb=(1070,780)),dict(k0=0),dict(k0=-.08),dict(zb=-.33),dict(zb=-.37),dict(yb0=.54),dict(yb0=.60),dict(hz=.23),dict(ff=(605,60)),dict(ff=(621,68))):
    b2,p2,e2,m2=run(**kw); print("   %-26s angle %.1f chord open %.3f closed %.3f cost %.2f"%(kw,m2[3],m2[1],m2[2],b2.cost))
b3,p3,e3,m3=run(use_door=True); print("rigid door joint: angle %.1f deg, cost %.2f, camera %.2f %.2f %.2f"%(p3[8],b3.cost,*p3[:3]))
cam=an.Cam(p3[:7],cx,cy)
for nm,xy in (("strut door-end ball",(803,335)),("strut cylinder/rod joint",(765,470)),("strut rod passes behind front jamb",(751,520))):
    for X in (2.50,2.56,2.62):
        w=cam.planeX(*und(*xy,-.04,p3[6]),X); print("   %-34s X %.2f: Y %.2f Z %+.2f"%(nm,X,*w[1:]))
