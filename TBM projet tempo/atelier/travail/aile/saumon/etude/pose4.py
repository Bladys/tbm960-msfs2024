# suite de pose3 : cloison et feu de position avec la camera recalee ; vis relevees
import sys, io, contextlib
src=open(sys.argv[2]+"/pose3.py",encoding="utf-8").read(); 
with contextlib.redirect_stdout(io.StringIO()): exec(src)
RN=Ro.from_rotvec(c2[:3]).as_matrix(); fN=math.exp(c2[6])
def rayon(px): px=np.asarray(px,float).reshape(-1,2); return np.stack([(px[:,0]-WN[0]/2)/fN,(px[:,1]-WN[1]/2)/fN,np.ones(len(px))],1)@RN
# vis relevees sur la surface avec la camera recalee
cN[:]=c2; CAM["N"]=(lambda X: proj(c2,X,WN),c2[3:6])
print("vis relevees (q, v) :"); 
for px in VI: p,e_=leve(px,"N"); print("  ",px,"q %.2f v %.2f err %.1f"%(-p[0],p[1],e_))
table("joint interieur",JIp[::2],"N"); table("joint exterieur",JEp,"N")
arc=np.array([(995,535),(955,590),(940,650),(945,700),(965,745),(1018,793)],float); 
for x0 in (240.6,241.0,241.3,241.6):
    n=np.array([math.cos(rad(6.2)),math.sin(rad(6.2)),0]); p0=np.array([x0,3.8,-138.]); d=rayon(arc); t=((p0-C)@n)/(d@n); X=C+t[:,None]*d; print("cloison x0",x0,np.round(X,2).tolist(),"sous peau",np.round(prof(X),2))
nav=dict(vh=(1164.8,604),vb=(1167,683),onglet=(1436.5,639.6),t1h=(1337,609),t4h=(1393,611),t1=(1338.7,637),t4=(1393,637.8),t1b=(1338.7,662),t4b=(1393,663.5),p1h=(1197,589.6),p1b=(1200.9,695.7),s1h=(1236.5,587),s1b=(1240.9,694.8),s3h=(1296,609),s3b=(1298.7,664)); cles=list(NAVP); Ln=np.array([NAVP[k] for k in cles]); In=np.array([nav[k] for k in cles])
Bn=np.stack([[0,0,-1.0],[0,1.0,0],[1.0,0,0]],1)
def poseN(p): return Ro.from_rotvec(p[3:]).as_matrix()@Ro.from_euler("z",6.2,degrees=True).as_matrix()@Bn,p[:3]
an=np.linspace(-90,90,9); pts=[(.885-.885*math.cos(rad(a)),.885*math.sin(rad(a)),h) for a in an for h in (0,.43)]+[inc(s,z) for s,z in ((.05,.82),(.05,-.82),(1.0,.82),(1.0,-.82),(1.69,.5),(1.69,-.5))]+[(3.63,z,1.95) for z in (.54,-.54)]+[(1.45,z,1.95) for z in (.54,-.54)]+[(x,z,2.33) for x in (3.82,3.97) for z in (.5,-.5)]+[(3.26,z,.38) for z in (.88,-.88)]; pts=np.array(pts)
def rn(p,sg,m): R,o=poseN(p); return np.r_[((proj(c2,Ln@R.T+o,WN)-In)/sg).ravel(),p[3:]/rad(4),np.maximum(prof(pts@R.T+o)+m,0)/.05]
for nom,sg,m in (("libre",1.5,-99),("sous la peau",3,.12)):
    s=least_squares(rn,np.array([240.8,4.2,-138.5,0,0,0]),args=(sg,m),x_scale=[1,1,1,.05,.05,.05]); R,o=poseN(s.x); e_=proj(c2,Ln@R.T+o,WN)-In; print("nav",nom,o,"rot",np.degrees(s.x[3:]),"ecart eff %.1f px"%np.sqrt((e_**2).mean()),"marge %.2f"%prof(pts@R.T+o).max(),"diode position",R@np.array(inc(.42,0))+o,"onglet",R@np.array([3.8,0,2.33])+o)
for x in (240.6,240.9,241.2,241.5,241.8):
    f=lambda p: rn(np.r_[x,p],3,-99); s=least_squares(f,np.array([4.2,-138.5,0,0,0]),x_scale=[1,1,.05,.05,.05]); R,o=poseN(np.r_[x,s.x]); e_=proj(c2,Ln@R.T+o,WN)-In; print("nav x impose",o,"rot",np.degrees(s.x[2:]),"ecart eff %.1f px"%np.sqrt((e_**2).mean()),"marge %.2f"%prof(pts@R.T+o).max(),"diode",R@np.array(inc(.42,0))+o)
print("G.FEU_NAV",G.FEU_NAV,"G.PHARE",G.PHARE)
