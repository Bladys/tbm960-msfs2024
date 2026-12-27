"""cuir du dossier et appuie-tete seuls, vite : python ep3.py -> ap_ep.jpg"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src")
import sans_blender, numpy as np, siege as SG, cuirs as C
from mailles import Noeud; from noyau import vue; from PIL import Image
import mailles; mailles.deplie=lambda p,*a:(np.zeros((len(p.grille()[0]),2)),np.ones((1,2)))
L=[]
def lot(n,coul):
    d=n.d; f=d["f"]; v=d["v"]; k4=f[:,3]>=0; F=np.vstack([f[:,:3],f[k4][:,[0,2,3]]]); N=np.vstack([d["n"][:,:3],d["n"][k4][:,[0,2,3]]]); pan=np.r_[d["pan"],d["pan"][k4]]
    for i,p in enumerate(n.pan):
        k=pan==i
        if not k.any(): continue
        P=C.pose_dossier(v[F[k]]); NN=C.pose_dossier(N[k])-C.pose_dossier(np.zeros(3)); L.append((P.reshape(-1,3),np.arange(k.sum()*3).reshape(-1,3),NN.reshape(-1,3) if 1 else 0,(34,74,142) if "ruban" in p.nom else coul))
for f in (SG.dossier,):
    c,ts,P,B=f(); n=Noeud(f.__name__)
    for p in P: n.panneau(p,bavard=False)
    for b in B: n.fermeture(**b) if isinstance(b,dict) else n.bouchon(*b)
    n.fini(); n.controle(); lot(n,(205,193,173))
L=[(a,b,c.reshape(-1,3,3),d) for a,b,c,d in L]
K=C.pose_dossier(np.array([140.,583,-82])); print("coin",K)
c,ts,P,B=SG.dossier(); p=[p for p in P if p.nom=="dossier_bourrelet"][0]; T,Q,_=p.grille(); k=T>T.max()-1e-6; print("normales dessus",Q[k][::3],p.Ns(T[k],Q[k])[::3].round(2).tolist())
D=B[0]; k=(D["tq"][:,0]==0)&(D["tq"][:,1]>.6); print("normales bout",D["tq"][k][:,1],D["N"][k].round(2).tolist())
V=[(tuple(K+np.array([260,170,-300])),tuple(K),5.0),(tuple(K+np.array([330,60,-160])),tuple(K),8.5)]
X=lambda P:P.reshape(-1,3,3)
L=[(lambda k:(P.reshape(-1,3,3)[k].reshape(-1,3),np.arange(k.sum()*3).reshape(-1,3),N[k],c))((P.reshape(-1,3,3)[...,1]>330).any(1)&(P.reshape(-1,3,3)[...,0]>0).any(1)) for P,_,N,c in L]; L=[l for l in L if len(l[0])]
I=[vue(L,o,c,f=z,L=860,H=860) for o,c,z in V]; W=Image.new("RGB",(1720,860)); [W.paste(i,(860*k,0)) for k,i in enumerate(I)]; W.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/travail/ap_ep.jpg",quality=92)
