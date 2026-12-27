import sys, numpy as np, math
_a=sys.argv; sys.argv=['apercu.py']; sys.path.insert(0,"../src"); sys.dont_write_bytecode=True
import apercu, familles as F; sys.argv=_a
def conf(p,dist=.03):
    V=np.array(p.v,float); T=[]
    for f in p.f:
        for k in range(1,len(f)-1): T.append((f[0],f[k],f[k+1]))
    T=np.array(T); Q=V[T]; N=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]); A=np.linalg.norm(N,axis=1)/2; ok=A>1e-6; T,Q,N,A=T[ok],Q[ok],N[ok],A[ok]; N/=np.linalg.norm(N,axis=1)[:,None]; rng=np.random.default_rng(1); H=[]
    i=rng.choice(len(T),12000,p=A/A.sum()); r=rng.random((12000,2)); m=r.sum(1)>1; r[m]=1-r[m]; P=Q[i,0]+(Q[i,1]-Q[i,0])*r[:,:1]+(Q[i,2]-Q[i,0])*r[:,1:]
    for n,(x,j) in enumerate(zip(P,i)):
        d=((x-Q[:,0])*N).sum(1); s=(np.abs(d)<dist)&(np.abs(N@N[j])>.98); s[j]=False
        for k in np.nonzero(s)[0]:
            if len(set(T[k])&set(T[j]))>1: continue
            y=x-d[k]*N[k]; a,b,c=Q[k]; v0,v1,v2=b-a,c-a,y-a; q=np.linalg.solve([[v0@v0,v0@v1],[v0@v1,v1@v1]],[v2@v0,v2@v1])
            if q[0]>1e-6 and q[1]>1e-6 and q.sum()<1-1e-6: H.append((*x,N[j]@N[k],d[k])); break
    H=np.array(H); print(len(H),"sur 12000"); 
    if len(H): print("x",H[:,0].min(),H[:,0].max(),"y",H[:,1].min(),H[:,1].max(),"z",H[:,2].min(),H[:,2].max()); [print(np.round(h,3)) for h in H[:: max(1,len(H)//10)]]
if __name__=="__main__":
    for n,f in (("frein",F.frein()),("statique",F.statique())): print(n); conf(f.bas["FIXE"])
