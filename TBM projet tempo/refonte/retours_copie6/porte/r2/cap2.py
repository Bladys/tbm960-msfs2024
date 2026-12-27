import sys,numpy as np; sys.path.insert(0,sys.argv[1]); import pieces6_porte as PO
m=PO.capot_marchepied(); t=m.triangles(); A=m.V[t]; g=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); f4=m.F[:,3]>=0; tg=np.r_[m.T.astype(str),m.T.astype(str)[f4]]
for n,b in(("nul",np.linalg.norm(g,axis=1)<1e-6),("sens",((g*m.N[t].mean(1)).sum(1)<0))):
    for i in np.flatnonzero(b): print(n,tg[i],A[i].round(3).tolist(),m.N[t[i]].mean(0).round(2))
# doublure devant le cuir : rayon -x -> on compare x de la doublure et du cuir au meme (y,a)
from scipy.spatial import cKDTree
def sem(T,d=.05,rng=np.random.default_rng(2)):
    a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; k=np.repeat(np.arange(len(T)),np.maximum(1,np.ceil(a/d**2)).astype(int)); r=np.sqrt(rng.random(len(k)))[:,None]; s=rng.random(len(k))[:,None]; return (1-r)*T[k,0]+r*(1-s)*T[k,1]+r*s*T[k,2],k
c=tg=="z_cuir_paroi"; P,_=sem(A[c]); n,k=sem(A[~c]); N=m.N[t[c]].mean(1); d,i=cKDTree(P).query(n); _,kc=sem(A[c],rng=np.random.default_rng(2)); 
P,kc=sem(A[c],rng=np.random.default_rng(3)); d,i=cKDTree(P).query(n); s=((n-P[i])*N[kc[i]]).sum(1); b=s>.01; print("doublure devant le cuir : %d points sur %d, max %.2f mm"%(b.sum(),len(b),max(0,s.max())*25.4)); 
if b.any(): print(n[b].min(0).round(2),n[b].max(0).round(2))
