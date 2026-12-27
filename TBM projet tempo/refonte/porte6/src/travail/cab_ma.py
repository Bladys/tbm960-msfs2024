import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/exterieur/travail",T+"refonte/porte6/src"]; sys.argv=sys.argv[:1]; import peau as K
for n in ("masque_g","boite_masque_g"): c=K.C(n); print(n,"ferme",c.ferme,"s",c.q[:,0].min().round(1),c.q[:,0].max().round(1),"a",c.q[:,1].min().round(1),c.q[:,1].max().round(1),"S-peau",K.epaisseur(c.q).min().round(0),K.epaisseur(c.q).max().round(0))
from rendu import Modele
d=Modele(T+"cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf")
for n,(i,k),ma,P,I in d.morceaux(None):
    P=np.asarray(P)/.0254; g=(P[:,0]>12)&(P[:,2]<-145)&(P[:,2]>-163)&(P[:,1]>24)
    if g.sum()>10: q,e=K.vers_carte(P[g]); print(n,ma["name"],g.sum(),"s %.1f..%.1f a %.1f..%.1f e %.0f..%.0f"%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),e.min(),e.max()))
