# -*- coding: utf-8 -*-
"""python export_bc.py <projet> [image,image...] [LOD,LOD] : les pieces mobiles du capot dans le glTF, animees, contre la geometrie fabriquee (pieces_export.npz) menee par articulations.py.
Pour chaque piece et chaque image : plus grand ecart, en pouces, d'un sommet exporte a la surface fabriquee posee par la loi de mouvement."""
import sys, os, json
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import sans_blender, numpy as np, pieces_capot as P, articulations as AR
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(ICI)), "avion", "src")); from gltf_np import Modele
D = {}
for c in (1, -1):
    T = P._tirant(c); t = dict(pivot=list(map(float, T["q"])), axe=list(map(float, T["ax"])), angle=T["ang"], longueur=T["L"], direction=list(map(float, T["d0"])), course=float(T["course"]), **T["temps"]); t["palettes"] = P.palettes(c)[1]
    D[str(c)] = dict(point=list(map(float, P.charniere(c)[0])), axe=list(map(float, P.charniere(c)[1])), angle=P.OUVERTURE_PORTE, tirant=t)
A = AR.liste(json.dumps(D)); print("vrille", {k: round(v["vrille"], 2) for k, v in A.items() if "vrille" in v})
def loi(n, i):
    M = np.eye(4)
    while n: d = A[n]; R = np.array(d["repos"]); M = R @ np.array(AR.mouvement(d, i)) @ np.linalg.inv(R) @ M; n = d["parent"]
    return M
def quat(q): x, y, z, w = np.array(q, float) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def acc(d, i): a = d.j["accessors"][i]; v = d.j["bufferViews"][a["bufferView"]]; k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); assert a["componentType"] == 5126 and not v.get("byteStride"); return np.frombuffer(d.b, np.float32, a["count"] * k, o).reshape(-1, k).astype(float)
PJ = sys.argv[1]; IM = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0,2,4,8,30,50,70,76,80,86,92,95,100").split(",")]; z = np.load(os.path.join(PJ, "pieces_export.npz"), allow_pickle=False); noms = [str(n) for n in z["noms"]]; X = z["X"].astype(float); pi = z["piece"]
B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)      # glTF -> Blender
for L in (sys.argv[3] if len(sys.argv) > 3 else "0").split(","):
    d = Modele(os.path.join(PJ, "model", "TBM960_CAPOT_LOD%s.gltf" % L)); N = d.j["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; cles = {}
    for a in d.j["animations"]:
        for ch in a["channels"]: s = a["samplers"][ch["sampler"]]; cles[ch["target"]["node"], ch["target"]["path"]] = (acc(d, s["input"])[:, 0], acc(d, s["output"]))
    def monde(i, im):
        M = np.eye(4)
        while i is not None:
            n = N[i]; v = {}
            for q, df in (("translation", (0, 0, 0)), ("rotation", (0, 0, 0, 1))):
                if im is not None and (i, q) in cles: t, w = cles[i, q]; u = im / 30.; j = int(np.clip(np.searchsorted(t, u) - 1, 0, len(t) - 2)); f = np.clip((u - t[j]) / (t[j + 1] - t[j]), 0, 1); v[q] = w[j] * (1 - f) + w[j + 1] * f * (1 if q == "translation" or w[j] @ w[j + 1] >= 0 else -1)
                else: v[q] = np.array(n.get(q, df), float)
            K = np.eye(4); K[:3, :3] = quat(v["rotation"]); K[:3, 3] = v["translation"]; M = K @ M; i = par.get(i)
        return M
    for m in A:
        i = next(k for k, n in enumerate(N) if n.get("name") == m + "_MESH"); V = np.unique(np.concatenate([d.positions(p["attributes"]["POSITION"]) if hasattr(d, "positions") else None for p in d.j["meshes"][N[i]["mesh"]]["primitives"]]), axis=0) if hasattr(d, "positions") else None
        if V is None:
            k0 = [x for x in d.morceaux(None) if x[0] == m + "_MESH"]; V = np.concatenate([x[3] for x in k0]).astype(float); W0 = np.linalg.inv(monde(i, None)); V = V @ W0[:3, :3].T + W0[:3, 3]
        q = [k for k, n in enumerate(noms) if (n in (m, "VIS_" + m, m + "_INT") if m.startswith("PORTE") else n == m) or (m.startswith("PORTE") and n == "FERRURE_TIRANT_" + m[-1])]; F = X[np.isin(pi, q)]; r = np.random.default_rng(1).dirichlet((1, 1, 1), (len(F), 24)) if 0 else None
        w = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3]); S = np.einsum("bk,nkc->nbc", w, F).reshape(-1, 3); out = []
        # la loi dit ou va la piece fabriquee ; on ramene le sommet exporte au repos et on mesure sa distance aux sommets fabriques
        T_ = cKDTree(S); ref = None
        for im in IM:
            G = monde(i, im); Y = (V @ G[:3, :3].T + G[:3, 3]) @ B.T; C = np.linalg.inv(loi(m, im)); y = Y @ C[:3, :3].T + C[:3, 3]; e = T_.query(y)[0] / .0254; ref = y if ref is None else ref; out.append("%g:%.3f/%.3f" % (im, np.percentile(e, 99), np.abs(y - ref).max() / .0254))
        G = monde(i, None); Y = (V @ G[:3, :3].T + G[:3, 3]) @ B.T; print("LOD%s %-13s %5d sommets | repos glTF contre fabrique %.3f | image:ecart99/glissement %s" % (L, m, len(V), np.percentile(T_.query(Y)[0], 99) / .0254, " ".join(out)))
