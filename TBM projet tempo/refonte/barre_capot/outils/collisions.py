# -*- coding: utf-8 -*-
"""bl collisions.py <contexte.blend> <mes pieces.blend> <cotes: G,D> <images: 0,2,5... ou a:b:pas> [detail=1]
A chaque image, la barre (TIRANT + TIGE, morceau par morceau) contre tout le compartiment et contre la porte : couples de triangles qui se coupent, profondeur, ou jeu le plus petit. Unites : pouces.
Les pieces de l'essai de forme remplacent celles de meme nom du contexte ; la porte et la barre suivent articulations.py."""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import vue_bc, bpy, numpy as np, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import pieces_capot, articulations
IN = .0254; A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A if "=" in a); a = [x for x in A if "=" not in x]; COTES = a[2].split(",")
IM = [float(x) for x in a[3].split(",")] if ":" not in a[3] else list(np.arange(*[float(x) for x in a[3].split(":")]))
bpy.ops.wm.open_mainfile(filepath=a[0]); ctx = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
miens = {}; apport = []                                            # "-" a la place du second fichier : tout est deja dans le premier (fabrication complete)
if a[1] != "-":
    with bpy.data.libraries.load(a[1]) as (s, d): d.objects = list(s.objects)
    apport = list(d.objects)
for o in apport:
    if o is not None and o.type == "MESH": bpy.context.scene.collection.objects.link(o); miens[o.name.split(".")[0]] = o
bpy.context.view_layer.update(); EX = ("CROCHET_TIRANT",)
fixes, porte = {}, {"G": {}, "D": {}}
for n, o in {**ctx, **miens}.items():
    b = n.split(".")[0]
    if b in miens and o is not miens[b] or b.startswith(EX) or b.startswith(("TIRANT_", "TIGE_", "PALETTE_")): continue
    k = next((x for x in "GD" if b.startswith(("PORTE_" + x, "FERRURE_TIRANT_" + x, "VIS_PORTE_" + x))), None)
    (porte[k] if k else fixes)[b] = o


def tris(o, M=None):
    me = o.data; me.calc_loop_triangles(); X = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); M = np.array(o.matrix_world if M is None else M); X = X @ M[:3, :3].T + M[:3, 3]; T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", T); return X / IN, T.reshape(-1, 3)


def arbre(X, T): return BVHTree.FromPolygons([tuple(v) for v in X], [tuple(t) for t in T], epsilon=0.0)


def morceaux(o):
    """decoupe TIGE en : tube, tige verte, epingle, cable... par finition"""
    me = o.data; me.calc_loop_triangles(); X = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); T = np.array([t.vertices for t in me.loop_triangles]); m = np.array([t.material_index for t in me.loop_triangles]); N = [s.material.name if s.material else "?" for s in o.material_slots]; return X, {N[i]: T[m == i] for i in np.unique(m)}


