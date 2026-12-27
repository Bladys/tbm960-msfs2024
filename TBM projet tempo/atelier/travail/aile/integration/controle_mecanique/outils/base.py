# -*- coding: utf-8 -*-
"""Base de mes contrôles : lit l'ensemble une fois, rend les pièces (repère H, pouces) et leur pose dans un état quelconque."""
import sys, os
sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA, file_attente
import bpy, numpy as np, mouvement as K, cotes_aile as G
from mathutils import Vector
from mathutils.bvhtree import BVHTree
IN = .0254
MIENS = ("jambe", "roue_princ", "puits", "gauchissement", "saumon")


def lit(fichier, cote="g", etiquettes=False, avion=None):
    P = []
    if avion:
        bpy.ops.wm.open_mainfile(filepath=avion)
        for o in bpy.data.objects:
            if o.type == "MESH" and len(o.data.polygons): P.append(_piece(o, True))
    bpy.ops.wm.open_mainfile(filepath=fichier)
    for o in bpy.data.objects:
        if o.type != "MESH" or "os" not in o or o.get("cote", "") not in ("", cote): continue
        if o.name.startswith("ETIQUETTE_") and not etiquettes: continue
        p = _piece(o, False)
        if len(p["tri"]): P.append(p)
    return P


def _piece(o, avion):
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    me.calc_loop_triangles(); n = len(me.loop_triangles); t = np.zeros(n * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); mi = np.zeros(n, int); me.loop_triangles.foreach_get("material_index", mi)
    if np.linalg.det(B[:3, :3]) < 0: t = t[:, ::-1]
    return dict(nom=("(avion) " if avion else "") + o.name, os="(avion)" if avion else (o["os"] if o["os"] in K.GROUPES or o["os"] in K.CHAINES else FA.RACINE), mod="(avion)" if avion else o.get("module", ""), c0=c, tri=t, mat=mi, fin=[(s.material.name if s.material else "") for s in o.material_slots], cote=o.get("cote", ""), ouvert=int(o.get("ouvert", 0)), creux=int(o.get("creux", 0)), atlas=o.get("atlas", ""), libelle=o.get("libelle", ""), sur=o.get("decor", ""))


def pose(P, **et):
    e = {**FA.CLES, **et}; M = K.etat(**e)
    for p in P:
        if p["os"] == "(avion)": p["c"] = p["c0"]
        elif p["os"] in K.CHAINES: p["c"] = K.deforme(p["os"], e[K.CHAINES[p["os"]]["cle"]], p["c0"], M)
        else: m = np.asarray(M.get(p["os"], np.eye(4))); p["c"] = p["c0"] @ m[:3, :3].T + m[:3, 3]
        p["bvh"] = None
    return M


def arbre(p):
    if p.get("bvh") is None: p["bvh"] = BVHTree.FromPolygons(p["c"].tolist(), p["tri"].tolist())
    return p["bvh"]


def reunit(P):
    """un seul arbre pour une liste de pièces ; rend (arbre, indice de pièce par triangle, sommets, triangles)"""
    V = np.concatenate([p["c"] for p in P]); k = np.r_[0, np.cumsum([len(p["c"]) for p in P])]; T = np.concatenate([p["tri"] + k[i] for i, p in enumerate(P)]); I = np.concatenate([np.full(len(p["tri"]), i) for i, p in enumerate(P)]); L = np.concatenate([np.arange(len(p["tri"])) for p in P])
    return BVHTree.FromPolygons(V.tolist(), T.tolist()), I, L, V, T


def normales(c, t):
    n = np.cross(c[t[:, 1]] - c[t[:, 0]], c[t[:, 2]] - c[t[:, 0]]); l = np.linalg.norm(n, axis=1); return n / np.maximum(l, 1e-15)[:, None], l / 2


def coques(t, n):
    """numéro de coque (composante connexe par sommets) de chaque triangle"""
    par = np.arange(n)
    def r(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b, c in t:
        x, y, z = r(a), r(b), r(c); par[y] = x; par[r(z)] = x
    return np.array([r(i) for i in t[:, 0]])
