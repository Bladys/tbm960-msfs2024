# balayage en focale : pose du cercle de jante en forme fermee puis ajustement du pneu
import sys, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0,sys.argv[1]); 
B=sys.argv[1]
import importlib.util
spec=importlib.util.spec_from_file_location('c2',B+'/camera_rendu2.py'); c2=importlib.util.module_from_spec(spec); spec.loader.exec_module(c2)
rim,top,lo=c2.rim,c2.top,c2.lo
def conic(P):
    x=(P[:,0]-960); y=(540-P[:,1]); s=1000.; X=x/s; Y=y/s
    A=np.c_[X*X,X*Y,Y*Y,X,Y,np.ones_like(X)]; a,b,c,d,e,f=np.linalg.svd(A)[2][-1]
    return np.array([[a,b/2,d/2],[b/2,c,e/2],[d/2,e/2,f]])   # en unites x/1000
Q0=conic(rim)
def pose(f):
    # cone : (x,y,z) camera, X = x/z*f/1000
    K=np.diag([f/1000,f/1000,1.]); C=K.T@Q0@K; w,V=np.linalg.eigh(C)
    if (w>0).sum()==1: C=-C; w,V=np.linalg.eigh(C)   # 2 positives, 1 negative
    # ordre : l1>=l2>0>l3
    i=np.argsort(-w); l1,l2,l3=w[i]; v1,v2,v3=V[:,i].T
    sols=[]
    for s1 in (1,-1):
        for s3 in (1,-1):
            n=s1*np.sqrt((l1-l2)/(l1-l3))*v1+s3*np.sqrt((l2-l3)/(l1-l3))*v3
            # centre pour R=1
            ce=None
            # formule : centre = R*( ... ) -> resolution numerique : plan n.x=d ; cercle de rayon 1
            # centre du cercle : conjugue du plan : c ~ C^-1 n
            c=np.linalg.solve(C,n); c/=np.linalg.norm(c)
            if c[2]<0: c=-c
            if n@c<0: n=-n
            # rayon pour centre c (distance 1) : point du plan sur le cone
            e=np.cross(n,[0,1.,0]); e/=np.linalg.norm(e); 
            # P=t*c + r*e avec P^T C P=0
            a=e@C@e; b=2*c@C@e; k=c@C@c; r=(-b+np.sqrt(b*b-4*a*k))/(2*a); r2=(-b-np.sqrt(b*b-4*a*k))/(2*a)
            sols.append((n,c/abs((r-r2)/2)))
    # dedoublonne
    out=[]
    for n,c in sols:
        if not any(np.allclose(n,m,atol=1e-6) for m,_ in out): out.append((n,c))
    return out
def params(f,n,c,R,zr,W,nn,rm):
    # c : centre du cercle pour R=1, n axe vers le lointain ; centre roue = R*c - zr*n
    O=R*c-zr*n; al=np.arctan2(n[0],n[2]); be=np.arcsin(n[1])
    return np.r_[f,960+f*O[0]/O[2],540-f*O[1]/O[2],O[2],al,be,W,nn,rm,R,zr]
if __name__=='__main__':
    np.set_printoptions(suppress=True,precision=3,linewidth=190); R=[]
    for f in (900,1100,1300,1500,1700,1900,2100,2300,2600,3000,3600,4500,6000,9000):
        for n,c in pose(f):
            if n[2]<0: continue
            def res(q):
                v=params(f,n,c,*q); pol=[p for p in c2.silh(v) if len(p)>3]
                if not pol: return np.full(len(top)+len(lo),50.)
                e2=np.min([c2.dist(top,p) for p in pol],axis=0); e3=np.clip(np.min([c2.dist(lo,p) for p in pol],axis=0),0,5)*.3
                return np.r_[e2,e3]
            best=None
            for zr0 in (-1.5,-2.5,-3.5):
                s=least_squares(res,[5.6,zr0,5.7,2.6,6.2],bounds=([4,-5,4,1.8,4],[7,0,8,5,8]),x_scale=[.2,.3,.4,.4,.4],loss='soft_l1',max_nfev=200)
                if best is None or s.cost<best.cost: best=s
            v=params(f,n,c,*best.x); r=res(best.x); R.append((best.cost,v))
            print(f,'axe roue: al %.2f be %.2f deg'%(np.degrees(v[4]),np.degrees(v[5])),'cout %.2f'%best.cost,'rms haut %.2f bas %.2f'%(np.sqrt((r[:len(top)]**2).mean()),np.sqrt((r[len(top):]**2).mean())/.3),'R,zr,W,n,rm',best.x,'u,v,zw',v[1:4])
    R.sort(key=lambda t:t[0]); np.save(B+'/cam_rendu3.npy',R[0][1]); print(R[0])
