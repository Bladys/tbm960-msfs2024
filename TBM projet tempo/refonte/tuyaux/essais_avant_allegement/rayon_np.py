"""rayon_np.py : premier objet touche, sans Blender, dans les modeles glTF deja exportes"""
import sys, json, os, glob; sys.dont_write_bytecode = True
import numpy as np
sys.path.insert(0, os.environ.get("SRC_") or "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src")
from gltf_np import Modele
D = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/projet/model/"
def charge(noms):
    T = []; N = []
    for f in noms:
        for n, k, m, X, I in Modele(D + f).morceaux():
            T.append(X[I]); N += [n] * len(I)
    return np.concatenate(T), np.array(N)
if __name__ == "__main__":
    for f in sys.argv[1:]:
        for n, k, m, X, I in Modele(D + f).morceaux(): print(f[:18], n[:34], len(I), X.min(0).round(2), X.max(0).round(2))
