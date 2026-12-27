# -*- coding: utf-8 -*-
"""Derniers niveaux de detail du capot : une coque reconstruite sur les courbes d'origine, avec peu de triangles et des UV exactes.
Simplifier le capot detaille a ce point laisserait des eclats sombres sur la peinture ; ici les lignes de portes et l'arete du menton restent en place."""
import math
import os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import pieces_capot as PC
from formes import A_S
from niveaux import lis, uvs, IN

NIVEAUX = {3: dict(rangs=[.25, 2.4, 6.2, 9.0, 14.3, 22.35, 31.5, 44.5, 56.0, 65.0, 69.3, 73.5], porte=5, bas=2, menton=[0, 9, 13, 18, 24, 30, 36], tube=(8, (0, .45, .75, 1)), levre=(18, 2, 2)),
           4: dict(rangs=[.25, 6.2, 17.0, 31.5, 50.0, 69.3, 73.5], porte=3, bas=1, menton=[0, 9, 18, 30, 36], tube=(6, (0, .6, 1)), levre=(10, 1, 1))}
VERS = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])      # repere helice -> Blender


def _objet(nom, V, F, U, N=None, coll=None):
    me = bpy.data.meshes.new(nom); me.from_pydata((np.asarray(V) @ VERS.T * IN).tolist(), [], F); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(U, np.float32).ravel()); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update()
    if N is not None:
        me.normals_split_custom_set((np.asarray(N) @ VERS.T).tolist())
    o = bpy.data.objects.new(nom, me); coll.objects.link(o); return o


def peau(niv, R, ppi, coll, sombre=None):
    """Peau peinte : {noeud: objet} pour CAPOT_FIXE, PORTE_G, PORTE_D et AMORCE_FUSELAGE. sombre : UV d'un point noir, pour le dos des portes."""
    C = NIVEAUX[niv]; rangs = C["rangs"]; out = {n: ([], [], [], []) for n in ("CAPOT_FIXE", "PORTE_G", "PORTE_D", "AMORCE_FUSELAGE")}
    grilles = []
    for s in rangs:                                                          # colonnes : axe, charniere, porte, bas de porte, creux
        lh, ld = PC.abscisse(s, x=PC.X_CHARN), PC.abscisse(s, y=float(PC.yd(s))); fin = float(R._long(PC.haut(s))[-1]); ld = min(ld, fin * .97)
        grilles.append([(s, l) for l in np.r_[0, np.linspace(lh, ld, C["porte"] + 1), np.linspace(ld, fin, C["bas"] + 1)[1:]]])
    bas = [[(s, float(l)) for l in (R._long(PC.bas(s)) + R._long(PC.haut(s))[-1])[C["menton"]]] for s in [PC.S_LEVRE] + [s for s in rangs if s > PC.S_LEVRE]]
    pb = [PC.bas(s)[C["menton"]] for s in [PC.S_LEVRE] + [s for s in rangs if s > PC.S_LEVRE]]
    for c in (1, -1):
        for G, P2 in ((grilles, None), (bas, pb)):
            P = np.array([[(*(P2[i][j] * [c, 1]), A_S - s) if P2 is not None else PC.pt(s, l, c) for j, (s, l) in enumerate(g)] for i, g in enumerate(G)])
            for i in range(len(G) - 1):
                for j in range(len(G[0]) - 1):
                    s0, s1 = G[i][j][0], G[i + 1][j][0]; porte = P2 is None and 1 <= j <= C["porte"] and s0 >= 31.5 and s1 <= 69.31
                    n = ("PORTE_G" if c > 0 else "PORTE_D") if porte and niv < 4 else "AMORCE_FUSELAGE" if s0 >= 69.29 else "CAPOT_FIXE"; V, F, U, N = out[n]
                    q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = q if c < 0 else q[::-1]; pts = [P[a] for a in q]
                    if np.linalg.norm(pts[0] - pts[1]) < 1e-3 and np.linalg.norm(pts[2] - pts[3]) < 1e-3:
                        continue
                    m = np.cross(pts[2] - pts[0], pts[3] - pts[1]); milieu = np.mean(pts, 0); nm = [R.lit(p, R.vers(p, milieu))[4] for p in pts]
                    if m @ np.sum(nm, 0) < 0:                              # sens donne par la vraie normale : le creux du menton regarde vers le bas, pas vers l'exterieur de l'axe
                        q, pts, nm = q[::-1], pts[::-1], nm[::-1]
                    k = len(V); V += pts; F.append(tuple(range(k, k + 4))); U += [(.5 - c * G[a][b][1] * ppi / 4096, 1 - (10 + G[a][b][0] * ppi) / 4096) for a, b in q]
                    N += nm
                    if porte and niv < 4 and sombre is not None:             # dos de la porte, visible quand elle est ouverte
                        k = len(V); V += [p - 1.0 * n_ for p, n_ in zip(pts, N[-4:])][::-1]; F.append(tuple(range(k, k + 4))); U += [sombre] * 4; N += [-x for x in N[-4:]][::-1]
    return {n: _objet("t_" + n, V, F, U, N, coll) for n, (V, F, U, N) in out.items() if F}


