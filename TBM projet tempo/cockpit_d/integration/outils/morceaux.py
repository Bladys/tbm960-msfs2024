# -*- coding: utf-8 -*-
"""Morceaux d'un seul tenant d'une piece du fuselage, en pouces (repere H). Sert a choisir ce qui part de la cabine simple."""
import os, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI + "/../../socle"]
sys.path.insert(0, ICI); import gltf_ecrit, lieux
MODELES = lieux.AVION + "/model/"


def positions(d):
    """decalage de chaque noeud (translations seules ; un noeud qui tourne est refuse par l'appelant)"""
    j = d.j; par = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}; R = {}
    for i, n in enumerate(j["nodes"]):
        t = np.zeros(3); q = i
        while q is not None: t += np.array(j["nodes"][q].get("translation", (0, 0, 0)), float); q = par.get(q)
        R[n["name"]] = t / .0254
    return R


def groupes(P, I, tol=.001):
    """numero de morceau de chaque triangle : sommets soudes a tol pouce"""
    _, inv = np.unique(np.round(P / tol).astype(np.int64), axis=0, return_inverse=True); W = inv.ravel()[I]; m = W.max() + 1; e = np.vstack([W[:, [0, 1]], W[:, [1, 2]]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(m, m)), directed=False); return l[W[:, 0]]


def piece(f, noeud, matiere=None):
    d = gltf_ecrit.Doc(f if "/" in f else MODELES + f); j = d.j; n = next(n for n in j["nodes"] if n["name"] == noeud); t = positions(d)[noeud]; X, T, o = [], [], 0
    for p in j["meshes"][n["mesh"]]["primitives"]:
        if matiere and j["materials"][p["material"]]["name"] != matiere: continue
        P = np.asarray(d.D[p["attributes"]["POSITION"]], float) / .0254 + t; X.append(P); T.append(np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(int) + o); o += len(P)
    return np.vstack(X), np.vstack(T)
