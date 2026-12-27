# La goulotte droite est-elle un tube rond ? Ajuste un cylindre (axe, rayon, coupe) aux contours lus sur l'agrandissement x3,2 de l'image 11
from faisceau_b import *
from scipy.optimize import least_squares
v=np.load("faisceau_b.npy"); P,i=unpack(v); ca=cam(v[i:i+7],CA); O=-(ca.R.T@ca.t)
Z=lambda X,Y: np.array(T11(90+X/3.2,130+Y/3.2))
G=[(207,150),(222,205),(240,262),(262,330),(283,395)]                        # silhouette gauche (exterieure)
D=[(787,235),(812,300),(828,345),(838,388)]                                  # silhouette droite (interieure)
L=[(290,420),(318,458),(370,492),(430,515),(500,528),(560,530),(610,522),(650,510),(710,485),(760,460),(800,428),(830,398)]     # levre
G,D,L=[np.array([Z(*p) for p in q]) for q in (G,D,L)]
def geo(q):
    x0,a0,th,ph,R,t1,de=q; u=np.array([math.sin(ph),-math.sin(th)*math.cos(ph),-math.cos(th)*math.cos(ph)]); p0=np.array([x0,float(yv(abs(x0),a0)),a0]); return p0,u,R,t1,de
def contours(q):
    p0,u,R,t1,de=geo(q); w=O-p0; w=w-(w@u)*u; d=np.linalg.norm(w); e1=w/d; e2=np.cross(u,e1); b=math.acos(R/d); S=[]
    for sg in (1,-1):
        m=p0+R*(e1*math.cos(b)+sg*e2*math.sin(b)); S.append(ca.p(np.array([m+u*t for t in np.linspace(-4,6,60)])))
    bas=np.array([0,-1.,0]); bas=bas-(bas@u)*u; bas/=np.linalg.norm(bas); lat=np.cross(u,bas); ps=np.linspace(-math.pi,math.pi,181)
    C=np.array([p0+u*(t1+R*math.cos(k)*math.tan(de))+R*(math.cos(k)*bas+math.sin(k)*lat) for k in ps]); return S,C,ca.p(C)
def dl(Q,M):
    r=[]
    for m in M:
        d=Q-m; k=int(np.argmin((d**2).sum(1))); k0,k1=max(k-1,0),min(k+1,len(Q)-1); t=Q[k1]-Q[k0]; t/=np.linalg.norm(t); r.append(d[k]@np.array([-t[1],t[0]]))
    return np.array(r)
import math
def res(q,cote=(-46.8,.3)):
    S,C,c=contours(q); g,d=(S[0],S[1]) if S[0][:,0].mean()<S[1][:,0].mean() else (S[1],S[0]); k=int(np.argmin(C[:,1])); pr=[(C[k,2]-cote[0])/cote[1]]
    return np.r_[dl(g,G),dl(d,D),dl(c,L),pr,(q[3])/math.radians(8),(q[6])/math.radians(15)]
for th in (25,35,45,55):
    s=least_squares(res,[-10.3,-47.2,math.radians(th),0,1.25,1.5,0],x_scale=[.2,.3,.1,.1,.1,.3,.1]); q=s.x; S,C,c=contours(q); k=int(np.argmin(C[:,1])); r=res(q)
    print("depart",th,"cout",round(s.cost,2),"x0 %.2f a0 %.2f angle %.1f lacet %.1f R %.2f t1 %.2f coupe %.1f"%(q[0],q[1],math.degrees(q[2]),math.degrees(q[3]),q[4],q[5],math.degrees(q[6])),"point bas",np.round(C[k],2),"saillie",round(float(yv(abs(C[k,0]),C[k,2])-C[k,1]),2)); print("   px gauche",np.round(r[:5],1),"droite",np.round(r[5:9],1),"levre",np.round(r[9:21],1))
    u=geo(q)[1]; p0=geo(q)[0]
    # bord avant et arriere du tube au niveau de la peau, dans le plan median
    n=np.array([0,1.,0]); n=n-(n@u)*u; n/=np.linalg.norm(n)
    for sg in(-1,1):
        m=p0+sg*q[4]*n; t=(float(yv(10.3,m[2]))-m[1])/u[1]; m=m+t*u; print("   tube a la peau :",np.round(m,2))
np.save("tube_fit.npy",q)
