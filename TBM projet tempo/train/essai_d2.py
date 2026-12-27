# Cherche ce qui explique l'ecart de la photo de droite : point principal libre, distorsion, ou position des joints a droite.
import cotes_photos as Q, numpy as np, math
from scipy.optimize import least_squares
np.set_printoptions(precision=1,suppress=True)
d=Q.PH["D"]
def res2(v,mode,brut=False):
    p=v[:12]; cam=Q.Cam(p,d["centre"],-1)
    if "pp" in mode: cam.o=np.array([3000+v[12]*1000,2000+v[13]*1000])
    q=Q.points3d(-1,p)
    if "joints" in mode:
        for n,k in (("joint av porte",14),("joint ar porte",15)): x,y,a=q[n]; q[n]=(x,y,a+v[k])
        for n,k in (("joint av haut",14),("joint ar haut",15)): x,y,a=q[n]; q[n]=(x,y,a+v[k])
    r=[]
    for n,m in d["obs"].items():
        e=cam(q[n])-np.array(m); r+=list(e if brut else e/Q.SIG.get(n,1))
    if brut: return np.array(r).reshape(-1,2)
    return np.array(r+[(p[7]+46.3)/.5,(p[8]+53.65)/1.5,(p[9]+47.4)/1.5,(p[10]+53.65)/3,p[11]/.5,v[12]/.3,v[13]/.3,v[14]/2,v[15]/2])
for mode in ("rien","pp","joints","pp joints"):
    best=None
    for f in (4,6,9):
        for D in (-300,-500,-900):
            for a0 in (-100,0,80):
                v0=[f,D,10,a0,0,0,0,-46.3,-53.65,-47.4,-53.65,0,0,0,0,0]
                r=least_squares(res2,v0,args=(mode,),x_scale=[1,300,20,60,.1,.1,.1,1,1,1,1,1,.3,.3,1,1],loss="soft_l1",f_scale=2.0,max_nfev=300)
                if best is None or r.cost<best.cost: best=r
    v=best.x; print("==",mode,"cout %.1f f %.0f cam %s rot %s k1 %.3f pp %s joints %s a_axe %.2f y %.2f %.2f %.2f"%(best.cost,v[0]*1000,np.round(v[1:4]),np.round(np.degrees(v[4:7]),1),v[11]/10,np.round(v[12:14]*1000),np.round(v[14:16],2),*v[7:11]))
    print("   ",{n:(round(float(e[0]),1),round(float(e[1]),1)) for n,e in zip(d["obs"],res2(v,mode,True))})
