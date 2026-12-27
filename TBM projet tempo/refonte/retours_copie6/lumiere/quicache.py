# quicache.py <noeud> [n] : pour des points de la piece (faces vers le haut), ce que rencontrent des rayons autour de la normale : piece et distance. Aussi le nombre de points de l'autre face superposes dans la mise a plat
import sys, numpy as np; sys.path[:0]=["refonte/avion/src"]; import gltf_np as G; from collections import Counter
ps="cockpit_d/integration/final/projet/"; NO=sys.argv[1]; n0=int(sys.argv[2]) if len(sys.argv)>2 else 60; TT=[]; NN=[]
S=None
for m in ("COCKPIT","CABINE","PORTES","FUSELAGE"):
    d=G.Modele(ps+"model/TBM960_%s_LOD0.gltf"%m)
    for n,(i,k),mat,X,I in d.morceaux():
        if "COL" in n[:12] or "OCCULT" in n or "invisible" in str(mat.get("extensions","")) or mat.get("alphaMode")=="BLEND" or "decal" in str(mat.get("extensions","")): continue
        T=X[I]; TT.append(T); NN+= [n+"|"+mat["name"]]*len(T)
        if n==NO: S=T
T=np.concatenate(TT).astype(np.float32); NN=np.array(NN); N=np.cross(S[:,1]-S[:,0],S[:,2]-S[:,0]); ar=np.linalg.norm(N,axis=1); N/=ar[:,None]+1e-20; up=N[:,1]>.2; rg=np.random.default_rng(2); q=rg.choice(np.flatnonzero(up),n0,p=ar[up]/ar[up].sum()); P=S[q].mean(1)+N[q]*.0004; print(NO,"aire vers le haut %.0f cm2 sur %.0f"%(1e4*ar[up].sum()/2,1e4*ar.sum()/2))
v0=T[:,0]; e1=T[:,1]-v0; e2=T[:,2]-v0
def lance(o,d):
    h=np.cross(d,e2); a=(e1*h).sum(1); a=np.where(np.abs(a)<1e-12,1e-12,a); s=o-v0; u=(s*h).sum(1)/a; c=np.cross(s,e1); w=(c@d)/a; t=(e2*c).sum(1)/a; ok=(u>=0)&(w>=0)&(u+w<=1)&(t>1e-5); t=np.where(ok,t,9e9); k=t.argmin(); return (NN[k],t[k],a[k]) if t[k]<9 else ("ciel",9,0)
C=Counter(); D={}
for p,n in zip(P,N[q]):
    for r in range(6):
        d=n+.9*rg.normal(size=3)/1.7; d/=np.linalg.norm(d)
        if d@n<.1: continue
        k,t,a=lance(p.astype(np.float32),d.astype(np.float32)); b="<3 mm" if t<.003 else "<3 cm" if t<.03 else "<30 cm" if t<.3 else "loin"; C[(k,b)]+=1
for k,c in C.most_common(14): print("  %4d  %s"%(c,k))
