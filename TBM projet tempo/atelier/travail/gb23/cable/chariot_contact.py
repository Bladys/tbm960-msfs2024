# -*- coding: utf-8 -*-
"""Croisements triangle contre triangle, pas fin, entre ce qui bouge dans le module cable (FICHE, LOQUET_FICHE, ROULEAU, CABLE) et tout le reste du chariot. blender --background --python chariot_contact.py -- fichier.blend [v0 v1 n]"""
import sys, os
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); v0, v1, n = (float(A[1]), float(A[2]), int(A[3])) if len(A) > 3 else (0, 1, 41)
def pts(o): c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; return c[:, [0, 2, 1]] * [1, 1, -1] / .0254
OB = [(o.name, o["os"], pts(o), [tuple(p.vertices) for p in o.data.polygons]) for o in bpy.data.objects if o.type == "MESH" and o.get("os") and not o.name.startswith("ETIQ") and len(o.data.polygons)]; MOB = ("FICHE", "LOQUET_FICHE", "ROULEAU", "CABLE"); print(len(OB), "objets ;", sum(x[1] in MOB for x in OB), "mobiles")
VOULU = {frozenset(p) for p in (("CAB_CABLE_28V", "CAB_PASSE_MANCHON"), ("CAB_CABLE_28V", "CAB_ROULEAU_FOND"), ("CAB_CABLE_28V", "CAB_FICHE_BAGUES"), ("CAB_CABLE_28V", "CAB_FICHE_MANCHON"), ("CAB_CABLE_28V", "CAB_PASSE_CABLE"), ("CAB_ROULEAU_FOND", "CAB_ROULEAU_HAUT"))}
FIX = [(m, g, P, F, BVHTree.FromPolygons(P.tolist(), F), P.min(0), P.max(0)) for m, g, P, F in OB if g not in MOB and g not in K.CHAINES]; R = {}
for v in np.linspace(v0, v1, n):
    M = K.etat(cable=float(v)); Q = []
    for m, g, P, F in OB:
        if g not in MOB: continue
        q = K.deforme(g, float(v), P) if g in K.CHAINES else P @ np.asarray(M[g])[:3, :3].T + np.asarray(M[g])[:3, 3]; Q.append((m, g, q, F, BVHTree.FromPolygons(q.tolist(), F), q.min(0), q.max(0)))
    for i, a in enumerate(Q):
        for b in FIX + Q[i + 1:]:
            if (a[1] == b[1] and a[1] != "CABLE") or a[0] == b[0] or frozenset((a[0], b[0])) in VOULU or (a[6] < b[5]).any() or (b[6] < a[5]).any(): continue
            k = a[4].overlap(b[4])
            if k: c = np.array([a[2][list(F_)].mean(0) for F_ in (a[3][p] for p, _ in k)]); R.setdefault((a[0], b[0]), []).append((len(k), round(float(v), 3), np.round(c.mean(0) * 25.4).astype(int).tolist()))
for k, L in sorted(R.items(), key=lambda t: -max(t[1])[0]): print("CROISE", *k, "| %d etats sur %d, cable %.3f a %.3f | pire %s" % (len(L), n, min(x[1] for x in L), max(x[1] for x in L), max(L)))
print("RESULTAT", len(R), "paires")
