# -*- coding: utf-8 -*-
"""Controle des portes du capot, sur moteur0.blend (brut) ou moteur1.blend. Ne modifie rien.
blender -b --python controle_portes.py -- <fichier.blend> <dossier src> [mouvement=1] [pas=6]

1. Portes fermees : aucune piece interieure (faces internes, charnieres, tirants, ferrures, cadre, joints, poutre) ne depasse de la peau exterieure.
   Pour chaque sommet et chaque centre de face : point le plus proche sur la peau (faces « capot_ext »), signe de l'ecart le long de la normale sortante.
2. mouvement=1 : porte de 0 a son ouverture (tirant replie), puis tirant (rotation et course ensemble) : triangles qui se croisent entre la porte ou le tirant et les pieces fixes."""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; F, SRC = A[0], A[1]; O = dict(a.split("=") for a in A[2:]); IN = .0254
bpy.ops.wm.open_mainfile(filepath=F); SC = bpy.context.scene; B = bpy.data.objects
P_ = json.loads(SC["portes"])
DEDANS = {c: ["PORTE_%s_INT" % c, "TIRANT_" + c, "TIGE_" + c, "FERRURE_TIRANT_" + c] for c in "GD"}
FIXES = ["CADRE_PORTES", "JOINT_ROUGE", "POUTRE_CENTRALE", "CROCHET_TIRANT_G", "CROCHET_TIRANT_D"]


def maille(o, garde=None):
    """Sommets (pouces, repere Blender) et triangles ; garde : nom de matiere."""
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); V = np.empty(n * 3, np.float64); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); m = np.array(o.matrix_world); V = (V @ m[:3, :3].T + m[:3, 3]) / IN
    T = np.array([t.vertices for t in me.loop_triangles], int).reshape(-1, 3); M = np.array([t.material_index for t in me.loop_triangles], int)
    if garde is not None:
        k = {i for i, x in enumerate(me.materials) if x and x.name.split(".")[0] in garde}; T = T[np.isin(M, list(k))]
    return V, T


def arbre(V, T): return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in T], epsilon=0.0)


# ------------------------------------------------------------------ 1. rien ne depasse de la peau
PEAU = [n for n in ("PORTE_G", "PORTE_D", "BANDE_CENTRALE", "CAPOT_AV_SUP", "CAPOT_AV_INF", "CAPOT_INF", "VIROLE_AR") if n in B]
Vs, Ts, k = [], [], 0
for n in PEAU:
    V, T = maille(B[n], ("capot_ext",)); Vs.append(V); Ts.append(T + k); k += len(V)
V, T = np.vstack(Vs), np.vstack(Ts); axe = np.stack([np.zeros(len(T)), V[T].mean(1)[:, 1], np.full(len(T), -2.0)], 1); c = V[T].mean(1); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); L = np.linalg.norm(N, axis=1); ok = L > 1e-9; T, N, c, axe = T[ok], N[ok] / L[ok][:, None], c[ok], axe[ok]
dehors = ((c - axe) * N).sum(1) > .5 * np.linalg.norm(c - axe, axis=1); T, N = T[dehors], N[dehors]      # le dehors seulement : ni la face interne, ni les chants (leur normale est couchee)
bv = arbre(V, T); bilan = []
for nom in [n for c_ in "GD" for n in DEDANS[c_]] + FIXES:
    if nom not in B: continue
    v, t = maille(B[nom]); Q = np.vstack([v[np.unique(t)], v[t].mean(1)]); pire = []
    for q in Q:
        p, nn, i, d = bv.find_nearest(Vector(q))
        if p is None or d > 1.0: continue
        s = float((Vector(q) - p) @ Vector(N[i]))
        lat = math.sqrt(max(0.0, d * d - s * s))
        if s > .004 and lat < .02: pire.append((s, q))      # au-dessus de la peau, et non a cote (dans une fente)
    pire.sort(key=lambda a: -a[0]); bilan.append((nom, len(pire))); print("DEPASSE %-20s %4d points%s" % (nom, len(pire), "".join("  %.3f in en (x %.2f, y %.2f, s %.2f)" % (s, q[0], q[2], q[1] - 3.85) for s, q in pire[:4])))