def sort(k):
    F = {n: tris(o) for n, o in fixes.items()}; Pz = {n: tris(o, Matrix()) for n, o in porte[k].items()}
    boite = lambda X: (X.min(0), X.max(0))
    BF = {n: (arbre(X, T), boite(X), X, T) for n, (X, T) in F.items() if len(T)}; BP = {n: (arbre(X, T), boite(X), X, T) for n, (X, T) in Pz.items() if len(T)}      # porte : dans son propre repere (porte fermee)
    M_ = {n: morceaux(miens[n + "_" + k] if n + "_" + k in miens else ctx[n + "_" + k]) for n in ("TIRANT", "TIGE")}
    for i in IM:
        MP = vue_bc.pose_os("PORTE_" + k, i); L = []; jeu = (9, "", "")
        for n, (X0, mm) in M_.items():
            W = vue_bc.pose_os(n + "_" + k, i)
            for cadre, B, Mx in (("", BF, W), ("porte ", BP, MP.inverted() @ W)):
                Q = np.array(Mx); X = (X0 @ Q[:3, :3].T + Q[:3, 3]) / IN
                for fin, T in mm.items():
                    u = np.unique(T); Y = X[u]; lo, hi = Y.min(0) - .6, Y.max(0) + .6; t_ = None
                    for nom, (bv, (l2, h2), Xc, Tc) in B.items():
                        if (lo > h2).any() or (l2 > hi).any(): continue
                        if t_ is None: t_ = arbre(X, T)
                        c = bv.overlap(t_)
                        if c:
                            v = np.unique(T[np.unique([y for _, y in c])]); prof = 0; 
                            C = np.array([Xc[Tc[x]].mean(0) for x, _ in c]); 
                            for p in X[v]:
                                h = bv.find_nearest(Vector(p), 1.0)
                                if h[0] is not None: prof = max(prof, -(Vector(p) - h[0]).dot(h[1]))
                            L.append("%s/%s x %s%s : %d couples, prof. %.3f, vers (%.2f, %.2f, s %.2f)" % (n, fin, cadre, nom, len(c), prof, *C.mean(0)[[0, 2]], C.mean(0)[1] - 3.85) if False else "%s/%s x %s%s : %d couples, prof. %.3f, centre x %.2f y %.2f s %.2f" % (n, fin, cadre, nom, len(c), prof, C[:, 0].mean(), C[:, 2].mean(), C[:, 1].mean() - 3.85))
                        else:
                            e = min((h[3] for p in Y for h in [bv.find_nearest(Vector(p), jeu[0])] if h[0] is not None), default=9)
                            if e < jeu[0]: jeu = (e, n + "/" + fin, cadre + nom)
        print("%s image %5.1f  %s" % (k, i, "aucune coupure ; jeu %.3f (%s, %s)" % jeu if not L else ""))
        for l in L: print("        " + l)


def sort_porte(k):
    """la porte elle-meme (dedans, nervures, ferrures, loquets, peau) contre le compartiment, pendant qu'elle tourne."""
    F = {n: tris(o) for n, o in fixes.items()}; boite = lambda X: (X.min(0), X.max(0)); BF = {n: (arbre(X, T), boite(X), X, T) for n, (X, T) in F.items() if len(T)}
    for i in IM:
        MP = np.array(vue_bc.pose_os("PORTE_" + k, i)); L = []; jeu = (9, "", "")
        for n, o in porte[k].items():
            X0, mm = morceaux(o); X = (X0 @ MP[:3, :3].T + MP[:3, 3]) / IN
            for fin, T in mm.items():
                Y = X[np.unique(T)]; lo, hi = Y.min(0) - .3, Y.max(0) + .3; t_ = None
                for nom, (bv, (l2, h2), Xc, Tc) in BF.items():
                    if (lo > h2).any() or (l2 > hi).any(): continue
                    if t_ is None: t_ = arbre(X, T)
                    c = bv.overlap(t_)
                    if c:
                        C = np.array([Xc[Tc[x]].mean(0) for x, _ in c]); v = np.unique(T[np.unique([y for _, y in c])]); prof = max([-(Vector(p) - h[0]).dot(h[1]) for p in X[v] for h in [bv.find_nearest(Vector(p), 1.0)] if h[0] is not None] + [0]); L.append((nom, "%s/%s x %s : %d couples, prof. %.3f, centre x %.2f y %.2f s %.2f ; s de %.1f a %.1f, y de %.1f a %.1f" % (n, fin, nom, len(c), prof, C[:, 0].mean(), C[:, 2].mean(), C[:, 1].mean() - 3.85, C[:, 1].min() - 3.85, C[:, 1].max() - 3.85, C[:, 2].min(), C[:, 2].max())))
                    elif nom not in ("JOINT_ROUGE",):
                        pas = max(1, len(Y) // 1500); e = min((h[3] for p in Y[::pas] for h in [bv.find_nearest(Vector(p), jeu[0])] if h[0] is not None), default=9)
                        if e < jeu[0]: jeu = (e, n + "/" + fin, nom)
        print("porte %s image %5.1f  jeu %.3f (%s, %s)" % (k, i, *jeu))
        for _, l in L: print("        " + l)


for k in COTES: (sort_porte if O.get("porte") else sort)(k)
