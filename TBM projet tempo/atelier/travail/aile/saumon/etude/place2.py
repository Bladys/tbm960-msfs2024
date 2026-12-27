import sys; src=open(sys.argv[2]+"/leve2.py",encoding="utf-8").read(); exec(src[:src.index('if __name__')])
P=np.array(J["P"]); N=np.array(J["N"]); C=cN[3:6]; RN=Ro.from_rotvec(cN[:3]).as_matrix(); fN=math.exp(cN[6])
# profondeur signee sous la peau corrigee : plus proche point d'un nuage dense
Q_=np.arange(228,256,.1); V_=np.r_[np.arange(-14,14.01,.1)]; qq,vv=np.meshgrid(Q_,V_,indexing="ij"); PP=pt(qq,vv).reshape(-1,3); NN=nm(qq,vv).reshape(-1,3)
from scipy.spatial import cKDTree; KD=cKDTree(PP)
def prof(X): d,i=KD.query(np.asarray(X,float).reshape(-1,3),k=6); w=1/np.maximum(d,1e-6); return (((np.asarray(X,float).reshape(-1,3)[:,None]-PP[i])*NN[i]).sum(-1)*w).sum(1)/w.sum(1)
def Rphare(l,s,r=0):
    n=np.array([-math.sin(l)*math.cos(s),math.sin(s),math.cos(l)*math.cos(s)]); x=np.cross([0,1,0],n); x/=np.linalg.norm(x); y=np.cross(n,x); return np.stack([x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r),n],1)
L,H,D=137*MM/2,82.5*MM/2,55.6*MM; e=.12
coinsP=np.array([(sx*(L-u),sy*(H-w),z) for sx in (-1,1) for sy in (-1,1) for u,w in ((e,0),(0,e)) for z in (0,-D)]+[(x,sy*H,z) for x in np.linspace(-L+e,L-e,7) for sy in (-1,1) for z in (0,-D*.5,-D)])
u=(C-P[:3])/np.linalg.norm(C-P[:3]); print("rayon",u)
for lac in (4,5.5,7.5):
    for rl in (5,6.4):
        R=Rphare(math.radians(lac),math.radians(-2.5),math.radians(rl))
        for t in (0,.5,1,1.5,2,2.5,3):
            o=P[:3]+t*u; b=min((prof(coinsP@R.T+o+[0,dy,0]).max(),dy) for dy in np.arange(-.5,.51,.05)); print("phare lacet %.1f roulis %.1f t %.1f"%(lac,rl,t),o,"marge %.2f a dy %.2f"%b)
print("G.PHARE",prof(coinsP@Rphare(math.radians(7.5),math.radians(-2.5),math.radians(6)).T+np.array([238.2,3.8,-137.9])).max())
# cloison
arc=np.array([(995,535),(955,590),(940,650),(945,700),(965,745),(1018,793)],float)
for x0 in (239.5,240,240.5,241):
    d=np.stack([(arc[:,0]-WN[0]/2)/fN,(arc[:,1]-WN[1]/2)/fN,np.ones(len(arc))],1)@RN; n=np.array([math.cos(math.radians(6)),math.sin(math.radians(6))*-1,0]); p0=np.array([x0,3.8,-138]); 
    n=np.array([1,-math.tan(math.radians(6)),0])*-1; t=((p0-C)@n)/(d@n); X=C+t[:,None]*d; print("cloison x0",x0,"arc",X.tolist() if 0 else np.round(X,2).tolist(),"sous peau",np.round(prof(X),2))
Bn=np.stack([[0,0,-1.0],[0,1.0,0],[1.0,0,0]],1)
an=np.linspace(-90,90,9); pts=[(.885-.885*math.cos(math.radians(a)),.885*math.sin(math.radians(a)),h) for a in an for h in (0,.43)]+[inc(s,z) for s,z in ((.05,.82),(.05,-.82),(1.0,.82),(1.0,-.82),(1.69,.5),(1.69,-.5))]+[(3.63,z,1.9) for z in (.54,-.54)]+[(1.45,z,1.9) for z in (.54,-.54)]+[(x,z,2.33) for x in (3.82,3.97) for z in (.5,-.5)]+[(3.26,z,.38) for z in (.88,-.88)]
pts=np.array(pts); un=(C-N[:3])/np.linalg.norm(C-N[:3]); print("rayon nav",un)
for yaw in (0,-5.8):
    R=Ro.from_euler("zyx",[6,yaw,0],degrees=True).as_matrix()@Bn
    for t in (0,1,1.5,2,2.5,3):
        o=N[:3]+t*un; b=min((prof(pts@R.T+o+[0,dy,0]).max(),dy) for dy in np.arange(-.5,.51,.05)); print("nav lacet %.1f t %.1f"%(yaw,t),o,"marge %.2f dy %.2f"%b)
