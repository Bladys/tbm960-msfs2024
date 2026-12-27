# -*- coding: utf-8 -*-
"""Cone d'helice : coque decoupee, vis, cloison avant, voiles interieurs. Repere helice (z vers le nez), pouces."""
import math
import numpy as np
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import cotes as C
from geo import *

# meridienne du cone : longueur d'arc depuis la pointe
_t = np.linspace(0, 1, 4001)
_s = _t**2 * C.L_CONE
_a = C.A_CONE_AV - _s
_R = np.asarray(C.rayon_cone(_a)); _R[0] = 0
_M = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_a), np.diff(_R)))])
M_TOTAL = float(_M[-1])
_da, _dr = np.gradient(_a, _M), np.gradient(_R, _M)
_da[0], _dr[0] = 0.0, 1.0


def meridien(m):
    """Arc -> a, R, normale (axiale, radiale)."""
    a = np.interp(m, _M, _a); R = np.interp(m, _M, _R); da = np.interp(m, _M, _da); dr = np.interp(m, _M, _dr)
    n = np.hypot(da, dr)
    return a, R, dr / n, -da / n


def arc_de(a):
    return float(np.interp(-a, -_a, _M))


def bord_decoupe(q=0):
    """Demi-decoupe : points (t, a) du milieu avant jusqu'au bord arriere, conge compris."""
    n = (18, 10, 6, 4)[q]; R, L = C.R_DECOUPE, C.L_DECOUPE; ar = C.A_CONE_AR
    pts = [(R * math.sin(x), R * math.cos(x)) for x in np.linspace(0, math.pi / 2 * 1.02, n + 1)]
    pts = [(min(t, R), a) for t, a in pts]
    k = (6, 4, 2, 1)[q]
    for i in range(1, k + 1):
        a = pts[n][1] + (ar + .22 - pts[n][1]) * i / k; pts.append((R + (L - R) * min(1, i / k * 1.6), a))
    m = (4, 2, 1, 1)[q]
    for i in range(1, m + 1):
        x = math.pi / 2 * i / m; pts.append((L + .22 * (1 - math.cos(x)), ar + .22 - .22 * math.sin(x)))
    return pts


M_COUPE = (10.0, 19.6)                   # arcs ou la peau exterieure est fendue dans la planche : trois morceaux, donc plus de pixels par pouce ; la laque y est unie et le relief plat, la couture ne se voit pas
M_DEDANS = 15.0                          # la face interieure n'existe qu'a partir de cet arc : plus en avant, aucun regard n'y arrive (essai de rayons de construire.py)


