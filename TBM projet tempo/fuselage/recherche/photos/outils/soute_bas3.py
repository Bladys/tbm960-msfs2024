import numpy as np, importlib.util, os
from scipy.optimize import least_squares
D=os.path.dirname(os.path.abspath(__file__))
def load(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(D,n+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
cp=load("cam_photo"); an=load("angles"); cx,cy=538.5,403.5
def und(x,y,k,f): X,Y=(x-cx)/f,(y-cy)/f; s=1+k*(X*X+Y*Y); return cx+f*X*s,cy+f*Y*s
def run(f0,sf=15,yb0=.572,zb=-.35,k0=-.04,hz=.206,Yh=.595,use_door=False,rb=(1082,785),ff=(613,64)):
    def door(X,yb,th): y,z=yb-Yh,zb-hz; a=np.radians(th); return np.array([X,Yh+y*np.cos(a)-z*np.sin(a),hz+y*np.sin(a)+z*np.cos(a)])
    def R(p,full=False):
        P=lambda X,Y,Z: cp.proj([X,Y,Z],p[:3],p[3],p[4],p[5],p[6],cx,cy); u=lambda x,y: und(x,y,k0,p[6]); e=[]
        for n,pt,uv,sx,sy in (("front top",(2.468,.592,.206),(734,322),4,4),("front bottom",(2.468,p[7],zb),(743,740),4,5),("rear bottom",(2.852,p[7],zb),rb,12,8),("top edge",(2.80,.597,.206),(1040,321.5),1e6,4),("rear seam mid",(2.41,.651,.05),(693,480),5,1e6),("rear seam top",(2.41,.60,.19),(698,320),7,1e6)):
            q=P(*pt); a=u(*uv); e.append((n,(q[0]-a[0]),(q[1]-a[1]),sx,sy))
        if use_door:
            q=cp.proj(door(2.468,p[7],p[8]),p[:3],p[3],p[4],p[5],p[6],cx,cy); a=u(*ff); e.append(("door front free corner",q[0]-a[0],q[1]-a[1],8,8))
        if full: return e
        return np.array([v for n,a,b,sx,sy in e for v in (a/sx,b/sy)]+[(p[6]-f0)/sf,(p[7]-yb0)/.02])
    best=None
    for x0 in (2.5,2.7,2.9):
        for y0 in (1.3,1.7,2.2):
            for yw in (-.8,-.5,-.25):
                try: r=least_squares(R,[x0,y0,.1,yw,0,0,f0,yb0,108],loss="soft_l1",x_scale=[.3,.3,.3,.2,.1,.1,20,.02,10],max_nfev=4000,bounds=([2.3,.85,-.6,-1.3,-.7,-.4,f0*.7,.45,50],[3.6,3.5,1.0,0.0,.7,.4,f0*1.3,.68,170]))
                except Exception: continue
                if best is None or r.cost<best.cost: best=r
    p=best.x; cam=an.Cam(p[:7],cx,cy); w=cam.planeX(*und(*ff,k0,p[6]),2.468); v=w[1:]-np.array([Yh,hz]); c=np.array([p[7],zb])-np.array([Yh,hz]); ang=np.degrees(np.arctan2(v[0],-v[1])-np.arctan2(c[0],-c[1]))
    return best,p,R(p,True),(w,np.hypot(*v),np.hypot(*c),ang,v)
for f0,k0,nm in ((389,-.04,"13 mm"),(718,0.,"24 mm"),(500,0.,"free start 500, loose")):
    b,p,e,m=run(f0,sf=15 if nm!="free start 500, loose" else 150,k0=k0)
    print("== lens %s: cost %.2f camera X %.2f Y %.2f Z %.2f yaw %.1f pitch %.1f roll %.1f f %.0f"%(nm,b.cost,*p[:3],*np.degrees(p[3:6]),p[6]))
    print("   "+"; ".join("%s %+.1f %+.1f"%(n,a if sx<1e5 else 0,bb if sy<1e5 else 0) for n,a,bb,sx,sy in e))
    print("   free corner: Y %.3f Z %+.3f | chord open %.3f closed %.3f | opening %.1f deg | %.2f above hinge, %.2f outboard"%(*m[0][1:],m[1],m[2],m[3],m[4][1],m[4][0]))
    b3,p3,e3,m3=run(f0,sf=15 if nm!="free start 500, loose" else 150,k0=k0,use_door=True); print("   rigid door joint: angle %.1f deg, cost %.2f, camera %.2f %.2f %.2f yaw %.1f f %.0f, corner residual %s"%(p3[8],b3.cost,*p3[:3],np.degrees(p3[3]),p3[6],["%+.1f %+.1f"%(a,c) for n,a,c,_,_ in e3 if n.startswith("door")]))
print("=== STRUT, 24 mm solution")
b3,p3,e3,m3=run(718,sf=15,k0=0.,use_door=True); cam=an.Cam(p3[:7],cx,cy); np.save(os.path.join(D,"cam_bas_d22.npy"),p3)
for nm,xy in (("upper ball joint",(803,335)),("cylinder/rod joint",(765,470)),("rod disappears behind front jamb",(751,520))):
    for Y in (.62,.56,.50,.44): w=cam.planeY(*xy,Y); print("   %-34s if Y=%.2f: X %.3f Z %+.3f"%(nm,Y,w[0],w[2]))
for nm,xy,Y in (("hole 1 left",(761,232),None),):
    pass
th=np.radians(p3[8]); yb=p3[7]
def onDoor(x,y):  # intersect with the door chord plane
    n=np.array([0,-( .206-.206+np.sin(th)*(yb-.595)+np.cos(th)*(-.35-.206)), np.cos(th)*(yb-.595)-np.sin(th)*(-.35-.206)]); d=cam.ray(x,y); P0=np.array([2.5,.595,.206]); t=((P0-cam.C)@n)/(d@n); P=cam.C+t*d; return P[0],np.hypot(P[1]-.595,P[2]-.206)
for nm,(a,b_) in {"louvre frame outer near-hinge front corner":(770,212),"louvre frame outer free-edge front corner":(733,103),"louvre inner front near-hinge corner":(790,197),"hole A (large, front, outboard row) left":(763,232),"hole A right":(875,232),"hole B (front, hinge row) left":(782,285),"hole B right":(880,285),"hole C left (rear, outboard row)":(930,227),"hole C right":(1064,218),"hole D left (rear, hinge row)":(927,283),"hole D right":(1041,280),"latch slot front end":(671,162),"latch slot rear end":(714,162)}.items():
    X,r=onDoor(a,b_); print("   door: %-44s X %.3f, %.3f m from hinge"%(nm,X,r))
