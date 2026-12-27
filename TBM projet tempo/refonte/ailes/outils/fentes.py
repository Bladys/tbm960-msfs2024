# -*- coding: utf-8 -*-
"""Fentes du bout d'aile : rayons tires de dehors sur les joints (limite avec la peau, glace, fenetre, boudin), comme en jeu (une face vue de dos ne se voit pas). Compte ceux qui n'arretent sur rien.
bl fentes.py -- <fichier.blend> [collection | -] [prefixe exige]     sans collection : fichier maitre (pieces de l'aile gauche)"""
import sys, os, math, collections
os.environ["FAMILLE"] = "aile"; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "..", "atelier", "commun")); import chemin
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import pieces_aile_saumon as P, cotes_aile as G
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254
bpy.ops.wm.open_mainfile(filepath=A[0]); col = A[1] if len(A) > 1 and A[1] != "-" else None; droite = bool(col and "DROITE" in col)
OB = [o for o in (bpy.data.collections[col].all_objects if col else bpy.context.scene.objects) if o.type == "MESH" and not o.name.startswith("SAUMON_GLACE") and (col or ("os" in o and o.get("cote", "") != "d"))]
V, F, NO, k = [], [], [], 0
for o in OB:
    me = o.data; me.calc_loop_triangles(); M = [m.name if m else "" for m in me.materials] or [""]; X = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); W = np.array(o.matrix_world); X = X @ W[:3, :3].T + W[:3, 3]; X = np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1) / IN
    if droite: X[:, 0] *= -1
    for t in me.loop_triangles:
        if any(z in M[min(t.material_index, len(M) - 1)] for z in ("GLACE", "ETIQUETTE", "VITRE", "LUMI", "NOIRE")): continue
        i = [k + j for j in t.vertices]; F.append(i[::-1] if droite else i); NO.append(o.name)
    V.append(X); k += len(X)
V = np.concatenate(V); g = V[:, 0].max(); F = np.array(F); c = V[F].max(1)[:, 0] > 205; F, NO = F[c], [n for n, b in zip(NO, c) if b]; T = BVHTree.FromPolygons(V.tolist(), F.tolist()); print("objets", len(OB), "triangles pres du bout", len(F))
def dense(C, pas=.06, ferme=False):
    C = np.asarray(C, float); C = np.vstack([C, C[:1]]) if ferme else C; X = P.pt(C[:, 0], C[:, 1]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; s = np.arange(0, L[-1], pas); return np.stack([np.interp(s, L, C[:, i]) for i in (0, 1)], 1)
vb = [float(P.LIM_H[-1, 1]), float(P.LIM_B[0, 1])]
LG = dict(limite_dessus=dense(P.LIM_H), limite_dessous=dense(P.LIM_B), boudin=dense(P.tourv(P.Q_BOUDIN - .015, *vb)), glace=dense(P.COUV, ferme=True), fenetre=dense(P.FEN, ferme=True), piece_dessus=dense(np.stack([np.linspace(P.Q_BOUDIN, P.Q_GLACE, 9), P.v_a(np.linspace(P.Q_BOUDIN, P.Q_GLACE, 9), P.A_ARR, "h")], 1)), piece_dessous=dense(np.stack([np.linspace(P.Q_BOUDIN, P.Q_GLACE, 9), P.v_a(np.linspace(P.Q_BOUDIN, P.Q_GLACE, 9), P.a_bas(np.linspace(P.Q_BOUDIN, P.Q_GLACE, 9)), "b")], 1)))
tot = 0
for nom, C in LG.items():
    X, N = P.pt(C[:, 0], C[:, 1]), P.nm(C[:, 0], C[:, 1]); tg = np.gradient(X, axis=0); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9); E = np.cross(N, tg); vide = []; dos = collections.Counter()
    for i in range(len(C)):
        if X[i, 2] < -160.5 and "limite" in nom: continue      # baie de l'aileron : ouverte par construction
        for e in (-.045, -.03, -.015, 0, .015, .03, .045):
            for w1, w2 in ((0, 0), (.6, 0), (-.6, 0), (0, .9), (0, -.9), (1.6, 0), (-1.6, 0)):
                d = N[i] + w1 * E[i] + w2 * tg[i]; d /= np.linalg.norm(d); p = X[i] + e * E[i]; o = Vector(p + d * 1.2); v = Vector(-d); ok = False; q = []; parcours = 0
                for _ in range(40):
                    h = T.ray_cast(o, v, 60)
                    if h[0] is None: break
                    if h[1].dot(v) < 0: ok = True; break
                    q.append(NO[h[2]]); o = h[0] + v * 1e-4
                if not ok and not (nom == "fenetre" and not q): vide.append((i, e)); dos[",".join(sorted(set(q)))[:110] or "RIEN"] += not (nom == "fenetre" and not q)      # sans glace, un rayon qui entre et ressort par la fenetre sans rien toucher n'est pas un jour
    I = sorted({i for i, _ in vide}); g = np.split(np.array(I), np.nonzero(np.diff(I) > 3)[0] + 1) if I else []; tot += len(vide); print("%-15s points %4d rayons perdus %5d" % (nom, len(C), len(vide)), dos.most_common(3)); [print("      de", np.round(X[a[0]], 2).tolist(), "a", np.round(X[a[-1]], 2).tolist(), "q,v", np.round(C[a[0]], 2).tolist(), np.round(C[a[-1]], 2).tolist(), len(a), "points") for a in g[:12]]
print("RESULTAT rayons perdus", tot)