class Teinte:
    """Donne a chaque triangle l'UV d'un point de la piece detaillee la plus proche : couleur juste, sans etirement."""

    def __init__(self, objs, gardes=None):
        V, F, self.c = [], [], []; n = 0
        for k, o in enumerate(objs):
            me = o.data; co = lis(me.vertices, "co", 3) @ VERS / IN; U = uvs(me); V.append(co)
            for p in me.polygons:
                if gardes is not None and not gardes[k][p.index]:
                    continue
                F.append(tuple(i + n for i in p.vertices)); self.c.append(U[list(p.loop_indices)].mean(0))
            n += len(co)
        self.t = BVHTree.FromPolygons(np.vstack(V).tolist(), F)

    def __call__(self, p):
        return self.c[self.t.find_nearest(Vector(p))[2]]


def tube(niv, c, T, sombre, coll):
    """Tube d'echappement : quelques anneaux, sortie en biais, fond noir."""
    n, parts = NIVEAUX[niv]["tube"]; A = np.array(PC._tube_ech(c, 0)) * [c, 1, 1]; pas = A.shape[1] // n; A = A[:, ::pas][:, :n]; coupe = np.array(PC.COUPE_ECH[c]); G = []
    for j in range(n):
        q = A[:, j]; s = A_S - q[:, 2]; d = q[:, 0] - np.interp(s, coupe[:, 1], coupe[:, 0]); k = next((i for i in range(len(q)) if d[i] > 0 and s[i] > 17), len(q) - 1); t = d[k - 1] / (d[k - 1] - d[k]) if d[k] > 0 else 1.0; q = np.vstack([q[:k], q[k - 1] + (q[k] - q[k - 1]) * t]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        G.append([[np.interp(f * L[-1], L, q[:, i]) for i in range(3)] for f in parts])
    G = np.array(G) * [c, 1, 1]; V, F, U = [], [], []; axe = G.mean(0)
    for j in range(n):
        for i in range(len(parts) - 1):
            q = [G[j][i], G[(j + 1) % n][i], G[(j + 1) % n][i + 1], G[j][i + 1]]; m = np.cross(q[2] - q[0], q[3] - q[1]); o = np.mean(q, 0) - (axe[i] + axe[i + 1]) / 2; q = q if m @ o > 0 else q[::-1]
            k = len(V); V += q; F.append(tuple(range(k, k + 4))); U += [T(np.mean(q, 0))] * 4
    k = len(V); fond = [G[j][-1] + (axe[-2] - axe[-1]) * .06 for j in range(n)]; m = np.cross(fond[1] - fond[0], fond[2] - fond[0]); fond = fond if m @ (axe[-1] - axe[-2]) > 0 else fond[::-1]; V += fond; F.append(tuple(range(k, k + n))); U += [sombre] * n
    return _objet("t_tube", V, F, U, None, coll)


def silhouette(objs, dossier, mat, coll):
    """Compartiment moteur vu de tres loin, en moins de cent triangles et un seul materiau : corps du moteur, conduit d'admission, cloison pare-feu.
    Des rayons partent de chaque facette vers les pieces detaillees ; elle prend le point de l'atlas le plus proche de la teinte moyenne ainsi vue."""
    V, F, T, D, noms, im = [], [], [], [], [], {}; n0 = 0
    for o in objs:
        me = o.data; m = me.materials[0].name; me.calc_loop_triangles(); L = lis(me.loop_triangles, "loops", 3, np.int32); vi = lis(me.loops, "vertex_index", 1, np.int32); V.append(lis(me.vertices, "co", 3) @ VERS / IN); F.append(vi[L] + n0); n0 += len(me.vertices); u = uvs(me)[L].mean(1)
        if m not in im:
            q = []
            for s in ("ALBD", "COMP"):
                i = bpy.data.images.load(os.path.join(dossier, "%s_%s.png" % (m, s))); i.scale(1024, 1024); x = np.zeros(1024 * 1024 * 4, np.float32); i.pixels.foreach_get(x); q.append(x.reshape(1024, 1024, 4)); bpy.data.images.remove(i)
            im[m] = np.concatenate([q[0][..., :3], q[1][..., 2:3] * .6, q[1][..., 1:2] * .3], 2)
        k = np.clip((u * 1024).astype(int), 0, 1023); T.append(im[m][k[:, 1], k[:, 0]]); D.append(u); noms += [m == mat.name] * len(u)
    T, D, noms = np.vstack(T), np.vstack(D), np.array(noms); arbre = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist()); tir = np.random.default_rng(7)

    def teinte(q, n):
        c = []
        for w in tir.dirichlet(np.ones(len(q)), 160):
            i = arbre.ray_cast(Vector(w @ q + n * 9), Vector(-n), 22)[2]
            if i is not None:
                c.append(T[i])
        c = np.mean(c, 0) if c else T.mean(0); k = np.nonzero(noms)[0]; return D[k[np.argmin(((T[k] - c) ** 2).sum(1))]]
    P, G = [], []

    def tube(anneaux, bout=True):
        c = np.array([np.mean(r, 0) for r in anneaux]); m = len(anneaux[0])
        for i in range(len(anneaux) - 1):
            for j in range(m):
                G.append((np.array([anneaux[i][j], anneaux[i][(j + 1) % m], anneaux[i + 1][(j + 1) % m], anneaux[i + 1][j]], float), (c[i] + c[i + 1]) / 2))
        if bout:
            G.append((np.array(anneaux[0], float), c[0] - [0, 0, 1]))
    tube([[(r * math.cos(math.radians(60 * j)), r * math.sin(math.radians(60 * j)), -3.66 - e) for j in range(6)] for e, r in ((0, 3.2), (4.5, 7.4), (24, 9.4), (40, 9.8), (66, 8.0))])          # moteur : distance derriere la bride d'helice, rayon
    tube([[(-9, h, A_S - s), (9, h, A_S - s), (9, b_, A_S - s), (-9, b_, A_S - s)] for s, h, b_ in ((10.4, -14.2, -20.2), (52.9, -12.5, -21.3))])                                             # conduit d'admission
    R = (25.4, 26.7, 22.2, 19.6, 22.2, 26.7, 25.4, 26.7, 24.9, 21.7, 24.9, 26.7); cl = np.array([(r * math.cos(math.radians(30 * j)), -3 + r * math.sin(math.radians(30 * j)), A_S - 70.7) for j, r in enumerate(R)])
    G += [(cl + [0, 0, .4], cl.mean(0) - [0, 0, 1]), (cl - [0, 0, .4], cl.mean(0) + [0, 0, 1])]                                                                                                                       # cloison pare-feu, deux faces
    V, F, U = [], [], []
    for q, c in G:
        m = np.cross(q[1] - q[0], q[2] - q[0]); m /= np.linalg.norm(m)
        if m @ (q.mean(0) - c) < 0:
            q, m = q[::-1], -m
        o = len(V); V += list(q); F.append(tuple(range(o, o + len(q)))); U += [teinte(q, m)] * len(q)
    o = _objet("t_silhouette", V, F, U, None, coll); o.data.materials.append(mat); return o


