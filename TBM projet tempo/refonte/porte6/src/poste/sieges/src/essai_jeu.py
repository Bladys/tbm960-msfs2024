# -*- coding: utf-8 -*-
"""essai_jeu.py (sans Blender) : mes pieces d'aujourd'hui, au repos, contre toutes les autres zones de l'export assemble (socle/jeu/model/TBM960_COCKPIT_LOD0.gltf). Rend les noeuds qui se croisent, en pouces H."""
import sys, json; sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, sans_blender, construire as K, croise as X
G = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/jeu/model/TBM960_COCKPIT_LOD0"


def monde():
    """Noeud -> triangles (n,3,3) dans H (pouces)."""
    J = json.load(open(G + ".gltf", encoding="utf8")); B = np.fromfile(G + ".bin", np.uint8); T = {}
    def lit(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; t = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); p = v.get("byteStride") or k * np.dtype(t).itemsize; return np.lib.stride_tricks.as_strided(np.frombuffer(B, t, count=1, offset=o) if False else B[o:o + p * (a["count"] - 1) + k * np.dtype(t).itemsize].copy(), (a["count"], k * np.dtype(t).itemsize), (p, 1)).copy().view(t).reshape(a["count"], k)
    def va(i, M):
        n = J["nodes"][i]; L = np.eye(4); q = n.get("rotation"); s = n.get("scale", (1, 1, 1))
        if q: x, y, z, w = q; L[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        L[:3, :3] *= np.array(s); L[:3, 3] = n.get("translation", (0, 0, 0)); M = M @ L
        if "mesh" in n:
            for p in J["meshes"][n["mesh"]]["primitives"]:
                v = lit(p["attributes"]["POSITION"]).astype(float); v = (v @ M[:3, :3].T + M[:3, 3]) / .0254; ii = lit(p["indices"]).astype(int).ravel(); e = p.get("extras", {}).get("ASOBO_primitive"); b = 0
                if e: ii = ii[e.get("StartIndex", 0):e.get("StartIndex", 0) + 3 * e["PrimitiveCount"]]; b = e.get("BaseVertexIndex", 0)
                T.setdefault(n["name"], []).append(v[ii + b].reshape(-1, 3, 3))
        for c in n.get("children", []): va(c, M)
    for r in J["scenes"][J.get("scene", 0)]["nodes"]: va(r, np.eye(4))
    return {k: np.concatenate(v) for k, v in T.items()}


if __name__ == "__main__":
    W = {k: t for k, t in monde().items() if not k.startswith("SIE_") and "SIEGES" not in k and "OCCULTEUR" not in k and "COLLISION" not in k}; print(len(W), "noeuds des autres zones,", sum(map(len, W.values())), "triangles"); K.finitions(); N = K.tous()
    a = np.concatenate(list(W.values())); print("boite H", a.min((0, 1)).round(1), a.max((0, 1)).round(1))
    for n in N:
        t = X.triangles(n.lots) / 25.4 + np.array([12.3, 0, -140.0])
        for c in getattr(n, "cotes", (1, -1)):
            A = t * np.array([c, 1, 1]); lo, hi = A.min((0, 1)) - .01, A.max((0, 1)) + .01
            for k, b in W.items():
                b = b[((b.max(1) >= lo) & (b.min(1) <= hi)).all(1)]
                if not len(b): continue
                m, p = X.croise(A, b)
                if m: print("%-24s %s  %-24s %5d  x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f" % (n.nom, "gauche" if c > 0 else "droite", k, m, *[f(p[:, i]) for i in range(3) for f in (np.min, np.max)]))
