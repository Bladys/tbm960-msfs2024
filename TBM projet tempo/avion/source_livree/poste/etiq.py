import sys, numpy as np
from gltf_np import Modele
from composantes import soude, composantes, D
Z = {"badge_g": ((9, 6.5, -121.5), (15.6, 11, -118)), "badge_d": ((-15.6, 6.5, -121.5), (-9, 11, -118)), "alarmes": ((12.9, 18.2, -114.4), (15.3, 19.2, -113.9)), "voyants": ((8.4, 6.7, -114.4), (10.0, 8.2, -113.5)), "train": ((7.3, 5.2, -115.2), (10.4, 8.8, -113.2)), "parc": ((11.0, 4.0, -115.8), (14.6, 6.6, -114.0)), "feather": ((0.6, 3.2, -116.8), (2.2, 4.6, -115.0)), "pylone": ((-3.6, 1.6, -123), (3.6, 3.4, -116.5)), "selecteur": ((-2.6, -4, -124.2), (2.6, .6, -122.8)), "plafond": ((-12, 29.8, -133.5), (12.5, 33.2, -130.8))}
for q in range(5):
    m = Modele("%s/TBM960_FUSELAGE_LOD%d.gltf" % (D, q))
    for n, cle, mat, X, I in m.morceaux():
        nom = m.j["materials"][m.j["meshes"][m.N[cle[0]]["mesh"]]["primitives"][cle[1]]["material"]]["name"]
        if "ETIQ" not in nom: continue
        X = X / .0254; s = soude(X * .0254, 1e-6); k = np.unique(composantes(s[I], s.max() + 1), return_inverse=True)[1].reshape(-1); T = X[I]; nk = k.max() + 1; lo = np.full((nk, 3), 1e9); hi = -lo; np.minimum.at(lo, k, T.min(1)); np.maximum.at(hi, k, T.max(1)); nt = np.bincount(k)
        print("L%d" % q, n, cle, nom, len(I), "comp", nk)
        for z, (a, b) in Z.items():
            d = np.flatnonzero(((lo >= np.array(a)) & (hi <= np.array(b))).all(1))
            if q < 2 or len(d): print("   ", z, [(int(i), int(nt[i]), [round(float(v), 2) for v in (lo[i] + hi[i]) / 2], [round(float(v), 2) for v in hi[i] - lo[i]]) for i in d])
