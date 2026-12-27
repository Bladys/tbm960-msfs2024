# -*- coding: utf-8 -*-
"""Signe des rotations dans les glTF exportes. Deux quaternions opposes decrivent la meme pose ; si deux images voisines n'ont pas le meme signe, un lecteur qui interpole sans
precaution fait tourner la piece presque d'un tour entre les deux. L'exporteur reechantillonne les courbes et peut perdre le signe continu pose dans Blender : on le retablit ici.
usage : signes_continus(<fichier .gltf>) apres l'export ; rend le nombre de courbes corrigees."""
import json, os
import numpy as np


def signes_continus(p):
    g = json.load(open(p, encoding="utf-8")); f = os.path.join(os.path.dirname(p), g["buffers"][0]["uri"]); b = None; vus, n = set(), 0
    for a in g.get("animations", []):
        for c in a["channels"]:
            i = a["samplers"][c["sampler"]]["output"]
            if c["target"]["path"] != "rotation" or i in vus: continue
            vus.add(i); A = g["accessors"][i]; v = g["bufferViews"][A["bufferView"]]; assert A["componentType"] == 5126 and A["type"] == "VEC4" and v.get("byteStride", 16) == 16 and a["samplers"][c["sampler"]].get("interpolation") != "CUBICSPLINE", (p, i)
            if b is None: b = bytearray(open(f, "rb").read())
            d = v.get("byteOffset", 0) + A.get("byteOffset", 0); q = np.frombuffer(bytes(b[d:d + 16 * A["count"]]), "<f4").reshape(-1, 4).copy(); s = np.cumprod(np.where((q[1:] * q[:-1]).sum(1) < 0, -1.0, 1.0))
            if (s < 0).any(): q[1:] *= s[:, None]; b[d:d + q.nbytes] = q.astype("<f4").tobytes(); n += 1
    if n: open(f, "wb").write(bytes(b))
    return n


if __name__ == "__main__":
    import sys
    for d in sys.argv[1:]:
        for x in sorted(os.listdir(d)) if os.path.isdir(d) else [d]:
            if x.endswith(".gltf"): print("%-28s %d courbes de rotation corrigees" % (x, signes_continus(os.path.join(d, x) if os.path.isdir(d) else x)))
