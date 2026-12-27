# -*- coding: utf-8 -*-
import sys, json, numpy as np
sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/poste/outils")
from gltf_np import Modele
M=Modele("H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/TBM960_FUSELAGE_LOD0.gltf")
K=1/.0254
for nom,(i,k),mat,X,I in M.morceaux():
    X=X*K
    lo,hi=X.min(0),X.max(0)
    print("%-28s %-26s x %7.2f %7.2f  y %7.2f %7.2f  a %8.2f %8.2f  tri %6d"%(nom,mat.get("name"),lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],len(I)))
