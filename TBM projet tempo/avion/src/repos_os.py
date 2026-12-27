# -*- coding: utf-8 -*-
"""Maillages a os : le jeu deforme a partir de la position de repos des noeuds, pas des matrices inverseBindMatrices (vu dans le jeu le 24/12/2026 : cable du groupe de parc coupe en deux).
Verifie que les deux disent la meme chose, a 0,1 mm et 0,1 degre pres. Code 1 sinon.   python repos_os.py <dossier contenant des .gltf>"""
import glob, json, os, sys, numpy as np
CT = {5121: np.uint8, 5123: np.uint16, 5126: np.float32}


def tableau(j, d, i, n):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = np.dtype(CT[a["componentType"]]); o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride", t.itemsize * n)
    b = np.fromfile(os.path.join(d, j["buffers"][v["buffer"]]["uri"]), np.uint8, offset=o, count=s * (a["count"] - 1) + t.itemsize * n); return np.lib.stride_tricks.as_strided(b, (a["count"], t.itemsize * n), (s, 1)).copy().view(t).astype(float)


def locale(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    x, y, z, w = n.get("rotation", [0, 0, 0, 1]); M = np.eye(4); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", [1, 1, 1]), float); M[:3, 3] = n.get("translation", [0, 0, 0]); return M


def controle(f):
    j = json.load(open(f, encoding="utf-8")); d = os.path.dirname(f); N = j["nodes"]; pere = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; R = []
    def monde(i): return monde(pere[i]) @ locale(N[i]) if i in pere else locale(N[i])
    for k, s in enumerate(j.get("skins", [])):
        I = tableau(j, d, s["inverseBindMatrices"], 16).reshape(-1, 4, 4).transpose(0, 2, 1); porteur = [i for i, n in enumerate(N) if n.get("skin") == k]; Z = np.linalg.inv(monde(porteur[0])) if porteur else np.eye(4); E = [Z @ monde(o) @ m for o, m in zip(s["joints"], I)]; dp = 0.; da = 0.
        for o, e, m in zip(s["joints"], E, I):
            p = np.linalg.inv(m)[:3, 3]; dp = max(dp, float(np.linalg.norm((e @ np.r_[p, 1])[:3] - p))); da = max(da, float(np.degrees(np.arccos(np.clip((np.trace(e[:3, :3]) - 1) / 2, -1, 1)))))
        R.append((N[porteur[0]]["name"] if porteur else "?", len(s["joints"]), dp * 1000, da))
    return R


if __name__ == "__main__":
    mal = 0; n = 0
    for f in sorted(glob.glob(os.path.join(sys.argv[1], "**", "*.gltf"), recursive=True)):
        for nom, k, dp, da in controle(f): n += 1; m = dp > .1 or da > .1; mal += m; print("%-4s %-34s %-24s %2d os   repos/liaison : %8.2f mm  %7.3f degres" % ("MAL" if m else "ok", os.path.basename(f), nom, k, dp, da))
    print("%d maillages a os, %d a corriger" % (n, mal)); sys.exit(1 if mal else 0)
