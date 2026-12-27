import sys, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/exterieur/travail",T+"refonte/porte6/src"]; sys.argv=sys.argv[:1]
from rendu import Modele; import peau as K
c=K.C("porte_cabine"); X=[]
d=Modele(T+"cockpit_d/integration/final/projet/model/TBM960_PORTES_LOD0.gltf")
for n,(i,k),ma,P,I in d.morceaux(None):
    if n!="PORTES_MESH" and "FUSELAGE" not in n and not n.startswith("PORTES"): continue
    P=(np.asarray(P)/.0254)[np.asarray(I).reshape(-1,3)]; g=(P[:,:,0].min(1)>8)&(P[:,:,2].min(1)<-190)&(P[:,:,2].max(1)>-250)
    P=P[g]; w=np.random.default_rng(0).dirichlet((1,1,1),(len(P),12)); X.append(np.concatenate([P.reshape(-1,3),np.einsum("nkj,njc->nkc",w,P).reshape(-1,3)]))
X=np.concatenate(X); q,e=K.vers_carte(X); l,t=c.proche(q); g=(e>-2)&(e<25)&(t>5)&(t<130)
print("n",g.sum(), "L",c.longueur_mm)
for k in np.arange(0,c.longueur_mm,100): m=g&(np.abs(l-k)<25); a=c.a([k])[0]; print("l %5d s %.1f a %.1f  bord %s"%(k,a[0],a[1],np.percentile(t[m],[50,98,100]).round(0) if m.any() else "-"),"e a t>40:",np.percentile(e[m&(t>40)],[5,95]).round(1) if (m&(t>40)).any() else "")