print("BILAN peau : %s" % ("rien ne depasse" if not sum(n for _, n in bilan) else "A CORRIGER"))

# ------------------------------------------------------------------ 2. mouvement
if O.get("mouvement") == "1":
    pas = float(O.get("pas", 6)); VERS = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))                       # repere des sources (x, y, a) -> Blender (x, -a, y)
    fixes = {}
    for o in B:
        if o.type != "MESH" or not len(o.data.polygons): continue
        if o.name.startswith(("PORTE_", "VIS_PORTE_", "TIRANT_", "TIGE_", "FERRURE_TIRANT_")): continue
        v, t = maille(o)
        if len(t): fixes[o.name] = (v, t, v.min(0), v.max(0), arbre(v, t))

    def R(axe_, ang, p):
        p = np.array(p, float); m = np.array(Matrix.Rotation(math.radians(ang), 3, Vector(axe_))); return lambda X: (X - p) @ m.T + p
    b = lambda q: np.array(VERS @ Vector(q))
    for cle, c_, sg in (("1", "G", 1), ("-1", "D", -1)):
        if O.get("cote") and O["cote"] != c_: continue
        d = P_[cle]; pt, ax = b(d["point"]), b(d["axe"]); t_ = d["tirant"]; piv, axt, dr = b(t_["pivot"]), b(t_["axe"]), b(t_["direction"]); ouv = d["angle"]
        corps = {n: maille(B[n]) for n in ["PORTE_" + c_, "PORTE_%s_INT" % c_, "VIS_PORTE_" + c_, "FERRURE_TIRANT_" + c_, "TIRANT_" + c_, "TIGE_" + c_] if n in B}; vus = {}

        def pose(n, f, g):
            """f : fraction d'ouverture de la porte ; g : fraction du deploiement du tirant."""
            X = corps[n][0]
            if n.startswith("TIGE_"): X = X + dr * t_["course"] * g
            if n.startswith(("TIRANT_", "TIGE_")): X = R(axt, t_["angle"] * g, piv)(X)
            return R(ax, -sg * ouv * f, pt)(X)
        etapes = [(k / math.ceil(ouv / pas), 0.0) for k in range(math.ceil(ouv / pas) + 1)] + [(1.0, k / 12) for k in range(1, 13)]
        for f, g in etapes:
            arb = {}
            for n in corps:
                if g > 0 and not n.startswith(("TIRANT_", "TIGE_")): continue
                X = pose(n, f, g); T = corps[n][1]; lo, hi = X.min(0), X.max(0); a = arbre(X, T)
                cibles = {m: q[4] for m, q in fixes.items() if (q[2] < hi).all() and (q[3] > lo).all()}
                if g > 0: cibles.update({m: arbre(pose(m, 1.0, 0.0), corps[m][1]) for m in corps if not m.startswith(("TIRANT_", "TIGE_"))})
                for m, bvh in cibles.items():
                    r = a.overlap(bvh)
                    if r:
                        i = [x[0] for x in r]; Z = X[T[i]].mean(1); q = np.concatenate([Z.min(0), Z.max(0)]); vus.setdefault((n, m), []).append((round(f * ouv, 1) if g == 0 else "tirant %.2f" % g, len(r), q))
        for (n, m), L_ in sorted(vus.items()):
            z = max(L_, key=lambda e: e[1]); print("CROISE %-20s %-22s %2d positions, pire %4d paires a %s, x %.1f a %.1f, y %.1f a %.1f, s %.1f a %.1f ; %s" % (n, m, len(L_), z[1], z[0], z[2][0], z[2][3], z[2][2], z[2][5], z[2][1] - 3.85, z[2][4] - 3.85, [e[0] for e in L_][:14]))
print("fin du controle")
