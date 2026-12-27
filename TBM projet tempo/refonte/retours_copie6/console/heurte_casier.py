import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"cockpit_d/zones/planche_centre/src",T+"cockpit_d/integration/outils"]
import essai as ES, construit as CN, numpy as np
CN.HAUTES=False; CN.construit(); Bi=np.linalg.inv(CN.B.M()); o=ES.OBJ[[x.name for x in ES.OBJ].index("DRO_012_FIXE")]
V=o.piece.v@o.M[:3,:3].T+o.M[:3,3]; V=V@Bi[:3,:3].T+Bi[:3,3]; A=V[np.array([(f[0],f[k],f[k+1]) for f in o.piece.f for k in range(1,len(f)-1)])]
z=np.load(T+"refonte/retours_copie6/console/env.npz",allow_pickle=True); Q,K,N=z["Q"],z["K"],z["N"]
def perce(A,B):
    E=np.vstack([A[:,[0,1]],A[:,[1,2]],A[:,[2,0]]]); e1,e2=B[:,1]-B[:,0],B[:,2]-B[:,0]; H=set()
    for i in range(0,len(E),200):
        S=E[i:i+200]; o=S[:,0][:,None]; d=(S[:,1]-S[:,0])[:,None]; h=np.cross(d,e2[None]); a=(e1[None]*h).sum(-1); ok=abs(a)>1e-12; f=np.where(ok,1/np.where(ok,a,1),0); s=o-B[None,:,0]; u=f*(s*h).sum(-1); k=np.cross(s,e1[None]); v=f*(d*k).sum(-1); t=f*(e2[None]*k).sum(-1); H|=set(np.nonzero((ok&(u>1e-6)&(v>1e-6)&(u+v<1-1e-6)&(t>1e-6)&(t<1-1e-6)).any(0))[0].tolist())
    return H
from scipy.spatial import cKDTree
g=np.random.default_rng(0)
def seme(T,n):
    w=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); q=g.choice(len(T),n,p=w/w.sum()); return np.einsum("nk,nkc->nc",g.dirichlet((1,1,1),n),T[q])
P=cKDTree(seme(A,60000))
for i,n in enumerate(N):
    B=Q[K==i]
    if "DRO_012" in n or "COCKPIT_PLANCHE_CENTRE" in n: print("(ancienne planche)",n); continue
    x=len(perce(A,B))+len(perce(B,A)); d,j=P.query(seme(B,20000)); k=d.argmin(); print("%-62s croise %3d  jeu %.1f mm en %s"%(n,x,d[k],P.data[j[k]].round(0).tolist()))
