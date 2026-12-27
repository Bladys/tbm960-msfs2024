"""joint fit: official CAD camera + actuator axis seen on the CAD and on both wells of N850BN"""
import numpy as np, io, contextlib
from scipy.optimize import least_squares
with contextlib.redirect_stdout(io.StringIO()):
    import cam_cad as c
    import cam_bn as b
from ri2 import zlow
def pb(P): return b.proj(b.cam,np.atleast_2d(P))
# extra tie points triangulated on N850BN (left/right pair) and seen on the CAD
def pair(l,r,g):
    l=np.array(l,float); r=np.array(r,float)
    f=lambda q: np.r_[pb([[q[0],-q[1],q[2]]])[0]-l, pb([[q[0],q[1],q[2]]])[0]-r]
    return least_squares(f,g).x
coll=pair((2212,1335),(1327,1706),(5.0,2.,.8)); arm=pair((2168,1195),(1246,1594),(5.0,2.,.8))
print("collar (N850BN)",np.round(coll,3)," arm at skin",np.round(arm,3))
XT={"collar":((coll[0],-coll[1],coll[2]),.025,(1441,391),5),"arm at skin":((arm[0],-arm[1],arm[2]),.025,(1672,140),8),"tyre centre":((5.178,-1.925,.306),.02,(1453,816),6)}
KT=list(XT); TP=np.array([XT[k][0] for k in KT]); TS=np.array([XT[k][1] for k in KT]); TU=np.array([XT[k][2] for k in KT],float); TX=np.array([XT[k][3] for k in KT],float); m=len(KT)
nb=len(c.x)
def act(p):  # arm_E,yE,zE, arm_L,yL,zL, s_gland
    E=np.array([p[0],-p[1],p[2]]); L=np.array([p[3],-p[4],p[5]]); return E,L,(L-E)/np.linalg.norm(L-E),p[6]
def ldist(P2,Q2,u):  # distance of image point u from image line P2-Q2
    d=Q2-P2; n=np.array([-d[1],d[0]])/np.hypot(*d); return float((np.array(u,float)-P2)@n)
def res(v,wbn=1.0,full=False):
    x=v[:nb]; T=v[nb:nb+3*m].reshape(-1,3); p=v[nb+3*m:]
    cam=x[:7]; E,L,u,s=act(p); G=E+s*u
    o=[c.res(x),((T-TP)/TS[:,None]).ravel(),((c.proj(cam,T)-TU)/TX[:,None]).ravel()]
    e2,l2,g2=c.proj(cam,np.array([E,L,G]))
    o.append((e2-np.array([986,113.]))/2.5); o.append((g2-np.array([1268,188.]))/3.0)
    o.append([ldist(e2,l2,(1402,232))/2.0, ldist(e2,l2,(1093,137))/3.0, ldist(e2,l2,(1190,163))/3.0])
    # lug centre hidden behind the tube: image x 1420..1468
    o.append([max(0,1425-l2[0])/5,max(0,l2[0]-1468)/5])
    M=np.array([1,-1,1.]) # right wing mirror
    er,lr,gr=pb(np.array([E,L,G])*M); el,ll,gl=pb(np.array([E,L,G]))
    o.append(wbn*(gr-np.array([1399,1633.]))/2.5); o.append([wbn*ldist(er,lr,(1347,1655))/1.5,wbn*ldist(er,lr,(1440,1615))/2.5,wbn*ldist(er,lr,(1460,1606))/2.5])
    o.append(wbn*(gl-np.array([2167,1312.]))/5.0); o.append([wbn*ldist(el,ll,(2190,1321))/3.0,wbn*ldist(el,ll,(2133,1314))/3.0])
    return np.concatenate([np.atleast_1d(np.asarray(q,float)).ravel() for q in o])
def fit(w):
    v0=np.r_[c.x,TP.ravel(),5.27,1.21,1.08,5.27,1.93,1.045,.447]
    return least_squares(res,v0,kwargs=dict(wbn=w),x_scale=np.maximum(np.abs(v0),.05),max_nfev=2000)
for w,t in ((0.0,"CAD only"),(1.0,"CAD + N850BN")):
    s=fit(w); v=s.x; p=v[nb+3*m:]; E,L,u,sg=act(p); G=E+sg*u
    J=s.jac; C=np.linalg.pinv(J.T@J); sd=np.sqrt(np.diag(C))[-7:]
    print(t,"chi2 %.1f for %d residuals %d unknowns"%(2*s.cost,len(s.fun),len(v)))
    for n,P in (("inboard eye",E),("gland",G),("rod-end pin (hidden)",L)): print("   %-22s arm %.3f |y| %.3f z %.3f -> a %.1f x %.1f y %.1f | skin z %.3f"%(n,P[0],-P[1],P[2],43.25-P[0]/.0254,-P[1]/.0254,39.8203*P[2]-.9306*P[0]-58.68,zlow(P[0],-P[1])))
    print("   sigma arm/y/z eye",np.round(sd[:3],3),"lug",np.round(sd[3:6],3),"gland",np.round(sd[6],3)," eye-lug %.3f  eye-gland %.3f"%(np.linalg.norm(L-E),sg))
    cam=v[:7]; T=v[nb:nb+3*m].reshape(-1,3)
    for k,q,q0 in zip(KT,T,TP): print("     %-12s shift mm"%k,np.round(1000*(q-q0),0),"px",np.round(c.proj(cam,q)[0]-XT[k][2],1))
    np.save("cam_cad2.npy",v)
