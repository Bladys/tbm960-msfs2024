import bpy, numpy as np, json; from mathutils.bvhtree import BVHTree
T="H:/TBM 980/TBM 960/TBM projet tempo/"; E=T+"refonte/porte6/src/travail/cab_montage/"
def bvh(X): V=X.reshape(-1,3); return BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist())
Z=np.load(E+"avant.npz"); P=Z["P"]/.0254; meta=json.loads(str(Z["meta"])); A=np.load(E+"apres.npz"); Q=A["P"]/.0254; am=json.loads(str(A["meta"])); M=A["M"]
for n in ("SIE_023_01_MASQUE","SIE_023_02_MASQUE"):
    X=np.concatenate([P[p["deb"]:p["deb"]+p["n"]] for p in meta if p["noeud"]==n]); b=bvh(X); V=X.reshape(-1,3); print(n,"boite x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f"%(V[:,0].min(),V[:,0].max(),V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max()))
    for titre,Y,sel in (("AVANT (coque + cabine)",P,np.concatenate([np.arange(p["deb"],p["deb"]+p["n"]) for p in meta if p["noeud"]=="COCKPIT_COQUE" or p["noeud"]=="CABINE_MESH" and "PAROIS" in p["mat"]])),("APRES",Q,np.flatnonzero(np.array([am[m]["noeud"].startswith(("CABINE_GARNI","CABINE_JOINTS","CABINE_PLAFOND","PP6_","COCKPIT_COQUE","COQ_PLAF","CABINE_ARCHE")) for m in M])))):
        o=b.overlap(bvh(Y[sel])); print("   %-24s paires croisees avec les parois : %d"%(titre,len(o)))

import re
neuf=np.array([("NEUF_" in am[i]["mat"]) and am[i]["noeud"].startswith(("CABINE_GARNI","CABINE_PLAFOND","CABINE_MUR_BAS","CABINE_TABLETTES","ISSUE_GARNITURE","ISSUE_REBORD","CABINE_JOINTS")) for i in M]); b=bvh(Q[neuf]); idx=np.flatnonzero(neuf)
from collections import Counter
sie=np.array([am[i]["module"]=="CABINE" and "SIEGES" in am[i]["mat"] for i in M]); print("faces de sieges cabine",int(sie.sum())); sidx=np.flatnonzero(sie)
if len(sidx): print("sieges x parois",Counter((am[M[sidx[i]]]["noeud"],am[M[idx[j]]]["noeud"]) for i,j in bvh(Q[sie]).overlap(b)))
