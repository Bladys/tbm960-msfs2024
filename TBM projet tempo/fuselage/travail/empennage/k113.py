# k113.py : cale la vue de dessus avant du 960 (guide p.26, g960/p26_2.png) sur les bords d'attaque et de fuite, puis ecrit la camera g26 et ses cadrages
import numpy as np, sys, json; sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import mouv_fus_empennage as M
W0,H0=1399,1047
# lignes relevees au pixel natif : (nom, points)
BA_G=[(1139.9,477.8),(1167.6,498.0),(1199.5,520.3),(1237.8,544.8),(1273.9,568.2)]; BF_G=[(1200,471.9),(1239.9,502.8),(1289.9,540.0),(1312.,557.4)]
BA_D=[(1036.9,363.8),(1058.2,388.3),(1079.5,413.8)]; BF_D=[(1058.5,337.8),(1079.5,358.0),(1100.7,378.7),(1116.,394.2)]
BA_V=[(1119,398),(1147,377.8),(1175,357),(1215,326.5)]; BF_V=[(1164.6,429.5),(1190.,399.8),(1220,365.),(1245,336.)]
PTS=[("bout derive BF",(1258.3,318.8),(0,103.6,-400.2),.6),("boudin derive bas av",(1086.5,426.3),(0,47.2,float(M.ba_derive(47.2))),.8),("cone haut",(1186.7,450.4),(0,24.0,-403.6),1.),("coin bout gauche BF",(1316.6,561.2),(96.5,float(M.y_plan(96.5,-389.0,1)),-389.0),1.),("coin bout droit BF",(1056.2,335.4),(-96.5,float(M.y_plan(96.5,-389.0,1)),-389.0),1.),("bout droit BA",(1013.6,336.0),(-97.6,31.75,-358.6),1.2),("bout gauche BA",(1284.6,573.0),(97.6,31.75,-358.6),1.2)]
def base(pos,c,up):
    f=np.array(c,float)-pos; f/=np.linalg.norm(f); rr=np.cross(f,up); rr/=np.linalg.norm(rr); return np.vstack([rr,np.cross(f,rr),f])
def pr(w,P):
    f=np.exp(w[0])*1000; X=(np.asarray(P,float)-w[4:7])@Rot.from_rotvec(w[1:4]).as_matrix().T; return X[...,:2]/X[...,2:]*f+[W0/2,H0/2]+w[8:10]
def tourne(P,x,de):
    t=np.radians(de); a0=M.axe_prof(abs(x)); y0=M.milieu_plan(abs(x),a0); dy,da=P[...,1]-y0,P[...,2]-a0; return np.stack([P[...,0],y0+dy*np.cos(t)-da*np.sin(t),a0+da*np.cos(t)+dy*np.sin(t)],-1)
def ecart(w,Q,G,n):
    """distance signee des points Q au contour projete d'une grille G (rangs le long de la ligne, colonnes : profil) du cote de la normale n"""
    p=pr(w,G); k=np.argmax(p@n,axis=1); c=p[np.arange(len(p)),k]; t=(c[-1]-c[0]); t=t/np.linalg.norm(t); m=np.array([-t[1],t[0]]); m=m*np.sign(m@n); s=(c-c[0])@t; o=np.argsort(s); Q=np.asarray(Q,float); z=(Q-c[0])@t; return (Q-c[0])@m-np.interp(z,s[o],((c-c[0])@m)[o])
