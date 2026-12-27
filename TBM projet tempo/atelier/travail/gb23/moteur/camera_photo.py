import sys, itertools
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gb23")
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import cotes_gb23 as G
C=G.C_CAPOT
def P(n,s=1):
    x,h,a=C[n]; return (s*x,h,a)
L=[(P("A"),(1018,341)),(P("B"),(1335,363)),(P("A",-1),(925,428)),(P("B",-1),(1281,434)),(P("C",-1),(880,576)),(P("D",-1),(1180,607)),(P("E",-1),(893,942)),(P("F",-1),(1222,992)),(P("G",-1),(1268,915)),(P("H",-1),(1255,870)),
   ((-296,768,-631),(27,212)),((-296,554,-631),(55,460)),((-296,822,-284),(374,174)),((-296,554,-284),(397,493)),((296,822,-284),(686,30)),((-294,148,-263),(475,910)),((-294,298,-263),(475,745)),((-294,-2,-263),(475,1073))]
X=np.array([q[0] for q in L],float); U=np.array([q[1] for q in L],float)
def proj(p,X):
    Y=(np.atleast_2d(np.asarray(X,float))-p[3:6])@Rotation.from_rotvec(p[:3]).as_matrix().T; return np.stack([p[7]+p[6]*Y[:,0]/Y[:,2],p[8]+p[6]*Y[:,1]/Y[:,2]],1)
if __name__=="__main__":
    best=None
    for d,az,el,f in itertools.product((2200,4000,7000),(15,35),(10,25),(2000,4500)):
        e=np.radians(el); z=np.radians(az); C0=np.array((-d*np.cos(e)*np.cos(z),400+d*np.sin(e),d*np.cos(e)*np.sin(z))); w=np.array([0,400,0])-C0; w/=np.linalg.norm(w); x=np.cross(w,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(w,x)
        p0=np.r_[Rotation.from_matrix(np.stack([x,y,w])).as_rotvec(),C0,f,820,600]
        r=least_squares(lambda p:np.r_[(proj(p,X)-U).ravel(),(p[7]-820)/80,(p[8]-600)/80],p0,loss="soft_l1",f_scale=8,max_nfev=500)
        if best is None or r.cost<best.cost: best=r
    p=best.x; print("cout %.0f camera"%best.cost,p[3:6].round(),"f",p[6].round(),"centre",p[7:].round())
    for q,a,b in zip(L,proj(p,X),U): print(q[0],a.round(),b,(a-b).round(1))
    np.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gb23/moteur/cam.npy",p)
    def rayon(u,v,axe,val):
        """point de la photo ramene sur le plan axe = val"""
        R=Rotation.from_rotvec(p[:3]).as_matrix(); d=R.T@np.array([(u-p[7])/p[6],(v-p[8])/p[6],1.0]); t=(val-p[3+axe])/d[axe]; return (p[3:6]+t*d).round(1)
    for nom,uv in dict(bo_hg=(657,655),bo_hd=(725,665),bo_bg=(667,861),bo_bd=(728,870),fente_hg=(681,720),fente_bd=(702,815),alu_hg=(737,697),alu_bg=(737,833),alu_hd=(862,712),alu_bd=(862,845),alu_clair_h=(740,712),alu_clair_b=(740,757)).items():
        print(nom,uv,*["x%d -> h %.0f a %.0f"%(x,*rayon(*uv,0,x)[1:]) for x in (-96,-112,-130,-160)])
