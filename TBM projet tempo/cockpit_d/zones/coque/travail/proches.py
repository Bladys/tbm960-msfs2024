"""proches.py : gravures de la bosse cachees par la casquette ; profondeur des pieces de sieges derriere les parois"""
import numpy as np
from croise import *
V=np.load("voisins.npz"); C=coque(); cas=np.concatenate([t for k,t in C.items() if k[0]=="COQ_CASQUETTE"]); mas={k:t for k,t in C.items() if k[1].startswith(("masque_","boitier_"))}
v,t,n=V["planche_centre|v"],V["planche_centre|t"],V["planche_centre|n"]
G=v[t[n=="PLANCHE_CENTRE_GRAVURES"]]; s=(np.abs(G[:,:,0]).max(1)<2.5)&(G[:,:,1].min(1)>21); G=G[s]
def touche(o,P,T):
    e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; r=[]
    for p in P:
        d=p-o; h=np.cross(d,e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-12; f=1/np.where(ok,a,1); q=o-T[:,0]; u=f*(q*h).sum(1); w=np.cross(q,e1); z=f*(w@d); k=f*(e2*w).sum(1); r.append(bool((ok&(u>=0)&(z>=0)&(u+z<=1)&(k>1e-3)&(k<.9995)).any()))
    return np.array(r)
for nom,o in (("pilote",(11.4,25.2,-135.)),("copilote",(-11.4,25.2,-135.))): c=touche(np.array(o),G.mean(1),cas); print(nom,"gravures cachees",int(c.sum()),"/",len(c), G.mean(1)[c].round(2).tolist()[:6])
S,ts,ns=V["sieges|v"],V["sieges|t"],V["sieges|n"]
for o in ("SIE_023_01","SIE_023_02","SIE_CASQUE"):
    P=np.unique(S[ts[ns==o]].reshape(-1,3).round(4),axis=0)
    for k,T in mas.items():
        N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(N,axis=1); g=a>1e-5; T1=T[g]; N=N[g]/a[g][:,None]; c=T1.mean(1)
        q=P[((P>c.min(0)-1)&(P<c.max(0)+1)).all(1)]
        if not len(q): continue
        d=np.linalg.norm(q[:,None]-c[None],axis=2); i=d.argmin(1); e=((q-c[i])*N[i]).sum(1); m=(d.min(1)<1.2)&(e<0)
        if m.any(): print(o,k[1],"derriere la paroi",int(m.sum()),"/",len(P),"profondeur mm max %.1f mediane %.1f"%(-e[m].min()*25.4,-np.median(e[m])*25.4))
