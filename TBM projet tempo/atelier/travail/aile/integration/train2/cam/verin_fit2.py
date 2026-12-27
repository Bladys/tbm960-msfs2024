"""joint fit v2: actuator axis from the official CAD view and both wells of N850BN (left well: bronze sleeve only)"""
import numpy as np, io, contextlib
from scipy.optimize import least_squares
with contextlib.redirect_stdout(io.StringIO()):
    import verin_fit as V
from ri2 import zlow
c,b,nb,m,TP,TS,TU,TX,KT,XT=V.c,V.b,V.nb,V.m,V.TP,V.TS,V.TU,V.TX,V.KT,V.XT
act,ldist,pb=V.act,V.ldist,V.pb
def res(v,left=1.0,right=1.0,parts=False):
    x=v[:nb]; T=v[nb:nb+3*m].reshape(-1,3); p=v[nb+3*m:nb+3*m+7]; dz=v[-1]   # dz = vertical bias of the N850BN frame
    cam=x[:7]; E,L,u,s=act(p); G=E+s*u; B=E+.308*u
    e2,l2,g2,b2=c.proj(cam,np.array([E,L,G,B]))
    M=np.array([1,-1,1.]); D=np.array([0,0,dz])
    er,lr,gr,br=pb(np.array([E,L,G,B])*M+D); el,ll,gl,bl=pb(np.array([E,L,G,B])+D)
    P={"cam":c.res(x),"ties":np.r_[((T-TP)/TS[:,None]).ravel(),((c.proj(cam,T)-TU)/TX[:,None]).ravel()],
     "CAD eye":(e2-np.array([986,113.]))/2.5,"CAD gland":(g2-np.array([1268,188.]))/3.0,"CAD sleeve end":(b2-np.array([1187,164.]))/4.0,
     "CAD line":[ldist(e2,l2,(1402,232))/2.0],"CAD lug hidden":[max(0,1425-l2[0])/5,max(0,l2[0]-1468)/5],
     "R gland":right*(gr-np.array([1399,1633.]))/2.5,"R rod":[right*ldist(er,lr,(1347,1655))/2.0],"R sleeve":right*(br-np.array([1436,1618.]))/4,
     "L sleeve":left*(bl-np.array([2148,1309.]))/4,"L line":[left*ldist(el,ll,(2120,1319))/3.0],"dz":[dz/.012]}
    if parts: return P,(E,L,G,B)
    return np.concatenate([np.atleast_1d(np.asarray(q,float)).ravel() for q in P.values()])
def fit(**k):
    v0=np.r_[c.x,TP.ravel(),5.25,1.21,1.07,5.25,1.93,1.045,.447,0.0]
    return least_squares(res,v0,kwargs=k,x_scale=np.maximum(np.abs(v0),.05),max_nfev=3000)
if __name__=="__main__":
    for t,k in (("all",{}),("without left well",dict(left=0.0)),("without right well",dict(right=0.0))):
        s=fit(**k); v=s.x; P,(E,L,G,B)=res(v,parts=True)
        C=np.linalg.pinv(s.jac.T@s.jac); sd=np.sqrt(np.diag(C))[-8:]
        print("=== %s: chi2 %.1f, %d residuals, %d unknowns; vertical bias N850BN %.3f"%(t,2*s.cost,len(s.fun),len(v),v[-1]))
        for n,Q in (("inboard eye",E),("sleeve outboard end",B),("gland",G),("rod-end pin (hidden)",L)): print("   %-22s arm %.3f |y| %.3f z %.3f -> a %.1f x %.1f y %.1f | above skin %.0f mm"%(n,Q[0],-Q[1],Q[2],43.25-Q[0]/.0254,-Q[1]/.0254,39.8203*Q[2]-.9306*Q[0]-58.68,1000*(Q[2]-zlow(Q[0],-Q[1]))))
        print("   sigma eye",np.round(sd[:3],3),"lug",np.round(sd[3:6],3)," eye-lug %.3f"%np.linalg.norm(L-E))
        print("   chi2 parts",{q:round(float(np.sum(np.square(w))),1) for q,w in P.items()})
        if t=="all": np.save("verin_fit2.npy",v)
