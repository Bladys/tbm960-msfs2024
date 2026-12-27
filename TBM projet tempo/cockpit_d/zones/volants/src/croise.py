# -*- coding: utf-8 -*-
"""Collisions aux butees, meme combinees, avec les formes basses des zones voisines. Ecrit sortie/collisions_voisins.json"""
import sys, os, json, math; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"; sys.path[:0] = [S + "socle", S + "zones/volants/src"]
from atelier import *
import repere as R, controle
from cotes import *
from mathutils.bvhtree import BVHTree
vide(); Vd = S + "zones/volants/"; f0 = os.environ.get("CROISE") or Vd + "sortie/volants_bas.blend"
def charge(f):
    av = set(bpy.data.objects)
    with bpy.data.libraries.load(f, link=False) as (src, dst): dst.collections = ["BAS"]
    for c in dst.collections: bpy.context.scene.collection.children.link(c)
    return [o for o in bpy.data.objects if o not in av and o.type == "MESH"]
def H(o):
    v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); W = np.array(o.matrix_world); v = R.blender_vers_h(v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]) * 25.4; o.data.calc_loop_triangles(); t = np.zeros(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("vertices", t); return v, t.reshape(-1, 3)
mes = charge(f0); bpy.context.view_layer.update(); M = {o.name: H(o) for o in mes}; por = {o.name: o.get("attache") for o in mes}; arbre = lambda v, t: BVHTree.FromPolygons(v.tolist(), t.tolist(), epsilon=0.)
vois = {}
for z in ("planche_cotes", "planche_centre", "console", "coque", "sieges"):
    f = S + "zones/%s/sortie/%s_bas.blend" % (z, z)
    if os.path.exists(f):
        for o in charge(f): bpy.context.view_layer.update(); v, t = H(o); vois[z + "/" + o.name] = (v, t, arbre(v, t), v.min(0), v.max(0))
for k in [k for k in vois if k.startswith("sieges/") and "FIXE" not in k and "RAIL" not in k]:                    # siege tout en avant et tout en haut (75 et 25 mm, d'apres sieges/sortie/mouvements.json)
    v, t = vois[k][0] + [0, 25., 75.], vois[k][1]; vois[k.replace("sieges/", "siege avance/")] = (v, t, arbre(v, t), v.min(0), v.max(0))
print("voisins", len(vois))
rot = lambda a, d: (lambda K, t: np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K)(np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]), math.radians(d))
def teste(nom, v, t, pose, sauf=(), L=None):
    b = arbre(v, t); mn, mx = v.min(0), v.max(0)
    for k, (vv, tt, bb, a, c) in vois.items():
        if (mn > c).any() or (mx < a).any() or any(s in k for s in sauf): continue
        q = b.overlap(bb)
        if q: P = np.array([v[t[i]].mean(0) for i, _ in q[:400]]); L.append(dict(piece=nom, pose=pose, avec=k, croisements=len(q), centre=(P.mean(0) / 25.4).round(2).tolist()))
    return b
L = []; jeu = {}
for k, col, vol in ((1, "VOL_001_COLONNE", "VOL_001"), (-1, "VOL_012_COLONNE", "VOL_012")):
    groupe = [n for n, p in por.items() if p == vol] + [vol]; o = np.array([k * XV, YV, AV]) * 25.4
    for d in (-TIRE, -90, -45, 0, 18, POUSSE):
        teste(col, M[col][0] + AXE * d, M[col][1], "avance %d" % d, ("PLQ_VOLANT",), L)
        for r in (-75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75):
            Q = rot(AXE, r); v = np.vstack([(M[n][0] - o) @ Q.T + o + AXE * d for n in groupe]); off = np.cumsum([0] + [len(M[n][0]) for n in groupe]); t = np.vstack([M[n][1] + q for n, q in zip(groupe, off)]); teste(vol, v, t, "avance %d roulis %d" % (d, r), (), L)
B = {n: arbre(*M[n]) for n in M if n.endswith("_FIXE")}
for a, b, x in (("PAL_001", "PAL_002", PX + PDX), ("PAL_003", "PAL_004", PX - PDX), ("PAL_006", "PAL_007", -PX + PDX), ("PAL_008", "PAL_009", -PX - PDX)):
    p = np.array([x, *PIVOT]) * 25.4; q = np.array([x, PY, PA]) * 25.4
    for d in (-16, -8, 0, 8, 16):
        Q = rot(np.array([-1., 0, 0]), d); va = (M[a][0] - p) @ Q.T + p; ba = teste(a, va, M[a][1], "pendule %d" % d, (), L)
        for f in (0, 15):
            Z = rot(np.array([1., 0, 0]), f); vb = ((M[b][0] - q) @ Z.T + q - p) @ Q.T + p; bb = teste(b, vb, M[b][1], "pendule %d frein %d" % (d, f), (), L); x_ = ba.overlap(bb); x_ and L.append(dict(piece=a, pose="pendule %d frein %d" % (d, f), avec=b, croisements=len(x_)))
            for n, bf in B.items(): y = bb.overlap(bf); y and L.append(dict(piece=b, pose="pendule %d frein %d" % (d, f), avec=n, croisements=len(y)))
        for n, bf in B.items(): y = ba.overlap(bf); y and L.append(dict(piece=a, pose="pendule %d" % d, avec=n, croisements=len(y)))
cr = json.load(open(Vd + "travail/creux.json"))                                  # poignees de reglage, dans les creux de la coque
for k, n in ((1, "PAL_005"), (-1, "PAL_010")):
    p = np.array(cr[str(k)]["point"]) * 25.4; ax = np.array(cr[str(k)]["axe"], float) * k
    teste(n + "_FIXE", *M[n + "_FIXE"], "fixe", (), L)
    for d in (0, 10, 20): teste(n, (M[n][0] - p) @ rot(ax, d).T + p, M[n][1], "poignee %d" % d, (), L)
for n in ("PAL_001_FIXE", "PAL_006_FIXE", "VOL_001_FIXE", "VOL_012_FIXE"): teste(n, *M[n], "fixe", (), L)
T_ = []; teste("temoin", M["VOL_001"][0] + AXE * 90, M["VOL_001"][1], "volant pousse de 90 mm, faux expres", (), T_); teste("temoin", M["PAL_002"][0] + [0, 0, -150.], M["PAL_002"][1], "pedale reculee de 150 mm, faux expres", (), T_); teste("temoin", M["PAL_002"][0] + [170., 0, 0], M["PAL_002"][1], "pedale ecartee de 170 mm, faux expres", (), T_)
print("temoin (deplacements faux expres, le controle doit les voir) :", [(e["pose"], e["avec"], e["croisements"]) for e in T_] or "RIEN VU, CONTROLE FAUX")
R_ = {}
for e in L: R_.setdefault((e["piece"], e["avec"]), []).append((e["pose"], e["croisements"], e.get("centre")))
print("croisements :", len(L), "paires :", len(R_)); [print("  ", k, len(v), "poses ;", v[:3], "...", v[-1]) for k, v in sorted(R_.items())]; ecrit_json(Vd + "sortie/collisions_voisins.json", L)
