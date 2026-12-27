import numpy as np
a=np.load("porte_fermee.npz"); b=np.load("porte_refonte.npz"); D={k:a[k] for k in a.files}
for n in ("PP_CADRE","PP_CADRE_JOINT","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_CAISSON","PP_JOINT_TUBE"):
    for s in "vt": D[n+"|"+s]=b[n+"|"+s]
np.savez("porte_coin.npz",**D)
