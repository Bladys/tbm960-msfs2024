"""camera simple de la photo N4MD calee sur les trois pneus, puis mesure des cales jaunes. Repere : x a gauche de l'avion, y haut depuis le sol, a vers le nez (pouces)."""
import numpy as np, json, sys
from scipy.optimize import least_squares
W,H=6000,4000
def Rm(yaw,pit,rol):
    # direction de visee
    f=np.array([np.sin(yaw)*np.cos(pit),np.sin(pit),np.cos(yaw)*np.cos(pit)])   # (x gauche, y haut, a avant)
    # repere (x gauche, y haut, a avant) : x gauche ^ y haut = a ? gauche^haut : (1,0,0)^(0,1,0)=(0,0,1)=avant -> direct
    up=np.array([0,1,0.]); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); r2=c*r+s*u; u2=-s*r+c*u
    return np.array([r2,-u2,f])
def proj(p,X):
    f,yaw,pit,rol=p[0],p[1],p[2],p[3]; pos=np.array(p[4:7]); q=(np.asarray(X,float)-pos)@Rm(yaw,pit,rol).T; return np.c_[W/2+f*q[:,0]/q[:,2],H/2+f*q[:,1]/q[:,2]]
t=np.linspace(0,2*np.pi,181); b=np.linspace(0,2*np.pi,24,endpoint=False); A,B=np.meshgrid(t,b)
def tore(x,y,a,R,r): e=(R-r)+r*np.cos(B); return np.c_[(x+r*np.sin(B)).ravel(),(y+e*np.sin(A)).ravel(),(a+e*np.cos(A)).ravel()]
MR,MW,NR,NW=8.8,5.6,7.0,4.95
hM,hN=7.5,6.1
def res(p,det=False):
    r=[]; n=[]
    D=proj(p,tore(-76.26,hM,-160.85,MR,MW/2)); G=proj(p,tore(76.26,hM,-160.85,MR,MW/2)); N=proj(p,tore(0,hN,-45.45,NR,NW/2))
    add=lambda nm,v,s=1.: (r.append(v/s),n.append(nm))
    add("D droite",D[:,0].max()-2796); add("D haut",D[:,1].min()-2633,2)
    add("G gauche",G[:,0].min()-3613); add("G droite",G[:,0].max()-3777,3); add("G haut",G[:,1].min()-2548)
    add("N gauche",N[:,0].min()-4316); add("N droite",N[:,0].max()-4473); add("N haut",N[:,1].min()-2735); 
    h=proj(p,[[0-1.6,hN,-45.45]])[0]; add("N moyeu x",h[0]-4373,3); add("N moyeu y",h[1]-2824,3)
    h=proj(p,[[76.26-1.5,hM,-160.85]])[0]; add("G moyeu x",h[0]-3681,3); add("G moyeu y",h[1]-2636,3)
    f,yaw,pit,rol=p[:4]; add("horizon",(H/2+f*np.tan(pit))-1988,15)
    add("roulis",np.degrees(rol),1)
    if det: return n,np.array(r)
    return np.array(r)
def coupe(p,P,n,d):
    f,yaw,pit,rol=p[:4]; pos=np.array(p[4:7]); R=Rm(yaw,pit,rol); P=np.atleast_2d(np.asarray(P,float)); q=np.c_[(P[:,0]-W/2)/f,(P[:,1]-H/2)/f,np.ones(len(P))]@R; n=np.asarray(n,float); k=(d-pos@n)/(q@n); return pos+q*k[:,None]
if __name__=="__main__":
    best=None
    for f0 in (3500,4500,6000):
        for ang in (20,30,40):
            # camera a droite de l'avion (x negatif), en avant ; regarde vers la gauche-arriere
            d=430; c=np.array([-np.cos(np.radians(ang))*d,60,-120+np.sin(np.radians(ang))*d]); v=np.array([20,40,-150])-c; yaw=np.arctan2(v[0],v[2]); s=least_squares(res,[f0,yaw,0,0,*c],x_scale=[500,.05,.02,.02,20,5,20],loss="soft_l1",max_nfev=400)
            if best is None or s.cost<best.cost: best=s
    p=best.x; print("cout",round(best.cost,2),"f %.0f px, yaw %.1f, pit %.2f, rol %.2f, pos"%(p[0],*np.degrees(p[1:4])),p[4:7].round(1))
    n,r=res(p,True); print({a:round(float(b),1) for a,b in zip(n,r)})
    json.dump(list(map(float,p)),open(sys.path[0]+"/pose_n4md.json","w"))
    J=best.jac; cov=np.linalg.pinv(J.T@J); print("ecarts-types",np.sqrt(np.diag(cov)).round(3))