xs=np.linspace(10,92,18); ys=np.linspace(49,95,16)
def nezg(s): a=M.ba_plan(xs)[:,None]-np.linspace(0,1,22)[None]**2*3.; X=np.broadcast_to(xs[:,None],a.shape); return np.concatenate([np.stack([s*X,M.y_plan(X,a,c),a],-1) for c in (1,-1)],1)
def nezv(): a=M.ba_derive(ys)[:,None]-np.linspace(0,1,14)[None]**2*2.; Y=np.broadcast_to(ys[:,None],a.shape); x=M.x_derive(Y,a); return np.concatenate([np.stack([c*x,Y,a],-1) for c in (1,-1)],1)
def bfp(s,de): a=M.bf_plan(xs); P=np.stack([s*xs,M.y_plan(xs,a+.01,1),a],-1); Q=np.stack([s*xs,M.y_plan(xs,a+.01,-1),a],-1); return np.stack([tourne(P,xs,de),tourne(Q,xs,de)],1)
def bfv(): a=M.bf_derive(ys); return np.stack([np.stack([c*.1+0*ys,ys,a],-1) for c in (1,-1)],1)
def res(w,sep=False):
    L=[("BA gauche",ecart(w,BA_G,nezg(1),np.array([-.55,.83])),.5),("BF gauche",ecart(w,BF_G,bfp(1,w[7]),np.array([.6,-.8])),.5),("BA droit",ecart(w,BA_D,nezg(-1),np.array([-.77,.64])),.5),("BF droit",ecart(w,BF_D,bfp(-1,w[7]),np.array([.7,-.7])),.5),("BA derive",ecart(w,BA_V,nezv(),np.array([-.6,-.8])),.5),("BF derive",ecart(w,BF_V,bfv(),np.array([.75,.65])),.5)]
    p=pr(w,np.array([t[2] for t in PTS],float))-np.array([t[1] for t in PTS])
    if sep: return L,p
    return np.r_[np.concatenate([e/s for _,e,s in L]),(p/np.array([t[3] for t in PTS])[:,None]).ravel(),w[7]/3,(w[0]-np.log(3.5))/1.,w[8]/200,w[9]/200]
if __name__=="__main__":
    # depart : projection affine sur les points, puis perspective sur les points seuls, puis tout
    X=np.array([t[2] for t in PTS],float); x=np.array([t[1] for t in PTS],float); S=np.linalg.lstsq(np.c_[X,np.ones(len(X))],x,rcond=None)[0]; A=S[:3].T; k=np.sqrt(np.linalg.norm(A[0])*np.linalg.norm(A[1])); U,_,V=np.linalg.svd(A,full_matrices=False); R2=U@V; R0=np.vstack([R2,np.cross(R2[0],R2[1])]); print("echelle %.2f px/in, visee"%k,R0[2].round(2)); best=None; c=X.mean(0)
    for D in (1000,2000,4000):
        f=k*D/1000; e=x.mean(0)-[W0/2,H0/2]; pos=c-R0.T@np.array([e[0]/f/1000*D,e[1]/f/1000*D,D]); w0=np.r_[np.log(f),Rot.from_matrix(R0).as_rotvec(),pos,0,0,0]
        def rp(w): p=pr(w,X)-x; return np.r_[(p/np.array([t[3] for t in PTS])[:,None]).ravel(),w[7]/3,(w[0]-np.log(3.5))/1.,w[8]/200,w[9]/200]
        q=least_squares(rp,w0,x_scale=np.r_[.1,.02,.02,.02,D*.03,D*.03,D*.03,.5,100,100],max_nfev=2000); q=least_squares(res,q.x,loss="soft_l1",x_scale=np.r_[.1,.02,.02,.02,D*.03,D*.03,D*.03,.5,100,100],max_nfev=200); print(D,"cout %.2f"%q.cost,"f %.0f"%(np.exp(q.x[0])*1000),"prof %.1f"%q.x[7],q.x[4:7].round(0),flush=True)
        if best is None or q.cost<best.cost: best=q
    q=least_squares(res,best.x,x_scale=np.r_[.1,.02,.02,.02,50,50,50,.5,100,100],max_nfev=400); w=q.x; np.save("cam113.npy",w); L,p=res(w,1); print("f %.0f pos %s prof %.2f pp %s cout %.2f"%(np.exp(w[0])*1000,w[4:7].round(0),w[7],w[8:].round(0),q.cost))
    for n,e,_ in L: print("%-10s ecart photo hors du modele (px)"%n,e.round(2))
    for t,d in zip(PTS,p): print("%-24s modele-photo %+.2f %+.2f"%(t[0],*d))
    c0=np.array([0,20.,-380]); print("px/in",np.linalg.norm(pr(w,(c0+[1,0,0])[None])-pr(w,c0[None])).round(2),np.linalg.norm(pr(w,(c0+[0,0,1.])[None])-pr(w,c0[None])).round(2)); d=c0-w[4:7]; print("visee",(d/np.linalg.norm(d)).round(3))
