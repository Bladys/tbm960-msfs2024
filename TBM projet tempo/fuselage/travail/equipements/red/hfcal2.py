# camera de z_960_dessus.jpg (F-HAHF, 960) calee sur des points connus ; puis place des coins arriere du panneau central du capot
import sys, json; sys.path.insert(0,"."); exec(open("red/pan1.py").read().split('if __name__=="__main__"')[0]); import cotes_fuselage as F
from scipy.spatial.transform import Rotation as Rot
w,h=2560,1707
top=lambda x,a,d=0.0: S.toit(np.array([x]),np.array([a]))[0]+np.array([0,d,0])
def trou(n):
    c=np.array(F.OUVERTURES[n][2]) if hasattr(F,"OUVERTURES") and n in F.OUVERTURES else None; return c
L=[("gps_d",(1274.8,802.0),top(-1.77,-162.0,.6)),("gps_g",(1287.2,804.8),top(1.77,-162.0,.6)),("tas",(1339.2,773.0),top(0,-188.1,.1)),("irid",(1393.2,737.2),top(0,-213.3,.5)),("com2",(1422.8,724.0),top(0,-227.3,.2)),("post_bd",(1118,974),top(-1.38,-96.8)),("post_bg",(1128,978),top(1.38,-96.8)),("post_hd",(1180,882),np.array([-1.4,32.2,-121.9])),("post_hg",(1191.2,883.2),np.array([1.4,32.2,-121.9]))]
uv=np.array([l[1] for l in L]); P=np.array([l[2] for l in L])
def proj_(q,P):
    R=Rot.from_rotvec(q[:3]).as_matrix(); X=(P-q[3:6])@R.T; return np.stack([w/2+q[6]*X[:,0]/X[:,2],h/2+q[6]*X[:,1]/X[:,2]],-1)
best=None
for f0 in (4000,7000,11000):
    for d0 in (300,600,900):
        # avion vu de l'avant, de haut, du cote gauche
        for az in (15,30,45):
            for el in (25,40):
                v=np.array([np.sin(np.radians(az))*np.cos(np.radians(el)),np.sin(np.radians(el)),np.cos(np.radians(az))*np.cos(np.radians(el))]); c=np.array([0,15,-120.])+v*d0; z=-v; x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(z,x); R=np.stack([x,y,z]); q0=np.r_[Rot.from_matrix(R).as_rotvec(),c,f0]
                r=least_squares(lambda q:(proj_(q,P)-uv).ravel(),q0,x_scale=np.r_[.1,.1,.1,50,50,50,2000],loss="soft_l1",max_nfev=300)
                if best is None or r.cost<best.cost: best=r
q=best.x; e=np.linalg.norm(proj_(q,P)-uv,axis=1); print("cout %.2f focale %.0f px, position"%(best.cost,q[6]),np.round(q[3:6],0)," ecarts px :"," ".join("%s %.1f"%(l[0],v) for l,v in zip(L,e)))
R=Rot.from_rotvec(q[:3]).as_matrix(); CAM["hfd"]=dict(pos=q[3:6].tolist(),R=R.tolist(),f=float(q[6]),k1=0.0,w=w,h=h)
for n,u in dict(disque=(1076.6,987.7),coin_d=(1041,1024),coin_g=(1075,1033)).items(): print("  %-8s x %.2f a %.2f (reste %.1f px)"%(n,*inv("hfd",u,-3,-80)))
J=np.linspace(-14,18,9); print("  joint du capot a -74.1 vu en"," ".join("(%.0f,%.0f)"%tuple(p) for p in cam("hfd",P3(J,np.full(9,-74.1)))[0]))
