# -*- coding: utf-8 -*-
"""Essai a sec : construit toute la zone sans Blender (bpy remplace), compte les triangles, verifie le sens des faces et range les pieces dans travail/sec.npz"""
import sys, types, time; from unittest.mock import MagicMock
import numpy as np
for m in ("bpy", "bmesh"): sys.modules[m] = MagicMock()
mu = types.ModuleType("mathutils"); mu.Vector = lambda v: np.array(v, float); mu.Matrix = MagicMock(); mg = types.ModuleType("mathutils.geometry"); mg.tessellate_polygon = lambda L: [(0, i, i + 1) for i in range(1, sum(len(l) for l in L) - 1)]; mu.geometry = mg; sys.modules["mathutils"], sys.modules["mathutils.geometry"] = mu, mg
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src"); sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
class O(dict):
    def __init__(s, nom, V, F, M, ou, m): s.name, s.V, s.F, s.M, s.ou, s.m = nom, V, F, M, ou, m; s.data = s; s.users_collection = [1]; s.matrix_world = np.array(M)
    def select_set(s, *_): pass
    def set_sharp_from_angle(s, **k): pass
REG = {}
def objet(piece, nom, M=None, ou="BAS", angle=None, recalcul=False, pivot=None): o = O(nom, piece.v, piece.f, M, ou, piece.m); REG[ou, nom] = o; return o
import atelier; atelier.objet = objet
import construit as C, pieces as P
nul = lambda *a, **k: None
def dense(nom, morceaux, M, ou="HAUT"): V = np.vstack([v for v, _, _ in morceaux]); d = np.cumsum([0] + [len(v) for v, _, _ in morceaux]); F = np.vstack([f + q for (_, f, _), q in zip(morceaux, d)]); o = O(nom, V, F, M, ou, None); REG[ou, nom] = o; return o
def peau_objet(nom, M): V, F, fins, ilot, fente = C.peau(); o = O(nom, V, F, M, "BAS", fins); REG["BAS", nom] = o; return o
C.objet, C.dense, C.peau_objet, C.ponderees, C.decoupe, C.biseaute, C.soude = objet, dense, peau_objet, nul, nul, nul, nul; P.attache = nul
def instance(o, nom, M, ou=None): n = O(nom, o.V, o.F, M, o.ou, o.m); REG[o.ou, nom] = n; return n
C.instance = instance
nt = lambda F: sum(len(f) - 2 for f in F) if not isinstance(F, np.ndarray) else 2 * len(F)
if __name__ == "__main__":
    t0 = time.time(); C.volants(); print("volants", round(time.time() - t0, 1)); import pedales; pedales.objet, pedales.ponderees, pedales.biseaute, pedales.instance, pedales.ecrit_json = objet, nul, nul, instance, nul; pedales.palonniers(C); print("palonniers", round(time.time() - t0, 1))
    for ou in ("BAS", "HAUT"):
        T = {n: nt(o.F) for (q, n), o in REG.items() if q == ou}; print(ou, sum(T.values()), T)
    import pickle; pickle.dump({k: (np.asarray(o.V), [list(map(int, f)) for f in o.F] if k[0] == "BAS" else np.asarray(o.F) if isinstance(o.F, np.ndarray) else [list(map(int, f)) for f in o.F], np.asarray(o.M), o.m) for k, o in REG.items()}, open(C.Vd + "travail/sec.pkl", "wb"))
