import numpy as np, math
from scipy.optimize import least_squares
np.set_printoptions(precision=3,suppress=True,linewidth=170)
# repere local de la came vu de dessous : x = X, y = Y (vers le haut de l'avion), z = Z ; dessous a Y0=0, trous dans ce plan
H=dict(h1=(-1.751,0,.689),h2=(-1.351,0,1.090),h4=(1.695,0,.271),h3=(.253,0,-1.708))
V10=dict(h1=(320,352.5),h2=(358,347),h3=(481,397.2),h4=(606,361.3)); V11=dict(h4=(326,381),h3=(461.8,351.2),h2=(613.3,398.4),h1=(647,390))
C=np.array([475,356.])
def Rq(w):
    t=np.linalg.norm(w)
    if t<1e-9: return np.eye(3)
    k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def proj(p,f,P):
    q=np.asarray(P,float)@Rq(p[:3]).T+p[3:6]; return C+f*q[:,:2]/q[:,2:3]
# pose de depart : camera regardant, image x a droite, y vers le bas
def depart(vue,elev,dist):
    e=math.radians(elev); s=1 if vue==10 else -1
    # a l'envers (oreilles en haut) : haut de l'image = -Y. vue 10 depuis l'arriere : x image = +X ; profondeur = +Z
    # base camera en coordonnees piece : right, down, fwd
    fwd=np.array([0,math.sin(e),s*math.cos(e)]); right=np.array([s*1.0,0,0]); down=np.cross(fwd,right); R=np.stack([right,down,fwd]); 
    if np.linalg.det(R)<0: raise SystemExit("main")
    th=math.acos(np.clip((np.trace(R)-1)/2,-1,1)); w=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]); 
    if th>3.1: 
        A=(R+np.eye(3))/2; i=np.argmax(np.diag(A)); k=A[:,i]/math.sqrt(A[i,i]); w=k*th
    else: w=w/(2*math.sin(th))*th
    return np.r_[w,0,0,dist]
def cale(V,vue,f,elev=20,dist=15):
    k=list(V); P=np.array([H[i] for i in k]); I=np.array([V[i] for i in k]); s=least_squares(lambda p:(proj(p,f,P)-I).ravel(),depart(vue,elev,dist),method="lm",max_nfev=4000); return s.x,np.abs(s.fun).max(),(s.fun**2).mean()**.5
def rayon(p,f,uv):
    R=Rq(p[:3]); o=-R.T@p[3:6]; d=R.T@np.array([(uv[0]-C[0])/f,(uv[1]-C[1])/f,1.0]); return o,d/np.linalg.norm(d)
def coupe(p,f,uv,axe,val): o,d=rayon(p,f,uv); t=(val-o[axe])/d[axe]; return o+t*d
if __name__=="__main__":
    for f in (900,1100,1250,1370,1500,1700):
        a,b=cale(V10,10,f),cale(V11,11,f); print("f",f,"vue10 max %.2f rms %.2f"%a[1:],"vue11 max %.2f rms %.2f"%b[1:])
        pa,pb=a[0],b[0]
        print("  dessus came vue10 (bord ar bras bas, y=398 en x=100..): Y au Z -.50:",coupe(pa,f,(100,398.5),2,-.50)[:2],coupe(pa,f,(700,403),2,-.50)[:2],"dessous:",coupe(pa,f,(100,373),2,-.5)[:2],coupe(pa,f,(700,378.5),2,-.5)[:2])
        print("  trou oreille -X face ar",coupe(pa,f,(34,297.5),2,-.5)[:2],"pointe",coupe(pa,f,(33,274.5),2,-.5)[:2],"bord ext haut",coupe(pa,f,(12,290),2,-.5)[:2],"bas",coupe(pa,f,(17,395),2,-.5)[:2])
        print("  oreille +X trou",coupe(pa,f,(883,299),2,-.5)[:2],"pointe",coupe(pa,f,(880,277),2,-.5)[:2],"bord ext",coupe(pa,f,(901,350),2,-.5)[:2],"bout bras",coupe(pa,f,(906,400),2,-.5)[:2])
        # vue avant : ligne de pied de la face avant de l'oreille sur le dessous
        g=coupe(pb,f,(75,360),1,0); h=coupe(pb,f,(870,355.5),1,0); print("  vue11 pied face avant oreille : +X",g,"-X",h)
        for n,(u,v),z in (("trou +X",(61,304.5),g[2]),("pointe +X",(61,280),g[2]),("ext +X",(43,350),g[2]),("trou -X",(889,300),h[2]),("pointe -X",(885,277.5),h[2]),("ext -X",(906,350),h[2])): print("   ",n,coupe(pb,f,(u,v),2,z)[:2])
