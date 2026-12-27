"""camera de la photo EBACE 2018 BL7C0504 (N2PD, avant droit) : 28 mm sur Canon 5D III -> f 4480 px. Repere x gauche, y haut depuis le sol, a avant (pouces)."""
import numpy as np, json, sys
from scipy.optimize import least_squares
W,H=5677,3785
def Rm(yaw,pit,rol):
    f=np.array([np.sin(yaw)*np.cos(pit),np.sin(pit),np.cos(yaw)*np.cos(pit)]); up=np.array([0,1,0.]); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); r2=c*r+s*u; u2=-s*r+c*u
    return np.array([r2,-u2,f])
def proj(p,X):
    f,yaw,pit,rol=p[:4]; pos=np.array(p[4:7]); q=(np.asarray(X,float)-pos)@Rm(yaw,pit,rol).T; return np.c_[W/2+f*q[:,0]/q[:,2],H/2+f*q[:,1]/q[:,2]]
t=np.linspace(0,2*np.pi,181); b=np.linspace(0,2*np.pi,24,endpoint=False); A,B=np.meshgrid(t,b)
def roue(x,y,a,R,r,br=0,e=2.2):
    """pneu : tore elargi (epaules carrees) ; br braquage (rad), positif = roue tournee vers la gauche"""
    k=np.sign(np.cos(B))*np.abs(np.cos(B))**(2/e); s=np.sign(np.sin(B))*np.abs(np.sin(B))**(2/e); rr=(R-r)+r*k; u=(rr*np.cos(A)).ravel(); v=(rr*np.sin(A)).ravel(); w=(r*s).ravel()
    c,q=np.cos(br),np.sin(br); return np.c_[x+w*c+u*q, y+v, a+u*c-w*q]
def cercle(x,y,a,R,br=0,w=0,n=181):
    t=np.linspace(0,2*np.pi,n); u=R*np.cos(t); v=R*np.sin(t); c,q=np.cos(br),np.sin(br); return np.c_[x+w*c+u*q,y+v,a+u*c-w*q]
MR,MW,NR,NW=8.8,5.6,7.0,4.95
hM,hN=7.5,6.1
def res(p,det=False):
    r=[]; n=[]; br=p[7]; add=lambda nm,v,s=1.: (r.append(v/s),n.append((nm,v)))
    D=proj(p,roue(-76.26,hM,-160.85,MR,MW/2)); G=proj(p,roue(76.26,hM,-160.85,MR,MW/2)); N=proj(p,roue(0,hN,-45.45,NR,NW/2,br))
    add("D droite",D[:,0].max()-2741.3); add("D haut",D[:,1].min()-2422)
    add("G gauche",G[:,0].min()-3699); add("G haut",G[:,1].min()-2280.5); add("G droite",G[:,0].max()-3859.5,2)
    add("N gauche",N[:,0].min()-4372.7); add("N droite",N[:,0].max()-4579); add("N haut",N[:,1].min()-2494.2)
    # jantes : rapport d'aspect
    Jn=proj(p,cercle(0,hN,-45.45,3.2,br,-2.0)); Jg=proj(p,cercle(76.26,hM,-160.85,4.8,0,-2.2))
    add("N jante rapport",100*(np.ptp(Jn[:,0])/np.ptp(Jn[:,1])-94.2/93),1.5); add("G jante rapport",100*(np.ptp(Jg[:,0])/np.ptp(Jg[:,1])-81/98),1.5)
    add("N jante cx",Jn[:,0].mean()-4468,1.5); add("N jante cy",Jn[:,1].mean()-2593.5,1.5); add("G jante cx",Jg[:,0].mean()-3764,2); add("G jante cy",Jg[:,1].mean()-2369,2)
    add("focale",(p[0]-4480)/4480*100,2.0); add("roulis",np.degrees(p[3]),1.5)
    return n if det else np.array(r)
def coupe(p,P,n,d):
    f,yaw,pit,rol=p[:4]; pos=np.array(p[4:7]); R=Rm(yaw,pit,rol); P=np.atleast_2d(np.asarray(P,float)); q=np.c_[(P[:,0]-W/2)/f,(P[:,1]-H/2)/f,np.ones(len(P))]@R; n=np.asarray(n,float); k=(d-pos@n)/(q@n); return pos+q*k[:,None]
if __name__=="__main__":
    best=None
    for ang in (20,30,40,50):
        for d in (300,420):
            c=np.array([-np.cos(np.radians(ang))*d,62,-60+np.sin(np.radians(ang))*d]); v=np.array([20,60,-150])-c; yaw=np.arctan2(v[0],v[2]); s=least_squares(res,[4480,yaw,-.05,0,*c,-.2],x_scale=[100,.05,.02,.02,20,5,20,.1],loss="soft_l1",max_nfev=300)
            if best is None or s.cost<best.cost: best=s
    p=best.x; print("cout",round(best.cost,2),"f %.0f px, yaw %.1f, pit %.2f, rol %.2f, pos"%(p[0],*np.degrees(p[1:4])),p[4:7].round(1),"braquage roue avant %.1f deg"%np.degrees(p[7]))
    for a,b_ in res(p,True): print("   %-16s %.2f"%(a,b_))
    json.dump(list(map(float,p)),open(sys.path[0]+"/pose_e18.json","w")); J=best.jac; print("ecarts-types",np.sqrt(np.diag(np.linalg.pinv(J.T@J))).round(3))