def levre(niv, T, sombre, coll):
    """Levre polie et bouche noire de la prise d'air."""
    n, e, i_ = NIVEAUX[niv]["levre"]; L, _ = PC.coupes_levre(3, 12, 15); nez = int(np.argmax([q[0, 2] for q in L])); R = [int(round(x)) for x in np.linspace(0, nez, e + 1)] + [int(round(x)) for x in np.linspace(nez, len(L) - 1, i_ + 1)][1:]
    Q = np.array(L[nez]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([Q, Q[:1]]), axis=0), axis=1))]; J = [int(np.argmin(np.abs(d[:-1] - u))) for u in (np.arange(n) + .5) / n * d[-1]]; G = np.array([L[r][J] for r in R]); V, F, U = [], [], []; y0 = PC.Y_BOUCHE
    for i in range(len(R) - 1):
        for j in range(n):
            q = [G[i][j], G[i][(j + 1) % n], G[i + 1][(j + 1) % n], G[i + 1][j]]; m = np.cross(q[2] - q[0], q[3] - q[1]); c = np.mean(q, 0); r = np.array([c[0], c[1] - y0, 0.0]); r = r / np.linalg.norm(r) * (1 if i < e else -1) + np.array([0, 0, .6]); q = q if m @ r > 0 else q[::-1]
            k = len(V); V += q; F.append(tuple(range(k, k + 4))); U += [T(c)] * 4
    k = len(V); f = list(G[-1]); m = np.cross(f[n // 3] - f[0], f[2 * n // 3] - f[0]); f = f if m[2] > 0 else f[::-1]; V += f; F.append(tuple(range(k, k + n))); U += [sombre] * n
    return _objet("t_levre", V, F, U, None, coll)
