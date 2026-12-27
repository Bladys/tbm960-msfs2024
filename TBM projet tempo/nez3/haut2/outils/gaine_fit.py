# place de la bouche de la gaine qui satisfait a la fois z1ljcq (TBM 900) et 28kemb (TBM 960)
from gaine import *
from scipy.optimize import least_squares
pj28,C,c=vue("28kembv")
# contour de la bouche sur z1 : ellipse lue x 387-511, y 177-292 ; seul le bas et les deux cotes sont nets
t=np.linspace(-.25*math.pi,1.25*math.pi,30); Z=np.c_[449+62*np.cos(t),234.5+57.5*np.sin(t)]
B=np.array([(1004,440),(1006,514),(999,551),(985,578),(967,605),(953.6,619)])
def bouche(q,n=180):
    x,y,a,th,R=q; t=np.array([0,-math.cos(th),-math.sin(th)]); u=np.array([1.,0,0]); v=np.cross(t,u); c=np.array([x,y,a]); return np.array([c+R*(math.cos(b)*u+math.sin(b)*v) for b in np.linspace(0,2*math.pi,n)])
def proche(P,Q): return np.sqrt(((P[:,None]-Q[None])**2).sum(2)).min(1)
def res(q,w28=1.0,wz=1.0,pr=1.0):
    M=bouche(q); r=[]
    for n in ("j7","j9"): r.append(wz*proche(Z,CAMS[n][0](M))/3)
    r.append(w28*proche(B[1:],pj28(M))/3*1.6); r.append(pr*np.array([(q[3]-math.radians(80))/math.radians(8),(q[4]-2.4)/.10])); return np.concatenate(r)
c0,t0=axe(L(G0),G0); q0=np.r_[c0,math.radians(80),2.4]; print("base",np.round(c0,2)); 
for nom,kw in (("les deux",{}),("28kemb seul",dict(wz=.001)),("z1 seul",dict(w28=.001)),("28 x3",dict(w28=3))):
    s=least_squares(res,q0,kwargs=kw); M=bouche(s.x); print(nom,"x %.2f y %.2f a %.2f angle %.0f R %.2f"%(*s.x[:3],math.degrees(s.x[3]),s.x[4]),"ecart z1 %.1f px"%np.mean([proche(Z,CAMS[n][0](M)).mean() for n in ("j7","j9")]),"28 %.1f px"%proche(B[1:],pj28(M)).mean())
for a in (-74,-75,-75.18,-76,-77):
    f=lambda p: res(np.r_[p[0],p[1],a,p[2],p[3]]); s=least_squares(f,[c0[0],c0[1],math.radians(80),2.4]); q=np.r_[s.x[0],s.x[1],a,s.x[2],s.x[3]]; M=bouche(q); print("a impose",a,"x %.2f y %.2f angle %.0f R %.2f"%(q[0],q[1],math.degrees(q[3]),q[4]),"ecart z1 %.1f px"%np.mean([proche(Z,CAMS[n][0](M)).mean() for n in ("j7","j9")]),"28 %.1f px"%proche(B[1:],pj28(M)).mean())