def secteur(q, interieur=False):
    """Un cinquieme de coque centre sur un plat. Coordonnees developpees (x = angle*R, y = arc)."""
    nd = (14, 10, 6, 4)[q]; ny = (40, 24, 12, 7)[q]
    if interieur:
        nd, ny = max(3, nd // 2), max(5, ny // 2)
    d36 = 36 * RAD
    dec = []
    for t, a in bord_decoupe(q):                                   # flanc de la decoupe de la pale voisine (+36 deg)
        R = float(C.rayon_cone(a)); dec.append((d36 - math.asin(t / R), arc_de(a)))
    m0 = dec[0][1]                                                 # arc du bord avant de la decoupe
    ys = [M_TOTAL * (k / ny) ** 1.25 for k in range(ny + 1)]
    ys = [y for y in ys if y > 0.12]
    for m in () if interieur else M_COUPE:                         # une rangee de points exactement sur chaque couture de la planche
        ys[int(np.argmin(np.abs(np.array(ys) - m)))] = m
    droite = [(d36, y) for y in ys if y < m0 - .18] + dec
    bas = np.linspace(dec[-1][0], -dec[-1][0], max(4, nd) + 1)[1:-1]
    contour = droite + [(float(d), M_TOTAL) for d in bas] + [(-d, y) for d, y in reversed(droite)]
    Rm = lambda y: float(np.interp(y, _M, _R))
    B = [(d * Rm(y), y) for d, y in contour] + [(0.0, 0.0)]       # la pointe ferme le nez
    # points interieurs
    P = list(B); poly = np.array(B); seg = np.roll(poly, -1, 0) - poly; l2 = (seg**2).sum(1)
    pas = M_TOTAL / ny

    def dedans(x, y):
        c = False
        for (x0, y0), (x1, y1) in zip(poly, np.roll(poly, -1, 0)):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                c = not c
        if not c:
            return False
        t = np.clip(((np.array([x, y]) - poly) * seg).sum(1) / l2, 0, 1); d = np.array([x, y]) - (poly + t[:, None] * seg)
        return math.sqrt(float((d**2).sum(1).min())) > .28 * min(pas, max(.08, 2 * d36 * Rm(y) / nd))
    for y in ys[1:-1]:
        for i in range(nd + 1):
            x = d36 * Rm(y) * (-1 + 2 * i / nd)
            if 0 < i < nd or y > m0:
                if dedans(x, y):
                    P.append((x, y))
    lignes = []
    for m in () if interieur else M_COUPE:                         # la couture est une suite d'aretes du maillage
        k = sorted((i for i, p in enumerate(P) if abs(p[1] - m) < 1e-9), key=lambda i: P[i][0]); lignes += list(zip(k[:-1], k[1:]))
    vs, _, fs, *_ = delaunay_2d_cdt([Vector(p) for p in P], lignes, [list(range(len(B)))], 1, 1e-6)
    V = np.array([(v.x, v.y) for v in vs]); F = [tuple(f) for f in fs]
    F = [f if (V[f[1]][0] - V[f[0]][0]) * (V[f[2]][1] - V[f[0]][1]) - (V[f[1]][1] - V[f[0]][1]) * (V[f[2]][0] - V[f[0]][0]) > 0 else f[::-1] for f in F]
    nd_ = len(droite); i0 = nd_ - len(dec)                         # bord libre : decoupe droite, bas, decoupe gauche
    libre = B[i0:len(B) - 1 - i0]
    return V, F, libre


def sur_cone(x, y, th, e=0.0):
    a, R, na, nr = meridien(np.asarray(y, float)); d = np.where(R > 1e-6, np.asarray(x) / np.maximum(R, 1e-6), 0.0) + th * RAD
    c, s = np.cos(d), np.sin(d)
    P = np.stack([(R - e * nr) * c, (R - e * nr) * s, a - e * na], -1); N = np.stack([nr * c, nr * s, na], -1)
    return P, N


ILOTS = ("nez", "milieu", "arriere", "dedans", "bord0", "bord1", "bord2")      # morceaux de la planche du cone


def uv_brut(k, x, y):
    """Place en pouces, avant rangement, du point (x, y) du morceau k : morceaux ecartes de 20 pouces. Le dedans, noir mat et dans l'ombre, est moins fin que le dehors."""
    return (x * .55 + 60, y * .55) if k == "dedans" else (x + 20 * ILOTS.index(k), y)


def uv_range(A):
    """Placement range par construire.py : A[morceau] = (a, b, c, d, e, f), u = a x + b y + c, v = d x + e y + f. Garde dans la scene du fichier maitre (UV_CONE), pour les niveaux lointains."""
    return lambda k, x, y: (A[k][0] * x + A[k][1] * y + A[k][2], A[k][3] * x + A[k][4] * y + A[k][5])


def releve_uv(avant, apres):
    """Transformation de chaque morceau, a partir des UV de la coque avant et apres rangement."""
    A = {}; k = np.round(avant[:, 0] / 20).astype(int)
    for i, nom in enumerate(ILOTS):
        g = k == i; x, y = (avant[g, 0] - 60) / .55 if nom == "dedans" else avant[g, 0] - 20 * i, avant[g, 1] / (.55 if nom == "dedans" else 1); M = np.c_[x, y, np.ones(len(x))]
        S = np.linalg.lstsq(M, apres[g].astype(float), rcond=None)[0]; assert np.abs(M @ S - apres[g]).max() < 2e-4, (nom, np.abs(M @ S - apres[g]).max()); A[nom] = [float(z) for z in S.T.ravel()]
    return A


def coque(q=0, uv=uv_brut, fin="cone", epaisseur=None, nom="CONE_HELICE", casse=.016):
    """Maillage Blender de la coque ; normales calculees sur la vraie meridienne. casse : au premier niveau, l'arete exterieure de la tole est cassee de 0,4 mm, avec des normales continues."""
    e = C.E_CONE if epaisseur is None else epaisseur; casse = casse if q == 0 else 0.0
    Vx, Fx, libre = secteur(q); Vi, Fi, _ = secteur(q, True)
    if q < 2:                                                      # dedans : seulement la ou un regard peut arriver
        Fi = [f for f in Fi if sum(Vi[i][1] for i in f) / 3 > M_DEDANS]; u = sorted({i for f in Fi for i in f}); rang = {a: b for b, a in enumerate(u)}; Vi = Vi[u]; Fi = [tuple(rang[i] for i in f) for f in Fi]
    V, F, N, UV, MF = [], [], [], [], []; o = 0; L = np.array(libre); m = len(L); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    c1, c2 = (next(i for i in r if L[i][1] > M_TOTAL - .15) for r in (range(m), range(m - 1, -1, -1)))      # coins arriere : la bande du bord est coupee en trois dans la planche
    kn = lambda y: "nez" if y < M_COUPE[0] else "milieu" if y < M_COUPE[1] else "arriere"; bords_ = [int(np.argmin(np.hypot(*(Vx - p).T))) for p in L]
    for th in C.THETA_PLATS:
        Pe, ne = sur_cone(L[:, 0], L[:, 1], th); Pi, _ = sur_cone(L[:, 0], L[:, 1], th, e); T = np.gradient(Pe, axis=0)
        for i, a in ((0, th + 36), (-1, th - 36)):                 # au milieu avant d'une decoupe, le bord est d'equerre au meridien : pas de pli entre deux secteurs
            T[i] = (math.sin(a * RAD), -math.cos(a * RAD), 0)
        nb = np.cross(T, ne); nb /= np.linalg.norm(nb, axis=1)[:, None]
        nb = nb if nb[m // 2][2] < 0 else -nb                      # au milieu du bord arriere, elle regarde vers l'arriere : partout, elle sort de la matiere
        P, n = sur_cone(Vx[:, 0], Vx[:, 1], th)
        if casse:
            P[bords_] = Pe - casse * nb
        V.append(P)
        for f in Fx:
            # vu de l'exterieur, x (angle) a droite et y (arc) vers l'arriere : sens inverse
            g = f[::-1]; k = kn(sum(Vx[i][1] for i in g) / 3); F.append(tuple(i + o for i in g)); N += [n[i] for i in g]; UV += [uv(k, *Vx[i]) for i in g]; MF.append(0)
        o += len(P)
        P, n = sur_cone(Vi[:, 0], Vi[:, 1], th, e); V.append(P)
        for f in Fi:
            F.append(tuple(i + o for i in f)); N += [-n[i] for i in f]; UV += [uv("dedans", *Vi[i]) for i in f]; MF.append(1)
        o += len(P)
        R_, R_n, larg = ([Pe - casse * nb, Pe - casse * ne, Pi], [ne, nb, nb], (0, .045, .045 + e)) if casse else ([Pe, Pi], [nb, nb], (0, e)); V += R_
        for r in range(len(R_) - 1):
            for i in range(m - 1):
                f = (r * m + i, r * m + i + 1, (r + 1) * m + i + 1, (r + 1) * m + i); g = np.cross(R_[r][i + 1] - R_[r][i], R_[r + 1][i] - R_[r][i])
                if np.dot(g, R_n[r][i] + R_n[r + 1][i]) < 0:
                    f = f[::-1]
                k_ = "bord%d" % (0 if i < c1 else 1 if i < c2 else 2); F.append(tuple(k + o for k in f)); N += [R_n[k // m][k % m] for k in f]; UV += [uv(k_, larg[k // m], s[k % m]) for k in f]; MF.append(2)
        o += len(R_) * m
    V = np.vstack(V)
    # la normale du bord doit sortir de la matiere : vers la decoupe ou vers l'arriere
    me = bpy.data.meshes.new(nom); B = VERS_BLENDER[:3, :3]
    me.from_pydata((V @ B.T * IN).tolist(), [], F); me.update()
    uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.array(UV, np.float32).ravel())
    for x in (fin, fin + "_interieur", fin + "_bord"):
        me.materials.append(matiere(x))
    me.polygons.foreach_set("material_index", MF); me.polygons.foreach_set("use_smooth", [True] * len(F))
    N = np.array(N) @ B.T
    # sens des normales du bord : coherent avec les faces
    k = 0
    for p in me.polygons:
        n = np.array(p.normal)
        for li in p.loop_indices:
            if float(N[li] @ n) < 0:
                N[li] = -N[li]
    me.normals_split_custom_set(N.tolist())
    ob = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def vis_cone(q=0):
    """Vingt vis a empreinte cruciforme sur rondelle cuvette."""
    n = (20, 12)[min(q, 1)]
    v = revolution([(-.02, .30), (.02, .30), (.045, .235), (.05, .205), (.05, 0)], n, "vis_cone")
    if q == 0:
        a, l = .026, .105
        croix = [(a, a), (l, a * .8), (l, -a * .8), (a, -a), (a * .8, -l), (-a * .8, -l), (-a, -a), (-l, -a * .8), (-l, a * .8), (-a, a), (-a * .8, l), (a * .8, l)]
        v = v + revolution([(.045, .195), (.075, .19), (.105, .145)], n, "vis_cone") + extrusion(cercle(0, 0, .145, n), .052, .105, [croix], "vis_cone")
    else:
        v = v + revolution([(.045, .195), (.075, .19), (.105, .145), (.105, 0)], n, "vis_cone")
    p = Piece()
    m = arc_de(C.A_VIS_CONE); a, R, na, nr = (float(x) for x in meridien(m)); inc = math.degrees(math.atan2(nr, na))
    for i, th in enumerate(C.THETA_PLATS):
        for j, d in enumerate(C.VIS_CONE):
            p = p + v.T(rot("Z", th + d) @ tra(R, 0, a) @ rot("Y", inc) @ rot("Z", 37 * i + 71 * j))
    return p


ANGLE_VOILE = 25.5                       # deg apres chaque pale : seul secteur que ni les pieds ni les contrepoids ne balaient de -9,3 a 86,1 deg


def voiles():
    """Cinq voiles noir mat entre les pales, du moyeu a la coque et de la cloison arriere a l'avant des decoupes : sans eux, la vue entrait par une decoupe,
    passait par-dessus le moyeu et ressortait par la voisine ; en photo l'interieur est noir. Un tronc de cone au ras du moyeu ne suffit pas : la corde
    d'une decoupe a l'autre passe entre 5,9 et 8,5 in de l'axe. Jeux : pales et contrepoids .67, moyeu .18, coque .05, cloison arriere .05 [E]."""
    rc = lambda a: float(C.rayon_cone(a)) - C.E_CONE - .10
    q = [(6.50, -2.55), (6.72, -2.74), (7.72, -2.77), (8.02, -2.81), (8.24, -3.01), (8.42, -3.24), (8.62, -3.52), (8.82, -3.79), (9.06, -3.97), (9.42, -4.10), (9.42, -3.00)]
    v = extrusion(q + [(rc(a), a) for a in (-2.90, -2, -1, 0, 1, 2, 2.35)] + [(6.50, 2.35)], -.025, .025, (), "caoutchouc")
    v.uv = [[(.3 * x, .3 * y) for x, y in u] for u in v.uv]        # noir uni : peu de place dans l'atlas, les cinq voiles se superposent
    v = v.T(rot("X", 90))                                          # profil (R, a) dans un plan passant par l'axe
    return somme([v.T(rot("Z", th + ANGLE_VOILE)) for th in C.THETA_PALES])


def cloison_avant():
    """Cloison avant : disque allege qui centre le cone sur le bandeau du cylindre [E], et les voiles interieurs, qui partent avec le cone."""
    a0 = 12.05; j = C.E_CONE + .008; rc = lambda a: float(C.rayon_cone(a)) - j
    re = rc(a0) - .03
    trous = [cercle(0, 0, 3.42, 48)] + [cercle(*polaire(4.58, 22.5 + 45 * i), .62, 20) for i in range(8)]
    p = extrusion(cercle(0, 0, re, 72), a0 - .035, a0 + .035, trous, "alu_brut")
    ail = [(a0 - .035, rc(a0) - .08), (a0 - .035, rc(a0 - .035)), (a0 - .62, rc(a0 - .62)), (a0 - .62, rc(a0 - .62) - .065), (a0 - .10, rc(a0 - .10) - .075)]
    p = p + revolution(ail, 72, "alu_brut", ferme=True, repet=8)
    p = p + revolution([(a0 - .30, 3.36), (a0 - .30, 3.43), (a0 + .30, 3.43), (a0 + .30, 3.36)], 48, "alu_brut", ferme=True, repet=8)
    p = p + revolution([(a0 - .32, 3.225), (a0 - .32, 3.36), (a0 + .32, 3.36), (a0 + .32, 3.225)], 48, "bague_blanche", ferme=True, repet=8)
    for i in range(8):                                             # bords tombes des trous d'allegement
        p = p + tube(-.10, .035, .60, .635, 20, "alu_brut", .01).T(tra(*polaire(4.58, 22.5 + 45 * i), a0))
    return p + voiles()
