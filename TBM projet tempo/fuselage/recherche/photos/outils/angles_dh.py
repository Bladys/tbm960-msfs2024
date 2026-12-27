import numpy as np, importlib.util, os
from scipy.optimize import least_squares
D=os.path.dirname(os.path.abspath(__file__))
def load(n):
    s=importlib.util.spec_from_file_location(n,os.path.join(D,n+".py")); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
cp=load("cam_photo"); an=load("angles")
zF,zG,zH=float(cp.zF[2]),float(cp.zG[2]),float(cp.zH[2]); cx,cy=1920,1280
ctl=[("fin TE top",(10.63,0,2.69),(3223.7,726.7),6),("horn joint top",(9.99,0,2.69),(3125.6,709),6),("horn rear corner",(10.23,0,2.465),(3171,769.5),7),("horn front low",(9.86,0,2.475),(3103,756.5),7),("boot low front",(8.40,0,1.27),(2821.8,1024),9),
 ("nose tip",(0,0,0),(427,1295),15),("window 1",(4.56,0.60,0.53),(2012.3,1159.5),6),("window 2",(5.17,0.60,0.52),(2182.3,1173),6),("tailplane tip TE",(10.30,2.46,zF),(3716,1159.3),15),("pod nose",(3.335,4.497,zH),(2417.5,1444),20),
 ("right main hub",(4.555,-1.87,"zm"),(1695.3,1611.3),12),("nose hub",(1.69,0.10,"zn"),(1028,1730.9),14)]
def und(x,y,k,f):   # radial distortion: observed -> ideal
    X,Y=(x-cx)/f,(y-cy)/f; r2=X*X+Y*Y; s=1+k*r2; return cx+f*X*s, cy+f*Y*s
f0=18/22.3*3840
def res(p,full=False):
    e=[]
    for n,P,uv,sg in ctl:
        P=[p[7] if v=="zm" else p[8] if v=="zn" else v for v in P]; u=und(*uv,p[9],p[6]); q=cp.proj(P,p[:3],p[3],p[4],p[5],p[6],cx,cy); e.append((n,q[0]-u[0],q[1]-u[1],sg))
    if full: return e
    return np.array([v for n,a,b,s in e for v in (a/s,b/s)]+[(p[6]-f0)/80,(p[7]+1.1)/.25,(p[8]+1.1)/.25,p[9]/0.10])
best=None
for y0 in (9,12,15):
    for yw in (0.1,0.3,0.5):
        r=least_squares(res,[1.5,y0,0,yw,0,0,f0,-1.1,-1.1,0],loss="soft_l1",x_scale=[1,1,1,.1,.1,.1,200,.1,.1,.05],max_nfev=5000)
        if best is None or r.cost<best.cost: best=r
p=best.x; print("cost",round(best.cost,2),"camera X %.2f Y %.2f Z %.2f | yaw %.2f pitch %.2f roll %.2f | f %.0f (nominal %.0f) | hubs %.3f %.3f | k1 %.3f"%(*p[:3],*np.degrees(p[3:6]),p[6],f0,p[7],p[8],p[9]))
for n,a,b,s in res(p,True): print("   %-20s dx %+6.1f dy %+6.1f"%(n,a,b))
cam=an.Cam(p[:7],cx,cy); U=lambda x,y: und(x,y,p[9],p[6])
print("CABIN DOOR N960DH")
for X in (5.47,5.52):
    h=cam.planeX(*U(2237.4,1085.2),X); sl=cam.planeX(*U(2437,881),X); lip=cam.planeX(*U(2500.4,818.5),X-0.02)
    c=np.array([0.56,-0.40])-h[1:]; v=sl[1:]-h[1:]; w=lip[1:]-h[1:]
    print(" X=%.2f hinge (Y %.3f Z %.3f) seal corner (Y %.3f Z %.3f) chord %.3f vs closed %.3f -> opening %.1f deg; height above hinge %.3f, outboard %.3f; fairing lip corner (Y %.3f Z %.3f) chord %.3f"%(X,*h[1:],*sl[1:],np.hypot(*v),np.hypot(*c),np.degrees(np.arctan2(v[0],-v[1])-np.arctan2(c[0],-c[1])),v[1],v[0],*lip[1:],np.hypot(*w)))
