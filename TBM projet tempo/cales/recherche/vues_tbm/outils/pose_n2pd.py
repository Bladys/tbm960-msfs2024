"""Pose simple de la photo N2PD (arriere), repere sol en mm : X droite avion, Y avant, Z haut, origine sous l'axe des roues principales. f = 32 mm EXIF = 5120 px."""
import numpy as np, json, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
W,H=5760,3840; T=1937.0; EMP=2914.0; RP=223.5; HP=190.5; RN=177.8; HN=158.0
def proj(v,X,f):
    X=np.asarray(X,float).reshape(-1,3); Y=(X-v[3:6])@Rot.from_rotvec(v[:3]).as_matrix().T; return np.c_[W/2+f*Y[:,0]/Y[:,2],H/2+f*Y[:,1]/Y[:,2]]
def init(pos,cible):
    F=np.array(cible,float)-pos; F/=np.linalg.norm(F); r=np.cross(F,[0,0,1.]); r/=np.linalg.norm(r); d=np.cross(F,r); return np.r_[Rot.from_matrix(np.vstack([r,d,F])).as_rotvec(),pos]
# observations : (point 3D, pixel, sigma)
t=np.linspace(0,2*np.pi,181)
def tore(x,y,h,R,r,n=24):          # silhouette du pneu : tore (rayon exterieur R, demi-largeur r)
    a=np.linspace(0,2*np.pi,n,endpoint=False); A,B=np.meshgrid(t,a); ell=(R-r*.9)+.9*r*np.cos(B); return np.c_[(x+r*np.sin(B)).ravel(),(y+ell*np.cos(A)).ravel(),(h+ell*np.sin(A)).ravel()]
LM=tore(-T,0,HP,RP,71); RM=tore(T,0,HP,RP,71); NW=tore(0,EMP,HN,RN,62.9)
def cercle(x,y,h,r): return np.c_[np.full(181,x),y+r*np.cos(t),h+r*np.sin(t)]
JR=cercle(T-56,0,HP,122)           # rebord de jante interieur droit (diametre exterieur 244 mm)
def res(v,det=False):
    f=np.exp(v[6])*5120; g=lambda X:proj(v,X,f); a,b,c,j=g(LM),g(RM),g(NW),g(JR)
    e=dict(LM_haut=(a[:,1].min()-2343.2)/1.0, LM_centre=(proj(v,[[-T,0,HP+RP]],f)[0,0]-2341.3)/1.5, LM_droite=(a[:,0].max()-2374)/1.5,
           RM_haut=(b[:,1].min()-2303.2)/1.0, RM_gauche=(b[:,0].min()-3789.2)/1.0, RM_droite=(b[:,0].max()-3893)/2.5, J_g=(j[:,0].min()-3796.8)/1.0, J_d=(j[:,0].max()-3829.5)/1.0, J_h=(j[:,1].min()-2339)/1.0,
           NW_droite=(c[:,0].max()-2971.3)/1.5, NW_haut=(c[:,1].min()-2282)/3, f=v[6]/.02)
    return e if det else np.array(list(e.values()))
if __name__=="__main__":
    best=None
    for dx in (-2500,-1500,-500):
        r=least_squares(res,np.r_[init(np.array([dx,-13200,1700.]),[-1200,0,900]),0],x_scale=[.01,.01,.01,200,200,100,.02],loss="soft_l1",max_nfev=200)
        if best is None or r.cost<best.cost: best=r
    v=best.x; print("cout",round(best.cost,2),"f",round(np.exp(v[6])*5120),"position camera mm",v[3:6].round(0)); print({k:round(float(x),2) for k,x in res(v,True).items()}); json.dump(list(map(float,v)),open(sys.path[0]+"/pose_n2pd.json","w"))
