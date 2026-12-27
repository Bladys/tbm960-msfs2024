import sys; sys.path.insert(0,sys.argv[2]); import mes,numpy as np; K=mes.K
import inspect
def tri(p,dos):
    m,n=7,len(K.T_SOUTE); o=m*n; T,_=mes.tris(p); T=T[:4*(m-1)*(n-1)]; a=(T>=o).all(1); b=(T<o).all(1); return T[a if dos else b]
p=K.soute()[0]; F,D=tri(p,0),tri(p,1); V=p.v; rng=np.random.default_rng(1); A,B,C=V[F[:,0]],V[F[:,1]],V[F[:,2]]; k=60; u,v=rng.random((2,len(F),k)); g=u+v>1; u[g],v[g]=1-u[g],1-v[g]; P=(A[:,None]+u[...,None]*(B-A)[:,None]+v[...,None]*(C-A)[:,None]).reshape(-1,3); N=np.cross(B-A,C-A); N/=np.linalg.norm(N,axis=1)[:,None]; N=np.repeat(N,k,0); w=np.array([0,8.,0])*1.0-P*[1,1,0]; N*=np.sign((N*w).sum(1))[:,None]
A,B,C=V[D[:,0]],V[D[:,1]],V[D[:,2]]; e1,e2=B-A,C-A; best=np.full(len(P),9.)
for i in range(len(D)):
    d=N; q=np.cross(d,e2[i]); de=q@e1[i]; ok=np.abs(de)>1e-9; de=np.where(ok,de,1); tv=P-A[i]; uu=(tv*q).sum(1)/de; r=np.cross(tv,e1[i]); vv=(r*d).sum(1)/de; t=(r@e2[i])/de; z=ok&(uu>=-1e-6)&(vv>=-1e-6)&(uu+vv<=1+1e-6)&(np.abs(t)<1.5); best=np.where(z&(np.abs(t)<np.abs(best)),t,best)
m=best<9; print("ecart face-dos (negatif = dos derriere, bon sens) : max %.3f, part a moins de .05 in : %.2f %%"%(best[m].max(),100*(best[m]>-.05).mean()))
for c in ((18.95,10.6,-265.7),(19.35,10.9,-260.7)):
    s=m&(np.linalg.norm(P-np.array(c),axis=1)<.8); print("   pres de",c,s.sum(),"points, ecart",np.round(best[s].min(),3),np.round(best[s].max(),3))
