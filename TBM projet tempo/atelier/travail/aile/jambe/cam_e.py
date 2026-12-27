# camera de la photo Daher e (jambe DROITE, retournee en jambe gauche) : 7 parametres + enfoncement
import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import cotes_aile as G
from scipy.optimize import least_squares
np.set_printoptions(suppress=True,precision=3,linewidth=170)
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); H0=G.COMPAS_H0-BASE; B0=G.COMPAS_B0-BASE; BF=G.BIELLE_FUT0-BASE; VT=G.VERIN_TIGE0-BASE; VF=G.VERIN_FIXE-BASE; HE=G.ESSIEU[1]-G.Y_BAS_FUT
W,H=850,1133
def S(v): return G._coude(H0,B0+np.array([0,6.5*v,0]),G.L_COMPAS,(0,0,1))
def pts(v):
    s=S(v); z=np.array([0,6.5*v,0]); e=(s-H0)/np.linalg.norm(s-H0); w=np.cross([1.0,0,0],e); w=w if (w[2]>0 or w[1]>0) else -w
    return [(H0+[0,0,.60],(465.5,447.5),1),(s,(513.5,513),1),(s+[1.58,0,0],(478,512.5),1),(s+[-1.0,0,0],(529.5,512),.6),(BF+[0,0,.30],(408,448.5),.7),
            (np.array([.6,3.72,5.72]),(469.5,402),.8),(H0+[-1.23,.60,0],(481,432),.7),(H0+[1.23,.60,0],(434,432.5),.7),(B0+z+[-1.23,.60,0],(479.5,536),.5),(B0+z+[1.23,.6,0],(440.5,542.5),.5),(np.array([.05,HE+10.66,2.8])+z,(447,556),.5),(H0+[2.25,.62,0],(420.5,434),.6),
            (np.array([1.62,VT[1]-.05,VT[2]]),None,0)]
def base(r):
    a=np.linalg.norm(r); 
    if a<1e-9: return np.eye(3)
    k=r/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def cadre(p):
    """p : azimut (deg, vers l'exterieur), site, roulis, position (u,h,d)"""
    a,s,r=np.radians(p[:3]); v=np.array([-np.sin(a)*np.cos(s),-np.sin(s),-np.cos(a)*np.cos(s)]); x=np.cross(v,[0,1.0,0]); x/=np.linalg.norm(x); y=np.cross(x,v); x,y=np.cos(r)*x+np.sin(r)*y,np.cos(r)*y-np.sin(r)*x; return x,y,v
def pj(P,p):
    """points (u,h,d) -> pixels de la photo e (d'origine, jambe droite) ; profondeur"""
    x,y,v=cadre(p); q=np.asarray(P,float)-p[3:6]; z=q@v; X=W/2+p[6]*(q@x)/z; return np.stack([W-X,H/2-p[6]*(q@y)/z],-1),z
def res(q):
    p=q[:7].copy(); p[6]*=100; R=[]
    for P,m,w in pts(q[7]):
        if m is None: continue
        R+=list(w*(pj(P,p)[0]-np.array(m)))
    return np.array(R+[(q[7]-.8)*8,q[2]*.3])
if __name__=='__main__':
    best=None
    for f0 in (6,8,10,14):
        for az in (15,30,45):
            a=np.radians(az); D=f0*100/18.0
            r=least_squares(res,[az,3,0,np.sin(a)*D,3,np.cos(a)*D,f0,.8],x_scale=[10,10,5,10,5,10,3,.2],loss='soft_l1',f_scale=2.0)
            if best is None or r.cost<best.cost: best=r
    q=best.x; p=q[:7].copy(); p[6]*=100; print('cout',best.cost,'p',p,'amorti',q[7]); np.save('cam_e.npy',np.r_[p,q[7]])
    for (P,m,w) in pts(q[7]):
        if m is not None: print(np.round(P,2),m,np.round(pj(P,p)[0],1))