print("PILOT DOOR N960DH")
for hx,W in ((3.41,0.78),(3.43,0.76),(3.38,0.82)):
    for px in ((1617.5,1259),(1631.6,1150)):
        for q in cam.cyl_vert(*U(*px),hx,0.67,W):
            a=np.degrees(np.arctan2(q[1]-0.67,q[0]-hx))
            if a>0: print("  hinge X %.2f W %.2f px %s: free edge X %.3f Y %.3f Z %.3f -> %.1f deg"%(hx,W,px,*q,a))
np.save(os.path.join(D,"cam_dh.npy"),p)
print("=== TRIANGULATION and transverse-plane positions")
c1=an.Cam(np.load(os.path.join(D,"cam_hahf.npy")),1920,1280)
def tri(a,b):
    d1=c1.ray(*a); d2=cam.ray(*U(*b)); w=c1.C-cam.C; A=np.array([[d1@d1,-d1@d2],[d1@d2,-d2@d2]]); t=np.linalg.solve(A,[-(w@d1),-(w@d2)]); P=c1.C+t[0]*d1; Q=cam.C+t[1]*d2; return (P+Q)/2,np.linalg.norm(P-Q)
F=[("front strut, fuselage end",(2121,970.4),(2255.2,1114.8),5.52),("front strut, cylinder/rod joint",(2139.3,884.6),(2281.9,1035.2),5.52),("front strut, door end (visible)",(2154.3,815),(2304.1,968.5),5.52),
   ("aft strut, door end (visible)",(2413.9,906),(2514.4,1074),6.58),("aft strut, cylinder/rod joint",(2415.7,1009.6),(2517.8,1170.4),6.58),("aft strut, fuselage end",(2420.4,1104.3),(2526.3,1261),6.58),
   ("hand rail pivot",(2133.6,1113.2),(2275.6,1264.8),5.52),("hand rail tip",(2175,1206.8),(2340,1358.5),5.52),
   ("door seal corner front",(2243,729),(2437,881),5.50),("fairing lip corner front",(2292.8,663),(2500.4,818.5),5.48),("door skin corner aft",(2575,794),(2726.3,961),6.58),
   ("bottom step nosing fwd end",(2241.5,1474),(2401.7,1627.5),5.70),("bottom step nosing aft end",(2333,1473),(2481.3,1626.7),6.10)]
out={}
for n,a,b,X in F:
    q1=c1.planeX(*a,X); q2=cam.planeX(*U(*b),X); T,g=tri(a,b); m=(q1+q2)/2; out[n]=m
    print("  %-34s plane X=%.2f: HAHF (Y %.2f Z %+.2f) DH (Y %.2f Z %+.2f) mean (Y %.2f Z %+.2f) | triangulated (%.2f %.2f %+.2f) gap %.3f"%(n,X,*q1[1:],*q2[1:],*m[1:],*T,g))
H=np.array([0.37,0.84]); 
def rot(P,deg):
    a=np.radians(deg); y,z=P[1]-H[0],P[2]-H[1]; # opening rotation takes the door outboard/up; closing is the inverse
    return np.array([H[0]+y*np.cos(a)+z*np.sin(a),H[1]-y*np.sin(a)+z*np.cos(a)])
print("strut lengths open -> closed for closing rotation 109 deg about hinge (Y %.2f Z %.2f)"%tuple(H))
for s,(fz,dr) in {"front":("front strut, fuselage end","front strut, door end (visible)"),"aft":("aft strut, fuselage end","aft strut, door end (visible)")}.items():
    f=out[fz][1:]; d=out[dr]; L=np.hypot(*(d[1:]-f))
    for deg in (105,109,113):
        k=rot(d,deg); print("   %s strut: open %.2f m, closed %.2f m at %d deg; door point closed (Y %.2f Z %+.2f), distance from hinge %.2f"%(s,L,np.hypot(*(k-f)),deg,*k,np.hypot(*(d[1:]-H))))
