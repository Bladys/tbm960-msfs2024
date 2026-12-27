import sys; sys.path.insert(0,".")
import kt_cam as Z
from kt_cam import *
def pd(q,X):      # projection avec distorsion radiale q[9]
    R=Rm(q[3:6]); Y=(np.atleast_2d(X)-q[:3])@R.T; u,v=Y[:,0]/Y[:,2],Y[:,1]/Y[:,2]; k=1+q[9]*(u*u+v*v); return np.stack([q[7]+q[6]*u*k,q[8]+q[6]*v*k],1)
def rayd(q,p):
    d=np.array([(p[0]-q[7])/q[6],(p[1]-q[8])/q[6]]); u=d.copy()
    for _ in range(12): u=d/(1+q[9]*(u@u))
    d=np.r_[u,1]@Rm(q[3:6]); return q[:3],d/np.linalg.norm(d)
Z.proj=pd
def fit(sauf,f0,sf,sk=.06,wv=True,dec=0.):
    def r_(q):
        a=Z.res(q,f0,sf,sauf); return np.r_[a,q[9]/sk]
    best=None
    for cx,ca,cy in itertools.product((30,40,55),(-235,-250,-270),(12,18)):
        q0=np.r_[cx,cy,ca,np.radians(60),-.12,0,f0,950,622,0]
        try: r=least_squares(r_,q0,loss="soft_l1",max_nfev=600,x_scale=np.r_[10,10,10,.1,.1,.1,300,30,30,.05])
        except Exception as x: continue
        if best is None or r.cost<best.cost: best=r
    q=best.x; print("cout %.2f"%best.cost,"camera",np.round(q[:3],1),"az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f k1 %.3f"%(*np.degrees(q[3:6]),*q[6:])); print("   bord",np.round(Z.bordres(q),1).tolist(),"tube bas",np.round(Z.tubebas(q),1).tolist()); print("   ",{n:np.round(pd(q,X)[0]-u,1).tolist() for n,(X,u,w) in PT.items()}); return q
if __name__=="__main__":
    for sauf in ((),("R1","R2")):
        for f0,sf in ((1600,300),(1200,150)): print("sans",sauf,f0); q=fit(sauf,f0,sf); np.save("cam_kt_%d_%d.npy"%(len(sauf),f0),q)
