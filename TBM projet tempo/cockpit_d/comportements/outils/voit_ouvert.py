# -*- coding: utf-8 -*-
"""Une commande sous son cache : cache ouvert, la voit-on, et peut-on la cliquer ? Lance des rayons depuis plusieurs places vers la pièce ; dit quelle pièce ils touchent d'abord.

    python outils/voit_ouvert.py [dossier du modèle]          (lecture seule ; modèle de la copie d'essai par défaut)"""
import collections, json, os, sys
import numpy as np
sys.dont_write_bytecode = True
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"
MOD = D + "integration/essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit/attachments/Rays/TBM960_Cockpit/model/"
CACHES = [("SUP_014", "SUP_015"), ("SUP_033", "SUP_034"), ("GAU_016", "GAU_017"), ("GAU_038", "GAU_039"), ("CEN_040", "CEN_041"), ("CON_008", "CON_009"), ("DIS_001", "DIS_002")]
DEC = np.array([0, 0, 1.10])                          # repère des caméras du coordinateur -> repère du poste
OEIL = {"œil du pilote": (.32, .566, -4.72), "penché de 15 cm": (.17, .60, -4.60), "gros plan plafond": (.06, .60, -4.62), "droit dessous": (.07, .55, -4.40)}


class Gltf:
    def __init__(s, dossier):
        s.j = json.load(open(dossier + "TBM960_COCKPIT_LOD0.gltf", encoding="utf-8")); s.b = open(dossier + s.j["buffers"][0]["uri"], "rb").read(); s.N = s.j["nodes"]; s.pere = {c: i for i, n in enumerate(s.N) for c in n.get("children", [])}; s.nom = {n.get("name"): i for i, n in enumerate(s.N)}; s.pose = {}

    def vue(s, k):
        a = s.j["accessors"][k]; v = s.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); t = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5122: "<i2", 5120: "i1", 5121: "u1"}[a["componentType"]]; n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; l = np.dtype(t).itemsize * n; st = v.get("byteStride", l)
        x = np.lib.stride_tricks.as_strided(np.frombuffer(s.b, np.uint8, offset=o)[: st * (a["count"] - 1) + l], (a["count"], l), (st, 1)).copy().view(t).reshape(-1, n); return x / {5122: 32767., 5120: 127., 5123: 65535., 5121: 255.}.get(a["componentType"], 1.) if a.get("normalized") else x

    def anime(s, nom, pct):
        """place le nœud là où son animation le met à pct %"""
        for a in s.j.get("animations", []):
            if a.get("name") != nom: continue
            for c in a["channels"]:
                q = a["samplers"][c["sampler"]]; t = s.vue(q["input"])[:, 0].astype(float); y = s.vue(q["output"]).astype(float); x = t[0] + (t[-1] - t[0]) * pct / 100; k = np.array([np.interp(x, t, y[:, i]) for i in range(y.shape[1])])
                if c["target"]["path"] == "rotation": k /= np.linalg.norm(k)
                s.pose.setdefault(c["target"]["node"], {})[c["target"]["path"]] = k
            return True
        return False

    def local(s, i):
        n = dict(s.N[i]); p = s.pose.get(i, {}); M = np.eye(4)
        if "matrix" in n and not p: return np.array(n["matrix"]).reshape(4, 4).T
        x, y, z, w = p.get("rotation", n.get("rotation", [0, 0, 0, 1])); M[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        M[:3, :3] = M[:3, :3] * np.array(p.get("scale", n.get("scale", [1, 1, 1]))); M[:3, 3] = p.get("translation", n.get("translation", [0, 0, 0])); return M

    def monde(s, i): return s.monde(s.pere[i]) @ s.local(i) if i in s.pere else s.local(i)

    def triangles(s):
        T, Q = [], []
        for i, n in enumerate(s.N):
            if "mesh" not in n: continue
            M = s.monde(i)
            for p in s.j["meshes"][n["mesh"]]["primitives"]:
                X = s.vue(p["attributes"]["POSITION"])[:, :3].astype(float); I = s.vue(p["indices"])[:, 0].astype(int); e = p.get("extras", {}).get("ASOBO_primitive", {})
                if e: I = I[e.get("StartIndex", 0): e.get("StartIndex", 0) + 3 * e["PrimitiveCount"]] + e.get("BaseVertexIndex", 0)
                X = X[I] @ M[:3, :3].T + M[:3, 3]; T.append(X.reshape(-1, 3, 3)); Q += [n.get("name")] * (len(X) // 3)
        return np.concatenate(T), np.array(Q)


def touche(T, o, d):
    """distance du premier triangle touché par chaque rayon : (indice, t) ; T réduit aux triangles proches du faisceau"""
    A, E1, E2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; R = []
    for v in d:
        P = np.cross(v, E2); det = (E1 * P).sum(1); ok = np.abs(det) > 1e-14; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - A; u = (s * P).sum(1) * inv; Qv = np.cross(s, E1); w = (Qv @ v) * inv; t = (E2 * Qv).sum(1) * inv
        m = ok & (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (t > 1e-3); R.append((int(np.where(m)[0][t[m].argmin()]), float(t[m].min())) if m.any() else (-1, 9e9))
    return R


if __name__ == "__main__":
    dossier = sys.argv[1] + "/" if len(sys.argv) > 1 else MOD; print("modèle :", dossier[-70:]); al = np.random.default_rng(3)
    for c, k in CACHES:
        g = Gltf(dossier)
        if c not in g.nom or k not in g.nom: print(c, k, "absents"); continue
        ferme = g.triangles(); g.anime(k, 100); g.anime(k + "_VERRE", 100); T, Q = g.triangles(); dedans = lambda n, r: (lambda i: any(x == g.nom[r] for x in chaine(g, i)))(g.nom[n])
        def chaine(g, i):
            L = [i]
            while L[-1] in g.pere: L.append(g.pere[L[-1]])
            return L
        fam = {n: ("commande" if dedans(n, c) else "cache" if dedans(n, k) else n) for n in set(Q)}; F = np.array([fam[n] for n in Q]); ici = T[F == "commande"]; ce = ici.reshape(-1, 3); print("== %s sous %s : pièce de %.0f x %.0f x %.0f mm" % (c, k, *((ce.max(0) - ce.min(0)) * 1000)))
        for nom, o in OEIL.items():
            o = np.array(o) + DEC; aire = np.linalg.norm(np.cross(ici[:, 1] - ici[:, 0], ici[:, 2] - ici[:, 0]), axis=1); j = al.choice(len(ici), 220, p=aire / aire.sum()); r = al.random((220, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); P = ici[j, 0] + r[:, :1] * (ici[j, 1] - ici[j, 0]) + r[:, 1:] * (ici[j, 2] - ici[j, 0]); d = P - o; n = np.linalg.norm(d, axis=1); d /= n[:, None]
            axe = d.mean(0) / np.linalg.norm(d.mean(0)); ang = np.arccos(np.clip(d @ axe, -1, 1)).max(); ce2 = T.mean(1) - o; ray = np.linalg.norm(T - T.mean(1, keepdims=True), axis=2).max(1); dist = ce2 @ axe; per = np.linalg.norm(ce2 - dist[:, None] * axe, axis=1); m = (dist + ray > 0) & (per - ray <= np.tan(ang) * (dist + ray) + .001) & (dist - ray < n.max() + .01); q = np.where(m)[0]
            H = [x for x in touche(T[q], o, d)]; C = collections.Counter(F[q[i]] if i >= 0 else "rien" for (i, t) in H)
            print("   %-20s %s" % (nom, " ; ".join("%s %.0f %%" % (a, 100 * b / len(H)) for a, b in C.most_common(5))))
