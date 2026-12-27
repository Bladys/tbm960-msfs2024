# cambl.py : cale la vue arriere BL7C0508 (N2PD, 5760 x 3840) sur les points du modele ; braquages inconnus
import sys, json, numpy as np; sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
from PIL import Image, ImageDraw
import mouv_fus_empennage as M, cotes_fuselage as F, surface_fuselage as S
W0,H0=5760,3840; SRC="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/empennage/photos/bl7c0508_orig.jpg"
X_BOUT=lambda a: 98.1-max(-363.6-a,0)*.063
xt=X_BOUT(float(M.bf_plan(92.0))); te=lambda x:(x,float(M.milieu_plan(x,M.bf_plan(x))),float(M.bf_plan(x)))
sg=S.flanc([7.9],[-312.6],1)[0]
O=[ # nom, pixel, H, groupe, sigma px
 ("feu",(3936.4,1620.4),(0,20.25,-403.6),"",2),("sommet facette",(3941.6,1552),(0,24.0,-403.6),"",4),
 ("direction haut",(3845.8,62.2),(0,103.65,-400.25),"dir",3),("saumon haut",(3742,217),(0,103.72,-374.05),"",5),
 ("NAV g ext ar",(3564.9,772.2),(8.2,73.9,-364.4),"",8),("NAV g ext av",(3515.6,808.6),(8.0,74.6,-353.3),"",8),("NAV d ext ar",(3829.3,775),(-8.2,73.9,-364.4),"",8),
 ("quille g av bas",(3285.5,2250.5),(8.2,-22.0,-278.2),"",4),("quille g av pied",(3294.5,2175),(6.4,-16.5,-274.3),"",5),("quille g ar bas",(3440.2,2094.5),(8.2,-8.1,-326.8),"",3),
 ("quille d av bas",(3494,2249),(-8.2,-22.0,-278.2),"",4),("quille d av pied",(3456.2,2172.5),(-6.4,-16.5,-274.3),"",5),("quille d ar bas",(3677,2089),(-8.2,-8.1,-326.8),"",3),("quille d ar pied",(3672,1968),(-6.9,.3,-331.0),"",6),
 ("prof g bout",(2091.4,1480),te(xt),"pg",5),("prof d bout",(5435.7,1453.1),te(xt),"pd",5),("prof g emplanture",(3873.7,1671),(2.6,te(2.6)[1],te(2.6)[2]),"pg",4),("prof d emplanture",(3954,1673),(-2.6,te(2.6)[1],te(2.6)[2]),"pd0",4),
 ("statique g",(3301.3,1874.7),tuple(sg),"",4),
 ("pneu g",(2340,2343),(76.3,F.de_empennage(5.19,.425)[0] if False else -(1.4882-.425)/.0254+0,43.25-5.19/.0254),"",40),
]
O=[o for o in O if o[0]!="pneu g"]
U=np.array([o[1] for o in O],float); G=[o[3] for o in O]; SG=np.array([o[4] for o in O],float)
def pts(v):
    p,d=v[7],v[8]; m=M.pose(None,dict(direction=d,profondeur=p,tab_dir=0,tab_prof=0)); L=[]
    for o in O:
        q=np.array(o[2],float); g=o[3]
        if g=="dir": q=F.applique(m["QUEUE_DIRECTION"],[q])[0]
        if g=="pg": q=F.applique(m["QUEUE_PROFONDEUR_G"],[q])[0]
        if g in("pd","pd0"):
            if q[0]>0: q=q*[-1,1,1]
            q=F.applique(m["QUEUE_PROFONDEUR_D"],[q])[0]
        L.append(q)
    return np.array(L)
def pr(v,P):
    f=np.exp(v[0])*1000; X=(np.asarray(P,float)-v[4:7])@Rot.from_rotvec(v[1:4]).as_matrix().T; u=X[...,:2]/X[...,2:]; k=v[9] if len(v)>9 else 0; u=u*(1+k*(u**2).sum(-1,keepdims=True)); return np.stack([W0/2+f*u[...,0],H0/2+f*u[...,1]],-1)
def base(pos,c):
    f=np.array(c,float)-pos; f/=np.linalg.norm(f); r=np.cross(f,[0,1.,0]); r/=np.linalg.norm(r); return np.vstack([r,np.cross(f,r),f])
def fit(k1=False):
    best=None
    for D in (300,450,700):
        for lat in (60,140):
            pos=np.array([lat,20,-403.6-D],float); v0=np.r_[np.log(4.0*D/300),Rot.from_matrix(base(pos,(30,0,-300))).as_rotvec(),pos,-10,0]+0
            if k1: v0=np.r_[v0,0.0]
            r=least_squares(lambda v:np.r_[((pr(v,pts(v))-U)/SG[:,None]).ravel(),(v[7]+10)/20,(v[8])/6]+0,v0,loss="soft_l1",x_scale=np.r_[.05,.02,.02,.02,20,5,20,3,3,*([.02] if k1 else [])],max_nfev=3000)
            if best is None or r.cost<best.cost: best=r
    return best.x
try: V=np.load("cambl.npy")
except Exception: V=None
if __name__=="__main__":
    for k in (False,True):
        V=fit(k); e=pr(V,pts(V))-U; print("k1",k,"f %.0f pos %s profondeur %.1f direction %.1f k1 %s"%(np.exp(V[0])*1000,np.round(V[4:7],1),V[7],V[8],np.round(V[9:],4)),"eqm %.2f"%np.sqrt((e**2).mean()))
        for o,d in zip(O,e): print("   %-20s %6.1f %6.1f"%(o[0],*d))
    np.save("cambl.npy",V)
