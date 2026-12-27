import croise as K, etats as E, numpy as np, vue as V
from gltf_np import Modele
m=Modele(V.S.MODELES+"/TBM960_FUSELAGE_LOD0.gltf")
import fabrique as F
P=F.H_PY(0,-119.5); Pi=np.linalg.inv(P)
M=K.pieces(E.DESSIN)
T=M["POSTE_GAZ"].reshape(-1,3); L=T@Pi[:3,:3].T+Pi[:3,3]
# coupe par tranche Z
for z0 in np.arange(-.4,3.5,.15):
    q=(L[:,2]>=z0)&(L[:,2]<z0+.15)
    if q.any(): print("%.2f"%z0, "X %.2f..%.2f Y %.2f..%.2f"%(L[q,0].min(),L[q,0].max(),L[q,1].min(),L[q,1].max()), q.sum())
FX=K.Fixe(); C=FX.T.reshape(-1,3)@Pi[:3,:3].T+Pi[:3,3]; C=C.reshape(-1,3,3)
q=((C.min(1)>(-1.6,-1.2,.3))&(C.max(1)<(2.4,2.2,3.6))).all(1); print("restes fixes pres du pommeau :", {l:int((FX.L[q]==l).sum()) for l in np.unique(FX.L[q])})
