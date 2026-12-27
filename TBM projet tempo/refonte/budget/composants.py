# -*- coding: utf-8 -*-
"""Morceaux separes (soudes par position) de la grande piece fixe du fuselage et du capot : ou partent les triangles ?"""
import json, glob, sys, collections, numpy as np, os
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit/attachments/Rays/"
D = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; K = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def lit(m):
    f = glob.glob(S + "TBM960_%s/model/*_LOD0.gltf" % m)[0]; j = json.load(open(f, encoding="utf-8")); b = open(os.path.join(os.path.dirname(f), j["buffers"][0]["uri"]), "rb").read()
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = np.dtype(D[a["componentType"]]); n = K[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); p = v.get("byteStride", 0) or t.itemsize * n
        return np.lib.stride_tricks.as_strided(np.frombuffer(b, t, offset=o, count=(p // t.itemsize) * (a["count"] - 1) + n), (a["count"], n), (p, t.itemsize)).copy()
    return j, acc
def morceaux(m, noeud):
    j, acc = lit(m); mat = [x["name"].replace("TBM960_", "") for x in j["materials"]]; n = next(x for x in j["nodes"] if x["name"] == noeud); R = {}
    for p in j["meshes"][n["mesh"]]["primitives"]:
        P = acc(p["attributes"]["POSITION"]).astype(float); I = acc(p["indices"]).ravel().astype(int).reshape(-1, 3); R.setdefault(mat[p["material"]], []).append(P[I])
    for k, L in R.items():
        Tt = np.concatenate(L); u, inv = np.unique(np.round(Tt.reshape(-1, 3) / 5e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1, 3); e = np.concatenate([inv[:, [0, 1]], inv[:, [1, 2]]]); nc, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u),) * 2), directed=False)
        lt = lab[inv[:, 0]]; c = np.bincount(lt, minlength=nc); aire = np.bincount(lt, weights=.5 * np.linalg.norm(np.cross(Tt[:, 1] - Tt[:, 0], Tt[:, 2] - Tt[:, 0]), axis=1), minlength=nc); o = np.argsort(-c)
        mi, ma = [np.array([g(Tt[lt == q].reshape(-1, 3), 0) for q in o[:14]]) for g in (np.min, np.max)]
        g = collections.OrderedDict((lab_, int(c[(c >= a) & (c < b_)].sum())) for lab_, a, b_ in (("<=50 t", 0, 51), ("51-200", 51, 201), ("201-1000", 201, 1001), ("1001-5000", 1001, 5001), (">5000", 5001, 10 ** 9)))
        print("== %s %s %s : %d triangles, %d morceaux, sommets soudes %d, repartition %s, nb %s" % (m, noeud, k, len(Tt), nc, len(u), dict(g), [int(((c >= a) & (c < b_)).sum()) for a, b_ in ((0, 51), (51, 201), (201, 1001), (1001, 5001), (5001, 10 ** 9))]))
        for i, q in enumerate(o[:14]): print("     %6d t %7.3f m2  taille %s centre %s" % (c[q], aire[q], np.round(ma[i] - mi[i], 2), np.round((ma[i] + mi[i]) / 2, 2)))
for a in sys.argv[1:]: morceaux(*a.split(":"))
