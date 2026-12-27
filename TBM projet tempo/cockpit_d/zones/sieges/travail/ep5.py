import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src")
import numpy as np, sans_blender, construire as K, essai_voisins as E, croise as X, pose_masque as PM
A=np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/travail/voisins_mailles.npz"); noms=sorted({k.rsplit("|",1)[0] for k in A.files if k.startswith("coque|")}); print(noms)
K.finitions(); N={n.nom:n for n in K.masques()+K.casque()}
OEIL={1:np.array([(-11.4-12.3)*25.4,25.2*25.4,(-135+140)*25.4]),-1:None}
def lots(n):
    D={}
    for l in n.lots:
        for f,il in zip(l["f"],l["il"]): D.setdefault(il.split("#")[0],[]).extend([l["v"][[f[0],f[j],f[j+1]]] for j in range(1,len(f)-1)])
    return {k:np.array(v) for k,v in D.items()}
def tir(P,o,T):
    """premier obstacle T entre P et l'oeil o : distance depuis P (mm) ou inf"""
    r=np.full(len(P),np.inf); d=o-P; L=np.linalg.norm(d,axis=1,keepdims=True); d=d/L; e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]
    for i in range(len(P)):
        h=np.cross(d[i],e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-9; f=np.where(ok,1/np.where(ok,a,1),0); s=P[i]-T[:,0]; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@d[i]); t=f*(e2*q).sum(1); m=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>.05)&(t<L[i]); r[i]=t[m].min() if m.any() else np.inf
    return r
# cote +1 : paroi gauche (_02, sans miroir) ; -1 : paroi droite, ramenee par miroir
for cote in (1,-1):
    T=np.concatenate([E.voisin(n,cote) for n in noms]); g=(T.reshape(-1,3,3)[...,1].max(1)>520)&(T[...,2].max(1)>-700)&(T[...,2].min(1)<-50); T=T[g]
    o=np.array([(x*cote-12.3)*25.4 for x in (11.4,)]+[25.2*25.4,5*25.4]) ; o2=np.array([(-11.4*cote-12.3)*25.4,25.2*25.4,5*25.4])
    for nom,n in N.items():
        if nom=="SIE_CASQUE" and cote==1: continue
        for k,t in lots(n).items():
            P=t.mean(1); nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(nn,axis=1)/2; 
            for q,oo in (("oeil en face",o2),("oeil meme cote",o)):
                vis=((oo-P)*nn).sum(1)>0
                if not vis.any(): continue
                r=tir(P[vis],oo,T); c=r<60; 
                if c.any(): print("paroi","GD"[cote<0],nom,k,q,": %d faces sur %d, %.0f mm2 sur %.0f cachees par la coque ; coque devant de %.1f a %.1f mm"%(c.sum(),vis.sum(),ar[vis][c].sum(),ar[vis].sum(),r[c].min(),r[c].max()))
    C=X.triangles([l for nom,n in N.items() if nom=="SIE_CASQUE" for l in n.lots]) if cote<0 else None
