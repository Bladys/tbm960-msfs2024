# cam45.py : cale la photo de queue d'un 960 vue de derriere (guide p.45, 736 x 302) sur le modele : vis du pied des profondeurs, feu, coins du bord de fuite -> cam45.npy
import numpy as np, sys; sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import mouv_fus_empennage as M
W0,H0=736,302
def pr(v,P):
    f=np.exp(v[0])*1000; X=(np.asarray(P,float)-v[4:7])@Rot.from_rotvec(v[1:4]).as_matrix().T; return X[...,:2]/X[...,2:]*f+[W0/2,H0/2]
A0,A1=(np.array(p,float) for p in M.AXE_PROF["G"])
def tourne(P,de,cote=None):  # rotation autour du vrai axe, incline par le diedre et la fleche ; + = bord de fuite leve
    P=np.asarray(P,float); g=np.where(P[...,:1]<0,-1.,1.)*np.array([1,0,0])+np.array([0,1,1]); Q=P*g; n=(A1-A0)/np.linalg.norm(A1-A0); t=np.radians(de)*SENS; r=Q-A0; q=r*np.cos(t)+np.cross(n,r)*np.sin(t)+n*(r@n)[...,None]*(1-np.cos(t)); return (A0+q)*g
SENS=1.
_t=tourne(np.array([[20.,23,-398.]]),10.)[0]; SENS=1. if _t[1]>23 else -1.
xb=np.array([12.23,9.90,7.53,5.16]); ab=M.ligne_tab_prof(xb)+.42
VG=np.array([(133.2,183.6),(179.0,188.6),(224.6,193.6),(270.5,197.6)]); VD=np.array([(625.8,182.3),(580,187.3),(534.3,192.7),(487.8,197.8)])
haut=lambda x,a,s: np.stack([s*np.asarray(x,float),M.y_plan(x,a,1),np.asarray(a,float)*np.ones(np.shape(x))],-1); bas=lambda x,a,s: np.stack([s*np.asarray(x,float),M.y_plan(x,a,-1),np.asarray(a,float)*np.ones(np.shape(x))],-1)
C_FEU=np.array([0,20.2,-402.4])
_X,_A=np.meshgrid(np.linspace(3,60,58),np.linspace(0,1,40),indexing="ij"); _a=M.ba_plan(_X)-_A*28.0
CH=np.array([(80,146.2),(165,157.3),(250.4,162.4)]); CB=np.array([(80,247.5),(165.2,257.8),(267.4,270.5)])
PH=dict(coin=[(1,1.975,1,(327.8,230.2)),(1,1.975,-1,(327.8,239.1)),(-1,1.975,1,(427.4,231.3)),(-1,1.975,-1,(426.3,241.2))],enc=[(1,13.34,1,(92.7,204.4)),(1,13.34,-1,(92.7,211.4)),(-1,13.34,1,(665.0,200.2)),(-1,13.34,-1,(665.1,208.3))])
def te(v,s_,x,c): return pr(v,tourne(np.array([[s_*x,float(M.y_plan(max(x,2.),float(M.bf_plan(x))+.01,c)),float(M.bf_plan(x))]]),v[7]))[0]
def contour(v,s_,X,haut_):
    P=np.stack([s_*_X,M.y_plan(_X,_a,1 if haut_ else -1),_a],-1); q=pr(v,P); y=[]
    for x in X:
        k=[np.interp(x,*q[np.argsort(q[:,j,0]),j].T) for j in range(q.shape[1])]; y.append(min(k) if haut_ else max(k))
    return np.array(y)
def res(v,tout=False):
    de=v[7]; r={}
    r["vis G"]=(pr(v,tourne(haut(xb,ab,1),de))-VG)/1.5; r["vis D"]=(pr(v,tourne(haut(xb,ab,-1),de))-VD)/1.5
    r["feu"]=(pr(v,C_FEU)[None]-[378,179.4])/1.0
    r["coins pied"]=np.array([te(v,s_,x,c)-np.array(p) for s_,x,c,p in PH["coin"]])/2.0; r["encoches"]=np.array([te(v,s_,x,c)-np.array(p) for s_,x,c,p in PH["enc"]])/1.0
    r["contour haut"]=(contour(v,1,CH[:,0],1)-CH[:,1])/2.0; r["contour bas"]=(contour(v,1,CB[:,0],0)-CB[:,1])/2.0
    if tout: return r
    return np.r_[np.concatenate([q.ravel() for q in r.values()]),v[7]/20,(v[0]-np.log(2))/1.0]
if __name__=="__main__":
    best=None
    for D in (60,100,190):
        for h in (0,.15):
            c=np.array([0,20.,-395]); pos=c+D*np.array([0,h,-1.]); f=c-pos; f/=np.linalg.norm(f); r_=np.cross(f,[0,1.,0]); r_/=np.linalg.norm(r_); B=np.vstack([r_,np.cross(f,r_),f]); w0=np.r_[np.log(20*D/1000),Rot.from_matrix(B).as_rotvec(),pos,-9]
            q=least_squares(res,w0,loss="soft_l1",x_scale=np.r_[.1,.02,.02,.02,3,5,20,3],max_nfev=5000)
            if best is None or q.cost<best.cost: best=q; print(D,h,"cout %.2f"%q.cost,q.x.round(3))
    v=best.x; np.save("cam45.npy",v); print("f %.0f pos %s prof %.1f"%(np.exp(v[0])*1000,v[4:7].round(1),v[7]))
    S={"vis G":1.5,"vis D":1.5,"feu":1,"coins pied":2,"encoches":1,"contour haut":2,"contour bas":2}
    for n,q in res(v,1).items(): print(n,(q*S[n]).round(1).tolist())
    C=np.linalg.pinv(best.jac.T@best.jac); print("ecarts types",np.sqrt(np.diag(C)).round(3)); b=pr(v,C_FEU+np.array([[1.05,0,0],[-1.05,0,0]])); print("bague de 2,1 in ->",(b[1,0]-b[0,0]).round(1),"px ; photo 43,5 ->",round(43.5/(b[1,0]-b[0,0])*2.1,2),"in")
