# -*- coding: utf-8 -*-
"""Place des pieces du poste detaille sur l'ecran (image 1456 x 819).
   python vise_cockpit.py vue TITRE motif ...   |   python vise_cockpit.py "pose x y z tx ty tz fov" motif ...
   motif : bout du nom d'un noeud, par exemple SUP_004 ; caches=1 en fin de ligne : teste si une autre piece passe devant le centre"""
import re, sys, json, numpy as np
B = "cockpit_d/integration/essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit/"; D = B + "attachments/Rays/TBM960_Cockpit/model/"; Lx, Hy = 1456., 819.
j = json.load(open(D + "TBM960_COCKPIT_LOD0.gltf", encoding="utf-8")); b = open(D + j["buffers"][0]["uri"], "rb").read(); N = j["nodes"]; pere = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; nom = {n.get("name"): i for i, n in enumerate(N)}
def loc(n):
    if "matrix" in n: return np.array(n["matrix"]).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.get("rotation", [0, 0, 0, 1]); M[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    M[:3, :3] = M[:3, :3] * np.array(n.get("scale", [1, 1, 1])); M[:3, 3] = n.get("translation", [0, 0, 0]); return M
memo = {}
def monde(i):
    if i not in memo: memo[i] = monde(pere[i]) @ loc(N[i]) if i in pere else loc(N[i])
    return memo[i]
def brut(a):
    a = j["accessors"][a]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); return a, v, o
def sommets(p):
    a, v, o = brut(p["attributes"]["POSITION"]); st = v.get("byteStride", 12); assert a["componentType"] == 5126, a
    return np.lib.stride_tricks.as_strided(np.frombuffer(b, np.uint8, offset=o)[: st * (a["count"] - 1) + 12], (a["count"], 12), (st, 1)).copy().view("<f4").reshape(-1, 3).astype(float)
def points(i, enfants=True):
    n = N[i]; R = []
    if "mesh" in n:
        for p in j["meshes"][n["mesh"]]["primitives"]:
            X = sommets(p); M = monde(i); 
            if "extras" in p and "ASOBO_primitive" in p["extras"] and "indices" in p:
                e = p["extras"]["ASOBO_primitive"]; a, v, o = brut(p["indices"]); t = {5123: "<u2", 5125: "<u4"}[a["componentType"]]; I = np.frombuffer(b, t, a["count"], o)[e.get("StartIndex", 0): e.get("StartIndex", 0) + 3 * e["PrimitiveCount"]] + e.get("BaseVertexIndex", 0); X = X[np.unique(I)]
            R.append(X @ M[:3, :3].T + M[:3, 3])
    if enfants:
        for c in n.get("children", []): R += points(c)
    return R
def camera(a):
    if a[0] != "vue": x = [float(v) for v in a[0].split()[1:]]; C, T = np.array(x[:3]), np.array(x[3:6]); return C, (T - C) / np.linalg.norm(T - C), x[6], a[1:]
    t = open(B + "common/config/cameras.cfg", encoding="utf-8").read(); s = t[t.index('Title = "%s"' % a[1]):]; f = lambda k: [float(v) for v in re.search(k + r"\s*=\s*([^\n;]+)", s).group(1).split(",")]
    x, p, z = f("InitialXyz"), f("InitialPbh"), f("InitialZoom")[0]; C = np.array([.32 - x[0], .566 + x[1], -4.72 + x[2]]); th, ps = np.radians(p[0]), np.radians(p[2])
    return C, np.array([-np.sin(ps) * np.cos(th), np.sin(th), np.cos(ps) * np.cos(th)]), 49. * .35 / z if z != .35 else 49., a[2:]
if __name__ == "__main__":
    dec = np.array([0, 0, -1.10]); m = [v for v in sys.argv[1:] if v.startswith("dec=")]; args = [v for v in sys.argv[1:] if not v.startswith("dec=")]
    if m: dec = np.array([float(v) for v in m[0][4:].split(",")])
    C, f, fov, noms = camera(args); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); F = Hy / 2 / np.tan(np.radians(fov) / 2)
    for q in noms:
        for k in sorted(k for k in nom if k and q in k):
            P = points(nom[k])
            if not P: continue
            P = np.concatenate(P) + dec; d = P - C; z = d @ f
            if z.max() < .05: print("%-30s derriere" % k); continue
            X, Y = Lx / 2 + F * (d @ r) / np.maximum(z, .05), Hy / 2 - F * (d @ u) / np.maximum(z, .05)
            print("%-30s ecran (%4.0f, %4.0f)  x %4.0f a %4.0f  y %4.0f a %4.0f  a %.2f m" % (k, (X.min() + X.max()) / 2, (Y.min() + Y.max()) / 2, X.min(), X.max(), Y.min(), Y.max(), np.median(z)))
