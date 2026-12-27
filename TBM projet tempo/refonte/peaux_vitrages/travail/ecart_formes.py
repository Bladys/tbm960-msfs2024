# -*- coding: utf-8 -*-
"""bl ecart_formes.py <fus1.blend neuf> <fuselage ancien.blend> : distance (mm) de la surface neuve a l'ancienne et de l'ancienne a la neuve, piece par piece (peaux, karmans, verres) ; montre que la forme n'a pas bouge."""
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; base = lambda n: n.split(".")[0].replace("_MESH", "")
FAM = dict(peaux=("PEAU_AV_", "PEAU_MI_", "PEAU_AR_", "PEAU_PANNEAU"), karmans=("KARMAN_CARENAGE_AV", "KARMAN_CARENAGE_AR", "KARMAN_CARENAGE_DESSOUS", "KARMAN_COIN_CARENAGE", "KARMAN_CARENAGE_DESS"), verres=("VITRE_PB_G", "VITRE_PB_D", "VITRE_DROITE", "VITRE_PILOTE", "VITRE_HUBLOT_AV", "VITRE_HUBLOT_AR", "VITRE_HUBLOT_F3", "VITRE_HUBLOT_R2", "VITRE_HUBLOT_1"))
def lit(f):
    bpy.ops.wm.open_mainfile(filepath=f, load_ui=False); bpy.context.view_layer.update(); D = {k: [] for k in FAM}
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.get("module") not in ("peau", "karman", "vitrage") or not o.data.polygons: continue
        n = base(o.name); k = next((k for k, P in FAM.items() if n.startswith(P) and not any(x in n for x in ("NERVURE", "RAIDISSEUR", "VIS", "JOINT", "CADRE", "FERRURE"))), None)
        if not k: continue
        M = np.array(o.matrix_world); V = np.array([v.co[:] for v in o.data.vertices]) @ M[:3, :3].T + M[:3, 3]; D[k].append((n, V / IN, [tuple(p.vertices) for p in o.data.polygons]))
    return D
N, V = lit(A[0]), lit(A[1])
def arbre(L):
    P, F, n = [], [], 0
    for _, v, f in L: P.append(v); F += [tuple(k + n for k in t) for t in f]; n += len(v)
    return BVHTree.FromPolygons(np.concatenate(P).tolist(), F)
H = lambda p: "x %.1f y %.1f a %.1f" % (p[0], p[2], -p[1])
for sens, X, Y in (("neuf vers ancien", N, V), ("ancien vers neuf", V, N)):
    for k in FAM:
        if not X[k] or not Y[k]: print(sens, k, "vide", [n for n, *_ in X[k]], [n for n, *_ in Y[k]]); continue
        t = arbre(Y[k])
        for n, v, f in X[k]:
            c = np.array([v[list(q)].mean(0) for q in f]); a = np.array([np.linalg.norm(np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])) for q in f]) + 1e-9; d = np.array([t.find_nearest(Vector(p))[3] for p in c]) * 25.4; o = np.argsort(d); w = np.cumsum(a[o]) / a.sum(); q = lambda x: d[o][np.searchsorted(w, x)] ; i = int(d.argmax())
            print("%-17s %-26s %5d faces | mm moyen %.2f p95 %.2f max %.2f en %s" % (sens, n, len(f), (d * a).sum() / a.sum(), q(.95), d[i], H(c[i])), flush=True)
