# -*- coding: utf-8 -*-
"""Volumes de collision du fuselage, avant et apres la coupe en quatre : memes volumes, a la meme place, chacun dans un seul module ; et TBM960_POSTE inchange.
    python compare_collisions.py <projet de l'ancienne version> <projet de la copie> <dossier des modeles temoins>"""
import sys, os, re, hashlib, glob
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "avion", "src"))
import numpy as np, decoupe as DC
from gltf_np import Modele
VIEUX, NEUF, TEMOIN = sys.argv[1:4]; faute = 0


def volumes(p, m, q):
    f = next((x for x in (os.path.join(p, d, "%s_LOD%d.gltf" % (m, q)) for d in ("model_jeu", "model")) if os.path.exists(x)), None); g = Modele(f); W = g.mondes(); R = {}
    for i, n in enumerate(g.N):
        if "mesh" not in n: continue
        for k, x in enumerate(g.j["meshes"][n["mesh"]]["primitives"]):
            mt = g.j["materials"][x["material"]] if "material" in x else {}
            if "COLLISION" not in mt.get("name", "") and "COL_" not in n["name"]: continue
            P = g.lit(x["attributes"]["POSITION"]).astype(float); P = (W[i] @ np.c_[P, np.ones(len(P))].T).T[:, :3]; R[n["name"], k] = (P.min(0), P.max(0), len(P), mt.get("name"))
    return R


for q in (0, 1, 4):
    a = volumes(VIEUX, "TBM960_FUSELAGE", q); L = {m: volumes(NEUF, m, q) for m in DC.MODELES}; b = {}
    for m, r in L.items():
        for k, v in r.items(): b.setdefault(k, []).append((m, v))
    boites = lambda D: sorted(tuple(np.round(np.r_[v[0], v[1]], 3)) for v in D); A, B = boites(a.values()), boites(v for l in b.values() for _, v in l); print("niveau %d : %d volumes avant, %d apres (%s)" % (q, len(a), len(B), ", ".join("%s %d" % (m[7:], len(r)) for m, r in L.items())))
    na, nb = {k[0] for k in a}, {k[0] for k in b}; print("   noms perdus :", sorted(na - nb) or "aucun", "; nouveaux :", sorted(nb - na) or "aucun", "; dans deux modules :", [k for k, l in b.items() if len(l) > 1] or "aucun")
    d = [max(np.abs(v[0] - a[k][0]).max(), np.abs(v[1] - a[k][1]).max()) for k, l in b.items() if k in a for _, v in l]; print("   ecart de boite entre volumes de meme nom : %.2f mm au plus sur %d" % (1000 * max(d, default=0), len(d))); loin = [(k[0], round(1000 * max(np.abs(v[0] - a[k][0]).max(), np.abs(v[1] - a[k][1]).max()), 1)) for k, l in b.items() if k in a for _, v in l]; print("   ", sorted(loin, key=lambda x: -x[1])[:8])
h = lambda f: hashlib.md5(open(f, "rb").read()).hexdigest(); P = sorted(os.path.basename(f) for f in glob.glob(os.path.join(TEMOIN, "TBM960_POSTE*"))); memes = [f for f in P if h(os.path.join(TEMOIN, f)) == h(os.path.join(NEUF, "model", f))]; print("TBM960_POSTE : %d fichiers sur %d identiques octet pour octet aux temoins" % (len(memes), len(P)), "" if len(memes) == len(P) else sorted(set(P) - set(memes)))
