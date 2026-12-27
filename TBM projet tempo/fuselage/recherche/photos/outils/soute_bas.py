# Opening angle of the forward baggage door on N101NX (TBM 700C2), picture 1024x768. Frame X aft of nose tip, Y left, Z up
import numpy as np, importlib.util, os
from scipy.optimize import least_squares
D=os.path.dirname(os.path.abspath(__file__))
def load(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(D,n+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
cp=load("cam_photo"); an=load("angles"); cx,cy=512,384
YB="yb"   # half width of the skin at the lower edge of the opening, free with prior
ctl=[("opening front top",(2.468,.592,.206),(341,352.5),4),("opening rear top",(2.852,.598,.206),(537,356),4),("opening front bottom",(2.468,YB,-.35),(337,682),7),("opening rear bottom",(2.852,YB,-.35),(520,620),7),
 ("pilot hinge upper",(3.41,.665,.23),(671,357),4),("pilot hinge lower",(3.41,.665,-.07),(673,453),4),
 ("side window front corner",(3.466,.605,.385),(685.5,312),4),("side window low front",(3.521,.645,.264),(698,332.7),4),("side window rear low",(4.203,.624,.406),(760.8,312),4),("side window rear top",(4.204,.524,.686),(752,255.7),4),
 ("window 1",(4.57,.60,.53),(789.5,286.5),4),("window 2",(5.18,.60,.52),(821.7,296),4),("window 3",(5.97,.585,.50),(853.9,311.4),4),("rear cowl seam",(2.41,.651,.05),(300.5,None),4)]
def und(x,y,k,f): X,Y=(x-cx)/f,(y-cy)/f; s=1+k*(X*X+Y*Y); return cx+f*X*s,cy+f*Y*s
def res(p,full=False):
    e=[]
    for n,P,uv,sg in ctl:
        P=[p[7] if v==YB else v for v in P]; v0=uv[1] if uv[1] is not None else 0; u=und(uv[0],v0 if uv[1] is not None else 480,p[8],p[6]); q=cp.proj(P,p[:3],p[3],p[4],p[5],p[6],cx,cy)
        e.append((n,q[0]-u[0],(q[1]-u[1]) if uv[1] is not None else 0.,sg))
    if full: return e
    return np.array([v for n,a,b,s in e for v in (a/s,b/s)]+[(p[7]-.57)/.04,p[8]/.08])
best=None
for x0 in (1.6,2.2,2.6):
    for y0 in (1.5,2.2,3.0):
        for yw in (0.2,0.6,1.0):
            for f0 in (450,650,800):
                try: r=least_squares(res,[x0,y0,0.1,yw,0,0,f0,.57,0],loss="soft_l1",x_scale=[.3,.3,.3,.2,.1,.1,100,.03,.05],max_nfev=3000)
                except Exception: continue
                if best is None or r.cost<best.cost: best=r
p=best.x; J=best.jac; cov=np.linalg.pinv(J.T@J)*max(1,2*best.cost/(J.shape[0]-J.shape[1])); sd=np.sqrt(np.diag(cov))
print("cost %.2f camera X %.2f Y %.2f Z %.2f yaw %.1f pitch %.1f roll %.1f f %.0f px (%.0f mm eq) yb %.3f k1 %.3f"%(best.cost,*p[:3],*np.degrees(p[3:6]),p[6],p[6]/1024*36,p[7],p[8])); print("1-sigma",sd.round(3))
for n,a,b,s in res(p,True): print("   %-26s dx %+5.1f dy %+5.1f"%(n,a,b))
def measure(p,pr=False):
    cam=an.Cam(p[:7],cx,cy); U=lambda x,y: und(x,y,p[8],p[6]); out=[]
    for nm,xy,X,Yh in (("front free corner",(653,-7),2.468,.592),("rear free corner",(867,206),2.852,.598)):
        q=cam.planeX(*U(*xy),X); v=q[1:]-np.array([Yh,.206]); c=np.array([p[7],-.35])-np.array([Yh,.206]); a=np.degrees(np.arctan2(v[0],-v[1])-np.arctan2(c[0],-c[1])); out.append((a,np.hypot(*v),np.hypot(*c),q))
        if pr: print("  %-18s Y %.3f Z %+.3f | chord open %.3f closed %.3f | opening %.1f deg | edge %.3f above hinge, %.3f outboard"%(nm,*q[1:],np.hypot(*v),np.hypot(*c),a,v[1],v[0]))
    if pr:
        for nm,xy,X in (("strut lower end (visible)",(350,478),2.50),("strut rod top at door",(417,352),2.60),("strut cylinder/rod joint",(401,394),2.57)):
            q=cam.planeX(*U(*xy),X); print("  %-26s on plane X %.2f: Y %.3f Z %+.3f"%(nm,X,*q[1:]))
    return out
measure(p,True)
rng=np.random.default_rng(1); S=[]
for _ in range(400):
    q=p+rng.multivariate_normal(np.zeros(len(p)),cov)
    try: m=measure(q); S.append([m[0][0],m[1][0],m[0][1],m[1][1]])
    except Exception: pass
S=np.array(S); print("spread (1 sigma) angle front %.1f, rear %.1f deg; chords %.3f %.3f"%tuple(S.std(0)))
print("=== JOINT SOLUTION, door as a rigid body")
def solve(drop_rb,zb,hz,sg_corner=10,sg_rb=8,k_prior=.08,verbose=False):
    C=[c for c in ctl if not (drop_rb and c[0]=="opening rear bottom")]
    def door(X,yb,th,Yh):
        y,z=yb-Yh,zb-hz; a=np.radians(th); return np.array([X,Yh+y*np.cos(a)-z*np.sin(a),hz+y*np.sin(a)+z*np.cos(a)])   # opening: outboard and up
    def R(p,full=False):
        e=[]
        for n,P,uv,sg in C:
            P=[p[7] if v==YB else (zb if (v==-.35) else v) for v in P]; u=und(uv[0],uv[1] if uv[1] is not None else 480,p[8],p[6]); q=cp.proj(P,p[:3],p[3],p[4],p[5],p[6],cx,cy); e.append((n,q[0]-u[0],(q[1]-u[1]) if uv[1] is not None else 0.,sg))
        for n,X,uv in (("door front free corner",2.468,(653,-7)),("door rear free corner",2.852,(867,206))):
            q=cp.proj(door(X,p[7],p[9],.595),p[:3],p[3],p[4],p[5],p[6],cx,cy); u=und(*uv,p[8],p[6]); e.append((n,q[0]-u[0],q[1]-u[1],sg_corner))
        if full: return e
        return np.array([v for n,a,b,s in e for v in (a/s,b/s)]+[(p[7]-.57)/.04,p[8]/k_prior])
    best=None
    for x0 in (2.0,2.4):
        for y0 in (1.1,1.6,2.2):
            for th0 in (90,115):
                try: r=least_squares(R,[x0,y0,0.2,.6,-.1,0,400,.57,0,th0],loss="soft_l1",x_scale=[.3,.3,.3,.2,.1,.1,100,.03,.05,10],max_nfev=4000)
                except Exception: continue
                if best is None or r.cost<best.cost: best=r
    p=best.x; cov=np.linalg.pinv(best.jac.T@best.jac)*max(1,2*best.cost/(best.jac.shape[0]-best.jac.shape[1])); d=door(2.66,p[7],p[9],.595)
    print("drop rear-bottom %s, lower edge z %.2f, hinge z %.3f: cost %.1f | angle %.1f +- %.1f deg | free edge Y %.2f Z %+.2f (%.2f above hinge, %.2f outboard) | camera %.2f %.2f %.2f f %.0f (%.0f mm eq) k1 %.2f"%(drop_rb,zb,hz,best.cost,p[9],np.sqrt(cov[9,9]),d[1],d[2],d[2]-hz,d[1]-.595,*p[:3],p[6],p[6]/1024*36,p[8]))
    if verbose:
        for n,a,b,s in R(p,True): print("      %-26s dx %+5.1f dy %+5.1f"%(n,a,b))
    return p
solve(False,-.35,.206); q=solve(True,-.35,.206,verbose=True); solve(True,-.35,.23); solve(True,-.33,.206); solve(True,-.35,.206,sg_corner=5); solve(True,-.35,.206,k_prior=.3)
np.save(os.path.join(D,"cam_bas20.npy"),q); cam=an.Cam(q[:7],cx,cy); U=lambda x,y: und(x,y,q[8],q[6])
for nm,xy,X in (("strut at door end",(417,352),2.62),("strut joint",(401,394),2.60),("strut lowest visible",(352,478),2.52)):
    for dX in (-.05,0,.05):
        w=cam.planeX(*U(*xy),X+dX); print("   %-22s X %.2f: Y %.3f Z %+.3f"%(nm,X+dX,*w[1:]))
