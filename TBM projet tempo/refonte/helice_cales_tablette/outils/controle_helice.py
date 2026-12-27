# -*- coding: utf-8 -*-
"""Controles propres a l'helice, sans Blender : animation du calage identique image par image a celle du modele de reference, a chaque niveau ; jeu entre pales et cone a tous les calages.
python controle_helice.py <dossier des modeles de reference> <dossier des modeles neufs>"""
import os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils"); from gltf_np import Modele
from scipy.spatial import cKDTree
REF, NEUF = sys.argv[1:3]; ECHECS = 0; ANIM = "PROPELLER_PITCH"


def dit(ok, t):
    global ECHECS
    ECHECS += not ok; print(("ok    " if ok else "ECHEC ") + t, flush=True)


# 1. animation, image par image
for q in range(5):
    fa, fb = (os.path.join(d, "TBM960_HELICE_LOD%d.gltf" % q) for d in (REF, NEUF)); a, b = Modele(fa), Modele(fb); ia, ib = ({x["name"]: i for i, x in enumerate(m.N)} for m in (a, b)); C = sorted(set(ia) & set(ib)); aa = [x for x in a.j.get("animations", []) if x["name"] == ANIM]; ab = [x for x in b.j.get("animations", []) if x["name"] == ANIM]
    dit(bool(aa) == bool(ab), "niveau %d : animation %s %s" % (q, ANIM, "presente" if ab else "absente des deux"))
    if not aa or not ab: continue
    da, db = (max(float(m.lit(s["input"])[-1]) for s in x[0]["samplers"]) for m, x in ((a, aa), (b, ab))); pire = (0, 0, "", 0)
    for i in range(int(round(da * 30)) + 1):
        Wa, Wb = a.mondes({ANIM: i / 30}), b.mondes({ANIM: i / 30})
        for n in C:
            Ma, Mb = Wa[ia[n]], Wb[ib[n]]; e = np.linalg.norm(Ma[:3, 3] - Mb[:3, 3]) * 1000; g = np.degrees(np.arccos(np.clip((np.trace(Ma[:3, :3].T @ Mb[:3, :3]) - 1) / 2, -1, 1)))
            if e + g > pire[0] + pire[1]: pire = (e, g, n, i)
    dit(abs(da - db) < 1e-3 and pire[0] < .05 and pire[1] < .05, "niveau %d : duree %.3f et %.3f s, %d noeuds communs, ecart le plus grand %.4f mm et %.4f degre (%s, image %d)" % (q, da, db, len(C), *pire))


# 2. jeu entre les pales et le cone
def points(X, I, pas):
    """points sur les triangles, a moins de <pas> metres les uns des autres"""
    T = X[I]; l = max(np.linalg.norm(T[:, i] - T[:, i - 1], axis=1).max() for i in range(3)); R = []
    L = np.max([np.linalg.norm(T[:, i] - T[:, i - 1], axis=1) for i in range(3)], axis=0); n = np.clip(np.ceil(L / pas).astype(int), 1, 60)
    for k in np.unique(n):
        u, v = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); g = (u + v) <= k; w = np.stack([1 - (u + v) / k, u / k, v / k], -1)[g]; R.append(np.einsum("wk,tkc->twc", w, T[n == k]).reshape(-1, 3))
    return np.vstack(R)


for nom, d in (("reference", REF), ("neuf", NEUF)):
    m = Modele(os.path.join(d, "TBM960_HELICE_LOD0.gltf")); jeux = []
    for beta in (-9.3, -5, 0, 5, 10, 15, 19.5, 30, 45, 60, 75, 86.1):
        pale, cone, axe = [], [], None
        for n, (i, k), ma, X, I in m.morceaux({ANIM: (90 - beta) / 30}):
            if n == "CONE_HELICE" or "CONE_HELICE" in m.ancetres(i): cone.append((X, I)); continue
            if n != "PROP_DETAIL_MESH": continue
            p = m.j["meshes"][m.N[i]["mesh"]]["primitives"][k]; j = m.lit(p["attributes"]["JOINTS_0"]); w = m.lit(p["attributes"]["WEIGHTS_0"]).astype(float); os_ = np.array([m.N[q]["name"] for q in m.j["skins"][m.N[i]["skin"]]["joints"]])[j[np.arange(len(j)), w.argmax(1)]]; g = np.char.startswith(os_.astype(str), "HEL_PALE"); t = g[I].all(1); pale.append((X, I[t]))
        cx = np.vstack([X[np.unique(I)] for X, I in cone]); c = cx.mean(0); r = np.linalg.norm(cx[:, :2] - c[:2], axis=1).max(); z0, z1 = cx[:, 2].min() - .02, cx[:, 2].max() + .02; PP = []
        for X, I in pale: T = X[I]; g = ((np.linalg.norm(T[:, :, :2] - c[:2], axis=2) < r + .05) & (np.linalg.norm(T[:, :, :2] - c[:2], axis=2) > .45 * r) & (T[:, :, 2] > z0) & (T[:, :, 2] < z1)).any(1); PP.append(points(X, I[g], .0012))
        PC = np.vstack([points(X, I, .0012) for X, I in cone]); PC = PC[np.linalg.norm(PC[:, :2] - c[:2], axis=1) > .45 * r]; d_, i_ = cKDTree(np.vstack(PP)).query(PC, distance_upper_bound=.05, workers=4); k = int(np.argmin(d_)); jeux.append((beta, d_[k] * 1000, np.round(PC[k], 3).tolist()))
    print("jeu pale et cone, %s : " % nom + " | ".join("%.1f : %.1f mm" % x[:2] for x in jeux)); pire = min(jeux, key=lambda x: x[1]); dit(pire[1] > 1.5, "%s : jeu le plus petit %.1f mm au calage %.1f, en %s" % (nom, pire[1], pire[0], pire[2]))
print("RESULTAT : %d echec(s)" % ECHECS)
