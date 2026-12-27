# Calage des deux photos de cote du TBM 960 (F-HAHF a gauche, N961PG a droite) sur les cotes du nez, puis mesure du train avant.
import sys,math,json
import numpy as np
from scipy.optimize import least_squares
sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/source")
import cotes as C, cotes_moteur as K
A=-3.85; TIP=C.A_CONE_AV
hau=lambda s:float(K.hauteur(s)); cre=lambda s:float(K.creux(s))
V=lambda x0,y0,w:(lambda X,Y:(x0+X*w/1172,y0+Y*w/1172))
L1=V(0,0,5242); L2=V(200,1100,1500); L3=V(980,1700,400); L4=V(980,1650,650)
R1=V(0,0,5000); R2=V(3900,1500,1900); R3=V(4430,2230,500); R4=V(3950,2150,800)
def nez(sg): return {"pointe":(0,0,TIP),"capot av haut":(0,10.15,A-.25),"capot av flanc":(sg*10.12,0,A-.25),"joint av haut":(0,hau(32),A-32.0),"joint av porte":(sg*20.25,-6.12,A-31.3),
  "joint ar haut":(0,hau(69.5),A-69.5),"joint ar porte":(sg*25.62,-7.28,A-69.3),"levre nez":(sg*9.85,-16.0,A-2.15),"levre joint":(sg*11.18,-15.9,A-4.25)}
PH={"G":dict(centre=(2621,1747.5),sg=1,obs={"pointe":L2(115,326),"capot av haut":L2(345,243),"capot av flanc":L2(341,326),"joint av haut":L2(627,220),"joint av porte":L2(612,392),"joint ar haut":L2(965,200),"joint ar porte":L2(953,408),
      "levre nez":L2(349,470),"levre joint":L2(369,470),"axe av":L4(240,732),"sol av":L4(240,850),"sol pr":L1(550,497),"sol pr2":L1(507,455)}),
    "D":dict(centre=(3000,2000),sg=-1,obs={"pointe":R2(1110,320),"capot av haut":R2(850,222),"capot av flanc":R2(841,320),"joint av haut":R2(553,200),"joint av porte":R2(524,377),"joint ar haut":R2(230,183),"joint ar porte":R2(203,386),
      "levre nez":R2(834,455),"levre joint":R2(806,455),"axe av":R2(494.5,729),"sol av":R2(496,784),"sol pr":R1(664,664),"sol pr2":R1(848,603)})}
SIG={"levre nez":2,"levre joint":2,"joint av haut":2,"joint ar haut":2,"sol pr":4,"sol pr2":4,"sol av":2,"axe av":1.5,"capot av haut":2}
def rot(r):
    t=np.linalg.norm(r)
    if t<1e-12: return np.eye(3)
    k=np.asarray(r)/t; Kx=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(t)*Kx+(1-math.cos(t))*Kx@Kx
class Cam:
    def __init__(s,p,centre,sg): s.f=p[0]*1000; s.c=np.array(p[1:4]); s.R=rot(p[4:7])@np.array([[0,0,-sg*1.0],[0,-1,0],[-sg*1.0,0,0]]); s.o=np.array(centre); s.k=p[11]/10
    def __call__(s,q):
        v=s.R@(np.asarray(q,float)-s.c); u=v[:2]/v[2]; return s.o+s.f*u*(1+s.k*(u@u))
    def droit(s,m):
        w=(np.asarray(m,float)-s.o)/s.f; u=w.copy()
        for _ in range(20): u=w/(1+s.k*(u@u))
        return u
    def plan(s,m,x): d=s.R.T@np.r_[s.droit(m),1.0]; t=(x-s.c[0])/d[0]; return s.c+t*d
def points3d(sg,p):
    q=nez(sg); an,yn,ya,yp=p[7:11]; q["axe av"]=((5.03 if sg>0 else -1.6),ya,an); q["sol av"]=(0,yn,an); q["sol pr"]=(sg*76.26,yp,an-114.76); q["sol pr2"]=(-sg*76.26,yp,an-114.76); return q
def res(p,d,brut=False):
    cam=Cam(p,d["centre"],d["sg"]); q=points3d(d["sg"],p); r=[]
    for n,m in d["obs"].items():
        e=cam(q[n])-np.array(m); r+=list(e if brut else e/SIG.get(n,1))
    if brut: return np.array(r)
    return np.array(r+[(p[7]+46.3)/1.0,(p[8]+53.65)/1.5,(p[9]+47.4)/1.5,(p[10]+53.65)/3,p[11]/1.5])
CAM={}
if __name__=="__main__":
    for cle,d in PH.items():
        best=None
        for f in (3,5,8,12):
            for D in (300,500,800,1200):
                p0=[f,d["sg"]*D,10,-80,0,0,0,-46.3,-53.65,-47.4,-53.65,0]
                r=least_squares(res,p0,args=(d,),x_scale=[1,300,20,60,.1,.1,.1,1,1,1,1,1],loss="soft_l1",f_scale=2.0,max_nfev=400)
                if best is None or r.cost<best.cost: best=r
        p=best.x; CAM[cle]=list(map(float,p)); cam=Cam(p,d["centre"],d["sg"])
        print("==",cle,"focale %.0f px camera %s rot %s cout %.1f | axe av a %.2f, sol av y %.2f, axe y %.2f, sol pr y %.2f, k1 %.3f"%(p[0]*1000,np.round(p[1:4],0),np.round(np.degrees(p[4:7]),2),best.cost,*p[7:11],p[11]/10))
        e=res(p,d,True).reshape(-1,2); print("   ",{n:(round(float(a),1),round(float(b),1)) for n,(a,b) in zip(d["obs"],e)})
    json.dump(CAM,open("cotes_photos.json","w"))
