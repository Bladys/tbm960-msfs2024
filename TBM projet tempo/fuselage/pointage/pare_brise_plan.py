"""Le pare-brise est-il plan ? Contours releves a gauche (N330KT) et a droite (N961PG, mis en miroir), ramenes sur le plan des quatre coins puis compares a la surface lisse."""
import sys, numpy as np
sys.path[:0]=[".","../src"]
from contours import image
from calque import rayon, sur_surface, calque
import surface_fuselage as S
CO=np.array([(2.62,19.58,-96.13),(2.73,32.27,-122.03),(19.61,28.18,-128.17),(25.31,15.11,-107.05)]); c0=CO.mean(0); N=np.linalg.svd(CO-c0)[2][2]; N*=np.sign(N[1])
u=np.cross((0,1,0),N); u/=np.linalg.norm(u); v=np.cross(N,u)      # u vers ... , v vers le haut de la glace
def plan(ph,P,miroir=False,bombe=0.0):
    o,D=rayon(ph,P); M=np.array([-1,1,1]) if miroir else np.ones(3); o=o*M; D=D*M; t=((c0-o)@N)/(D@N); X=o+D*t[:,None]
    for _ in range(12):
        q=X-c0; a,b=q@u,q@v; h=bombe*(1-(a/16)**2-(b/16)**2); t=((c0-o)@N+h)/(D@N); X=o+D*t[:,None]
    return X
def pl(X): q=X-c0; return np.stack([q@u,q@v],1)
G=["pb_bas","pb_bas2","pb_ar","pb_montant","pb_montant2"]; DR=["pb_glace_d","pb_glace_d2"]
def dist(A,B):
    d=[]
    for p in A:
        a,b=B[:-1],B[1:]; w=b-a; t=np.clip(((p-a)*w).sum(1)/np.maximum((w**2).sum(1),1e-9),0,1); d.append(np.linalg.norm(p-(a+t[:,None]*w),axis=1).min())
    return np.array(d)
print("plan",np.round(N,3),"base u",np.round(u,3),"v",np.round(v,3),"ecart des coins",np.round((CO-c0)@N,2))
def ligne(noms,fn): return [fn(*image(n)) for n in noms]
for b in (-1,-.5,0,.5,1,1.5,2,2.5):
    L=ligne(G,lambda ph,P:pl(plan(ph,P,False,b))); R=ligne(DR,lambda ph,P:pl(plan(ph,P,True,b))); d=np.concatenate([np.min([dist(r,l) for l in L],0) for r in R]); print("bombe %.1f : ecart des deux contours moyen %.2f median %.2f max %.2f"%(b,d.mean(),np.median(d),d.max()))
Ls=ligne(G,lambda ph,P:sur_surface(ph,P,S.rayon)); Rs=[x*np.array([-1,1,1]) for x in ligne(DR,lambda ph,P:sur_surface(ph,P,S.rayon))]
def pr(L): return [pl(x[np.isfinite(x[:,0])]) for x in L]
L,R=pr(Ls),pr(Rs); d=np.concatenate([np.min([dist(r,l) for l in L],0) for r in R]); print("surface lisse S : moyen %.2f median %.2f max %.2f"%(d.mean(),np.median(d),d.max()))
for n,x in zip(G,ligne(G,lambda ph,P:plan(ph,P))): print(n,"  ".join("%.1f/%.1f/%.1f"%tuple(q) for q in x))
for n,x in zip(DR,ligne(DR,lambda ph,P:plan(ph,P,True))): print(n,"  ".join("%.1f/%.1f/%.1f"%tuple(q) for q in x))
