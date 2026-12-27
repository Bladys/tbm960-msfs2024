# -*- coding: utf-8 -*-
"""voisins.py (Blender) : les sieges dans toutes leurs positions contre les pieces deja deposees par les autres zones (et le volant en butee arriere). Ecrit travail/voisins.json et une ligne par croisement."""
import sys, os, json, itertools
sys.dont_write_bytecode = True; SOC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"; sys.path.insert(0, SOC); Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/"
import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from atelier import *
import assemble as AS, controle as CT, repere as R
bas = CT._tableaux

def mouv(z): f = Z + z + "/sortie/mouvements.json"; return json.load(open(f, encoding="utf8")) if os.path.exists(f) else []

vide(); autres = [z for z in ("console", "volants", "planche_cotes", "planche_centre", "coque", "plafond") if AS.fichier(z)]; S, d = AS.reunit(["sieges"] + autres); M = {}
for m in mouv("sieges"): M.setdefault(m["noeud"], []).append(m)
mien = {o.name: o for o in S["sieges"] if "GRAV" not in o.name}; G = {n: bas(o) for n, o in mien.items()}; P = {n: o.get("attache") for n, o in mien.items()}

def mat(n, val):
    X = Matrix.Identity(4); k = n
    while k:
        for m in M.get(k, []):
            if k in val: X = CT.deplacement(m, val[k]) @ X
        k = P.get(k)
    return X

def arbre(noms, val):
    V, T, qui, k = [], [], [], 0
    for n in noms: v, t = G[n]; X = np.array(mat(n, val)); V.append(v @ X[:3, :3].T + X[:3, 3]); T.append(t + k); qui += [n] * len(t); k += len(v)
    V = np.vstack(V); return BVHTree.FromPolygons(V.tolist(), np.vstack(T).tolist(), all_triangles=True), V, np.vstack(T), qui

def autre(o, m=None, x=0): v, t = bas(o); X = np.array(CT.deplacement(m, x)) if m else np.eye(4); v = v @ X[:3, :3].T + X[:3, 3]; return BVHTree.FromPolygons(v.tolist(), t.tolist(), all_triangles=True), v.min(0), v.max(0)

FIX = [(z, o.name, "", *autre(o)) for z in autres for o in S[z] if "GRAV" not in o.name and "LUM_" not in o.name]
A_ = {}
for z in autres:
    for o in S[z]:
        if "GRAV" in o.name or "LUM_" in o.name: continue
        v, t = bas(o); A_[z + "|" + o.name + "|v"] = np.asarray(v, np.float32); A_[z + "|" + o.name + "|t"] = np.asarray(t, np.int32)
np.savez(Z + "sieges/travail/voisins_mailles.npz", **A_); print("mailles des voisins gardees", len(A_) // 2, flush=True)
if "volants" in autres:
    T_ = CT.portes(S["volants"]); N_ = {o.name: o for o in S["volants"]}
    for m in mouv("volants"):
        if m["genre"] == "translation" and m["noeud"] in N_:
            for q, x in m["positions"].items():
                if abs(x) > 1:
                    for g in T_[m["noeud"]]:
                        if "GRAV" not in g: FIX.append(("volants", g, m["noeud"] + "=" + q, *autre(N_[g], m, x)))
print(len(FIX), "pieces voisines"); R_ = {}
for c, a in (("01", 1), ("02", -1)):
    noms = [n for n in mien if ("_%s" % c) in n and not n.startswith(("SIE_016", "SIE_017", "SIE_018", "SIE_019", "SIE_020", "SIE_021", "SIE_022", "SIE_023"))]; s5 = "SIE_005_" + c; po = lambda n: sorted(set(M[n][0]["positions"].values()) | {0}) if n in M else [0]
    for av, ha, do, br in itertools.product(po(s5), po(s5 + "_ASSISE"), po(s5 + "_DOSSIER"), po("SIE_006_" + c)):
        val = {s5: av, s5 + "_ASSISE": ha, s5 + "_DOSSIER": do, "SIE_013_%s_HARNAIS" % c: do * .9, "SIE_006_" + c: br}; t, V, T, qui = arbre(noms, val); lo, hi = V.min(0), V.max(0)
        for z, n, etat, u, l, h in FIX:
            if (l > hi).any() or (h < lo).any(): continue
            p = t.overlap(u)
            if p: q = [i for i, _ in p]; ce = R.blender_vers_h(V[T[q]].mean((0, 1))) if hasattr(R, "blender_vers_h") else V[T[q]].mean((0, 1)); k = "%s / %s %s %s" % (sorted({qui[i] for i in q}), z, n, etat); e = R_.setdefault(k, dict(n=0, cas=[], ou=np.round(ce, 2).tolist())); e["n"] = max(e["n"], len(p)); e["cas"].append([av, ha, do, br])
for k, e in sorted(R_.items(), key=lambda x: -x[1]["n"]): print("%4d  %s  ou %s  %d cas, par ex. %s" % (e["n"], k, e["ou"], len(e["cas"]), e["cas"][:3]))
print("croisements avec les voisins :", len(R_)); json.dump(R_, open(Z + "sieges/travail/voisins.json", "w"), indent=0)
