import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
import numpy as np, lu, facettes_jeu as F, os
P = lu.charge(); inv = {v: k for k, v in lu.ZONE_DE.items()}
for z in ("planche_centre", "planche_cotes", "console", "sieges"):
    n = inv[z]; S = np.flatnonzero(P.mat == P.mats.index(n)); im = F.carte(os.path.join(P.dossier, "texture", n + "_NORM.png")); r = []
    for nom, i, v in (("maille seule", None, 1), ("DirectX", im, 1), ("vert inverse", im, -1)):
        m = F.mesure(P, S, i, vert=v); q = (m["pli"] > 4); r.append("%s : moyenne %.2f, mediane %.2f, plus de 3 degres %.1f m" % (nom, np.average(m["saut"][q], weights=m["mm"][q]), np.median(m["saut"][q]), m["mm"][m["saut"] > 3].sum() / 1000))
    print(z, "|", " | ".join(r), flush=True)
