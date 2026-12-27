# k105.py : cale la vue de dessus du 960 (guide p.6) sur le modele et lit les ecarts : boudin, fente, bord de fuite, bout, derive, pointe du cone
import numpy as np, sys; sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import mouv_fus_empennage as M
from k103 import *
if __name__=="__main__" and 0: pass
r=np.load("ref/k104.npy"); C_B=float(sys.argv[1]) if len(sys.argv)>1 else 3.07
W0,H0=1524,1052
def pr(v,P):
    f=np.exp(v[0])*1000; X=(np.asarray(P,float)-v[4:7])@Rot.from_rotvec(v[1:4]).as_matrix().T; q=X[...,:2]/X[...,2:]*f+[W0/2,H0/2]+(v[8:10] if len(v)>8 else 0); d=q-O; return np.stack([d@u,d@globals()["v"]],-1)
def tourne(P,x,de):  # profondeur braquee de de degres (+ = bord de fuite leve)
    t=np.radians(de); a0=M.axe_prof(abs(x)); y0=M.milieu_plan(abs(x),a0); dy,da=P[...,1]-y0,P[...,2]-a0; return np.stack([P[...,0],y0+dy*np.cos(t)-da*np.sin(t),a0+da*np.cos(t)+dy*np.sin(t)],-1)
xs=np.arange(6,97,1.0)
def courbe(n,s,de=0.):
    x=xs if n!="fente" else xs[xs<90]
    if n=="boudin": a=M.ba_plan(x)-C_B; y=M.y_plan(x,a,1)
    if n=="fente": a=M.axe_prof(x)+1.05*0+LH(x); y=M.y_plan(x,a,1)
    if n=="bf": a=M.bf_plan(x); y=M.y_plan(x,a+.01,1)
    P=np.stack([s*x,y,a],-1); return tourne(P,P[:,0],de) if n=="bf" else P
LH=lambda x: 1.05
PTS=[("bout derive BF",(220.1,59.4),(0,103.65,-400.25),1.),("bas direction BF",(196.0,61.9),(0,27.4,-369.2),1.5),("feu",(202.4,127.3),(0,20.2,-402.9),1.2),("boudin derive haut",None,(0,95.2,-360.9),1.5),("pointe helice",None,(0,0,19.6),2.5)]
sx=lambda p:(float((np.array(p)-O)@u),float((np.array(p)-O)@v)); PTS[3]=(PTS[3][0],sx((909.5,722.5)))+PTS[3][2:]; PTS[4]=(PTS[4][0],sx((651,208.5)))+PTS[4][2:]
BF=None
def res(w,sep=False):
    R=[]
    for n,k,sg in (("boudin",1,.35),("fente",2,.35),("bf",3,.8)):
        if n=="bf": D=BF
        else: D=r[:,[0,k]]
        for s,m in ((1,D[:,0]<200),(-1,D[:,0]>200)):
            q=pr(w,courbe(n,s,w[7])); q=q[np.argsort(q[:,0])]; R.append((n,s,D[m,0],(D[m,1]-np.interp(D[m,0],q[:,0],q[:,1])),sg))
    p=pr(w,np.array([t[2] for t in PTS],float))-np.array([t[1] for t in PTS]); 
    if sep: return R,p
    return np.r_[np.concatenate([e/sg for *_,e,sg in R]),(p/np.array([t[3] for t in PTS])[:,None]).ravel(),(w[7])/2.0,(w[0]-np.log(4))/1.0,w[8]/300,w[9]/300]
def base(pos,c,up):
    f=np.array(c,float)-pos; f/=np.linalg.norm(f); rr=np.cross(f,up); rr/=np.linalg.norm(rr); return np.vstack([rr,np.cross(f,rr),f])
if __name__=="__main__":
    # bord de fuite : droite par moitie, cherchee par contraste integre bleu-rouge
    import k104
    BF=[]
    for lo,hi,p0,p1 in ((30,190,102,118),(222,366,115.5,90.5)):
        X=np.arange(lo,hi,1.0); Y=np.arange(80,130,.25); G=np.stack([k104.ech(np.full_like(Y,x),Y) for x in X]); Z=(G[...,2]*1.0+G[...,1]*.0-G[...,0]*1.0); best=None
        for d0 in np.arange(-6,6.1,.25):
            for d1 in np.arange(-6,6.1,.25):
                L=p0+d0+(p1+d1-p0-d0)*(X-lo)/(hi-lo); s=0
                for e in (.75,1.5,2.25,3): s=s+np.array([np.interp(l-e,Y,z)-np.interp(l+e,Y,z) for l,z in zip(L,Z)])
                s=np.clip(s,-60,160).mean()
                if best is None or s>best[0]: best=(s,d0,d1)
        L=p0+best[1]+(p1+best[2]-p0-best[1])*(X-lo)/(hi-lo); print("BF",lo,hi,best,L[[0,-1]]); BF+=[(x,l) for x,l in zip(X[::4],L[::4])]
    BF=np.array(BF); np.save("ref/k105bf.npy",BF); best=None
    for D in (1500,3000,6000):
        for el in (50,65,80):
            for az in (-25,0,25):
                e,z=np.radians(el),np.radians(az); c=np.array([0,20.,-375]); pos=c+D*np.array([np.sin(z)*np.cos(e),np.sin(e),-np.cos(z)*np.cos(e)]); B=base(pos,c,[0,0,1.]); 
                # roulis de l'image : l'avant de l'avion est vers le haut-gauche
                fo=np.array([651,208.5])-np.array([930,820]); t=np.arctan2(fo[0],-fo[1]); K=np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]]); w0=np.r_[np.log(1.92*D/1000),Rot.from_matrix(K@B).as_rotvec(),pos,0,0,0]
                try: q=least_squares(res,w0,loss="soft_l1",x_scale=np.r_[.1,.02,.02,.02,D*.02,D*.05,D*.02,.5,100,100],max_nfev=4000)
                except Exception as ex: continue
                if best is None or q.cost<best.cost: best=q; print(D,el,az,"cout %.2f"%q.cost)
    w=best.x; np.save("cam105.npy",w); print("f %.0f px, pos %s, profondeur %.2f deg"%(np.exp(w[0])*1000,w[4:7].round(0),w[7])); R,p=res(w,1)
    e=(pr(w,np.array([[0,20,-399.]]))-pr(w,np.array([[0,20,-400.]])))[0]; print("px/in corde",np.hypot(*e).round(3),"envergure",np.hypot(*(pr(w,np.array([[1.,20,-400]]))-pr(w,np.array([[0,20,-400.]])))[0]).round(3))
    for n,s,X,d,sg in R:
        k=np.array_split(np.arange(len(X)),6); print("%-7s cote %+d  ecart photo-modele (px, + = plus en arriere) "%(n,s)," ".join("%5.0f:%+.2f"%(X[i].mean(),np.median(d[i])) for i in k))
    for t,q in zip(PTS,p): print("%-20s modele-photo %+.2f %+.2f"%(t[0],*q))