r=out["hand rail tip"][1:]-out["hand rail pivot"][1:]; print("hand rail projected length %.2f m, slope below horizontal %.0f deg"%(np.hypot(*r),np.degrees(np.arctan2(-r[1],r[0]))))
print("=== PILOT LADDER")
for Ys in (0.60,0.66):
    a=cam.planeY(*U(1707.5,1416.6),Ys); b=cam.planeY(*U(1742.5,1418.8),Ys); print(" sill bar assumed at Y=%.2f: front end X %.3f Z %+.3f, aft end X %.3f Z %+.3f -> width %.3f"%(Ys,a[0],a[2],b[0],b[2],b[0]-a[0]))
    for nm,Xa,el,ru in (("front arm",a[0],(1693.4,1497.8),(1709.7,1568)),("aft arm",b[0],(1730,1501),(1750.3,1568))):
        e=cam.planeX(*U(*el),Xa); r=cam.planeX(*U(*ru),Xa); t=a if nm=="front arm" else b
        print("   %s X=%.2f: elbow (Y %.2f Z %+.2f) rung (Y %.2f Z %+.2f); upper section %.2f m, lower section %.2f m"%(nm,Xa,*e[1:],*r[1:],np.hypot(*(e[1:]-t[1:])),np.hypot(*(r[1:]-e[1:]))))
    f=c1.planeY(1533,1262,Ys); g=c1.planeY(1565,1262,Ys); print("  F-HAHF stowed, foot at Y=%.2f: front X %.3f Z %+.3f, aft X %.3f Z %+.3f -> width %.3f; top bar height above foot %.2f m"%(Ys,f[0],f[2],g[0],g[2],g[0]-f[0],c1.planeY(1536,1178,Ys)[2]-f[2]))
print("=== pilot door opening on F-HAHF (skin plane Y=0.66)")
for n,xy in (("rear edge mid",(1750,1040)),("rear edge top corner",(1738,980)),("top edge",(1665,952)),("sill lowest",(1590,1271)),("sill aft slanted end",(1712,1200)),("white ring on sill",(1693,1207))):
    q=c1.planeY(*xy,0.66); print("   %-22s X %.2f Z %+.2f"%(n,q[0],q[2]))
print("=== white ring on door / receptacle : distance from free edge etc (door plane, hinge 3.41,0.67)")
for n,xy in (("latch receptacle",(1417,1126)),("round pin hole",(1419,1163)),("white ring",(1461,1245)),("door lowest free corner",(1479,1291)),("door top corner",(1468.6,966))):
    # intersect with vertical door plane at 119.5 deg
    th=np.radians(119.5); nrm=np.array([-np.sin(th),np.cos(th),0]); d=c1.ray(*xy); t=((np.array([3.41,0.67,0])-c1.C)@nrm)/(d@nrm); P=c1.C+t*d; r=np.hypot(P[0]-3.41,P[1]-0.67); print("   %-24s radius from hinge %.2f m, Z %+.2f"%(n,r,P[2]))
print("=== GPU DOOR OPEN")
for Y in (0.40,0.45,0.50):
    for nm,C,f,P in (("F-HAHF",c1,lambda x,y:(x,y),((1103,1366),(1135,1366),(1118,1427),(1104,1317),(1140,1328))),("N960DH",cam,U,((1248,1516),(1280,1516),(1262,1572),(1265,1462),(1303,1473)))):
        q=[C.planeY(*f(*p_),Y) for p_ in P]; print("  Y=%.2f %s: hanging panel X %.2f-%.2f (width %.3f), from Z %+.2f down to %+.2f (length %.3f); placard X %.2f-%.2f Z %+.2f/%+.2f"%(Y,nm,q[0][0],q[1][0],q[1][0]-q[0][0],q[0][2],q[2][2],q[0][2]-q[2][2],q[3][0],q[4][0],q[3][2],q[4][2]))
