# -*- coding: utf-8 -*-
"""Ailes du TBM 960, module « equipement » : nacelle du radar météo (aile gauche), pitots, palette de décrochage (aile droite), sonde de température (gauche), remplissage de carburant,
plaque de mise à la terre, mise à l'air libre, purges, ferrure d'amarrage, marquages. Tout est décrit à la place de l'aile GAUCHE (x > 0) ; groupe AILE (fixe).

Radar : repère local MR = X vers le bout d'aile, Y = normale de l'aile (motif des vis tourné de 7,5 deg), Z = axe du radome vers le nez ; z = 0 au plan des vis, z = -.5 au joint.
L'axe est CABRE de 2,3 deg (nez vers le haut, parallèle à la corde) : mesuré par calage sur F-HEGM (-2,3), sur F-HAHF EBACE vu de côté (-2,2) et par la vue de dessus officielle ; la fiche disait « piqué »."""
import math
import numpy as np
import cotes_aile as G, tolerie as T, formes as F, fonte as c
from cotes_aile import PEAU, uv, mm, pchip
from geo import tessellate_polygon, Vector, Piece, somme, revolution, extrusion, tige, tube, cercle, six_pans, rot, tra, lisse, garde_sens

PI, RAD = math.pi, math.pi / 180


# ================================================================== outils
def norme(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)
def norme_(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def pose(x, a, face, d=0.0):
    """repère posé sur la peau : Z = normale sortante, X = vers l'avant (Y = vers le bout d'aile sur l'extrados, vers l'emplanture sur l'intrados)"""
    return T.reperes(PEAU, uv(x, a, face).reshape(-1, 2), d, (0, 1.0) if face == "h" else (0, -1.0))[0]


class Decale:
    """carte locale posée sur la peau : (X, Y) du repère pose(x, a, face) -> point de la peau, à plat ; sert aux petites embases qui épousent la courbure"""
    def __init__(s, x, a, face): s.o = uv(x, a, face).reshape(2); s.k = np.array([-1.0, 1.0]) if face == "h" else np.array([1.0, -1.0])
    def __call__(s, P): P = np.asarray(P, float).reshape(-1, 2); return s.o + np.stack([P[:, 1] * s.k[0], P[:, 0] * s.k[1]], 1)
    def reperes(s, P, d=0.0): return T.reperes(PEAU, s(P), d, (0, s.k[1]))


def semelle(nom, D, contour, trous=(), d0=-.05, d1=.06, fin="fuselage_ext", biseau=.02, maille=(.9, .9), **k):
    """plaque mince qui épouse la peau : contour et trous en (X, Y) locaux"""
    return T.tole(nom, PEAU, D(contour), [D(t) for t in trous], d0=d0, d1=d1, maille=maille, bord=(.8, .8), biseau=biseau, fin=fin, fin_dos=fin, fin_chant=fin, **k)


def petite_vis(d, n=8, fin="visserie", h=.5):
    """vis à tête ronde, empreinte en creux ; d : diamètre de la tête"""
    r = d / 2; return revolution([(-.015, r), (.30 * d * h, .95 * r), (.42 * d * h, .46 * r), (.16 * d * h, 0)], n, fin, seuil=55)


def croix(l, w, deg=0.0):
    """contour d'une empreinte cruciforme : demi-longueur l, demi-largeur w"""
    k, t = math.cos(deg * RAD), math.sin(deg * RAD); return [(x * k - y * t, x * t + y * k) for x, y in ((l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w))]


def tete(contour, creux_, h, prof, fin="visserie", fond="fond_vis", flancs=()):
    """dessus d'une tête de vis ou d'un poussoir : contour direct à la hauteur h, empreinte en creux, et flancs [(contour, z), ...] du bord vers le bas ; dessous ouvert"""
    C, E = [tuple(q) for q in contour], [tuple(q) for q in creux_]; n, m = len(C), len(E); V = [(x, y, h) for x, y in C] + [(x, y, h) for x, y in E] + [(.82 * x, .82 * y, h - prof) for x, y in E]; FA, U, fi = [], [], []; p = C + E
    def tri(B, dec, fi_, k0):
        q = [z for b in B for z in b]
        for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in B]):
            a, b, d = (q[i] for i in t); g = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
            if abs(g) > 1e-12: t = tuple(t) if g > 0 else tuple(t[::-1]); FA.append(tuple(k0 + i for i in t)); U.append([(q[i][0] + dec, q[i][1]) for i in t]); fi.append(fi_)
    tri([C, E[::-1]], 0, fin, 0); k = {i: n + m - 1 - (i - n) for i in range(n, n + m)}; FA[:] = [tuple(k.get(i, i) for i in t) for t in FA]
    for i in range(m): j = (i + 1) % m; FA.append((n + i, n + j, n + m + j, n + m + i)); U.append([(8 + .05 * i, 0), (8 + .05 * j, 0), (8 + .05 * j, prof), (8 + .05 * i, prof)]); fi.append(fond)      # parois du creux tournees vers l axe : garde_sens garde ce sens, une paroi vue de dos ne serait pas dessinee par le simulateur
    tri([[(.82 * x, .82 * y) for x, y in E]], 12, fond, n + m); haut = list(range(n)); hz = 0.0; prec = [(x, y, h) for x, y in C]
    for Q, z in flancs:
        o = len(V); q3 = [(x, y, z) for x, y in Q]; V += q3; dz = math.dist(prec[0], q3[0]); arc = 0.0
        for i in range(n): j = (i + 1) % n; l = math.dist(q3[i], q3[j]); FA.append((haut[i], o + i, o + j, haut[j])); U.append([(20 + arc, hz), (20 + arc, hz + dz), (20 + arc + l, hz + dz), (20 + arc + l, hz)]); fi.append(fin); arc += l
        haut = list(range(o, o + n)); hz += dz; prec = q3
    return Piece().ajoute(V, FA, U, fi)


def vis_ronde_croix(d=.44, n=12, fin="visserie"):
    """vis à tête ronde et empreinte cruciforme"""
    r = d / 2; h = .30 * d; R = lambda k: cercle(0, 0, k * r, n); return tete(R(.62), croix(.42 * r, .115 * r), h, .07, fin, flancs=[(R(.90), .60 * h), (R(.985), -.03)])


def vis_plate(d=.31, n=12, h=.012, fin="visserie", deg=0.0):
    """vis fraisée affleurante, empreinte cruciforme ; la surface n'est pas percée dessous : le fond sombre du creux reste .003 in au-dessus d'elle, sinon la croix montrerait la peinture"""
    r = d / 2; return tete(cercle(0, 0, .90 * r, n), croix(.60 * r, .15 * r, deg), h, h - .003, fin, flancs=[(cercle(0, 0, r, n), -.012)])


def vis_rase(d=.26, n=9, h=.004, fin="vis_peinte", fond="gris_radiateur"):
    """vis fraisée peinte vue de dessus : un disque au ras de la surface et sa croix, 11 triangles ; le même dessin que les vis des plaques de visite"""
    r = d / 2; V = [(r * math.cos(q), r * math.sin(q), h) for q in np.linspace(0, 2 * PI, n + 1)[:-1]]; FA = [tuple(range(n))]; U = [[(x, y) for x, y, _ in V]]; fi = [fin]
    for k, (a, b) in enumerate(((.55 * r, .14 * r), (.14 * r, .55 * r))): o = len(V); z = h + .0012 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; FA.append((o, o + 1, o + 2, o + 3)); U.append([(3 + q[0], q[1]) for q in V[-4:]]); fi.append(fond)
    return garde_sens(Piece().ajoute(V, FA, U, fi))


def vis_coupelle():
    """la vis à coupelle de 15 mm des boudins, avec un bord qui descend sous la surface : elle tient les flancs de la queue du radar [M] F-HEGM 5760 px : .59 in, anneau gris, tête bronze"""
    n, m = 20, 12; V = [(r * math.cos(q), r * math.sin(q), z) for r, z, k in ((.297, -.05, n), (.293, .018, n), (.192, .003, m), (.172, .008, m)) for q in np.linspace(0, 2 * PI, k + 1)[:-1]]; FA = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; i = j = 0
    while i < n or j < m:      # couronne de 20 points dehors, 12 dedans
        if j == m or (i < n and (i + .5) / n <= (j + .5) / m): FA.append((n + i, n + (i + 1) % n, 2 * n + j % m)); i += 1
        else: FA.append((n + i % n, 2 * n + (j + 1) % m, 2 * n + j)); j += 1
    fi = ["soute_gris"] * len(FA) + ["fond_vis", "acier_aube"]; FA += [tuple(range(2 * n, 2 * n + m)), tuple(range(2 * n + m, 2 * n + 2 * m))]
    for k, (a, b) in enumerate(((.105, .026), (.026, .105))): o = len(V); z = .0092 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; FA.append((o, o + 1, o + 2, o + 3)); fi.append("fond_vis")
    return garde_sens(Piece().ajoute(V, FA, [[(V[i][0] + (0 if f_ != "fond_vis" else 2) + (4 * V[i][2] if V[i][2] < 0 else 0), V[i][1]) for i in f] for f, f_ in zip(FA, fi)], fi))


def assise(M, p, r):
    """remonte la pose d'une vis jusqu'à la surface maillée de l'objet p (coque de c.coule, déjà en mètres et axes de Blender) qui la porte : la coque allégée s'écarte de .01 in de la forme exacte et boucherait le creux de la vis"""
    from mathutils.bvhtree import BVHTree
    b = BVHTree.FromPolygons([(v.co.x / .0254, v.co.z / .0254, -v.co.y / .0254) for v in p.data.vertices], [tuple(f.vertices) for f in p.data.polygons]); h = []
    for k in (0, .5, 1):
        for q in np.linspace(0, 2 * PI, 12, endpoint=False):
            t = b.ray_cast(Vector((M @ np.array([k * r * math.cos(q), k * r * math.sin(q), .5, 1.0]))[:3]), Vector(-np.asarray(M)[:3, 2]), 1.0)
            if t[0] is not None: h.append(.5 - t[3])
    return M @ tra(0, 0, max(h) if h else 0.0)


def _i(a, b, r): return np.maximum(a, b) if r <= 0 else np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))
def _u(a, b, r): return np.maximum(r, np.minimum(a, b)) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))      # r : tableau permis


# ================================================================== RADAR
RD = G.RADAR; X0, RR = RD["x"], RD["r"]; RC = RR - .03; AX_Y = -4.26; CABRE = 2.3 * RAD; ROULIS = 7.5 * RAD; Z_JOINT = -.5      # AX_Y [M] F-HEGM -4,26 ; le plan des vis RD["vis"] est à 2,2 in devant le bord d'attaque [M] EBACE 554, N694PB
UR = np.array([0.0, math.sin(CABRE), math.cos(CABRE)]); NR = np.array([0.0, math.cos(CABRE), -math.sin(CABRE)]); OR = np.array([X0, AX_Y, RD["vis"]])
_e = np.array([-math.sin(ROULIS), math.cos(ROULIS), 0.0]); EY = norme(_e - (_e @ UR) * UR); EX = np.cross(EY, UR); MR = np.eye(4); MR[:3, 0], MR[:3, 1], MR[:3, 2], MR[:3, 3] = EX, EY, UR, OR
A_FENTE = -143.95                                                              # fente entre le corps et la queue [M] EBACE 554, F-HEGM ; vis .5 in derrière
A_QUEUE = -153.9                                                               # bout de queue [M] -153 (EBACE 554), -154,2 (F-HEGM), -155,5 (N850BN)
def y_ba(x): return -3.42 + .1135 * (np.asarray(x, float) - 178.0)               # ligne la plus en avant du bord d'attaque
def local(P): return (np.asarray(P, float) - OR) @ MR[:3, :3]                    # H -> repère du radar
def monde(L): return OR + np.asarray(L, float) @ MR[:3, :3].T


class ChampAile:
    """distance signée à la peau (négative dedans) autour du radar : sections exactes tous les 4 in, rangées dans des tables"""
    def __init__(s, x0=168.0, x1=188.0, n=6, pas=.07):
        s.X = np.linspace(x0, x1, n); s.pas = pas; s.a = np.arange(-30.0, 4.0 + pas, pas); s.y = np.arange(-11.0, 8.0 + pas, pas); A, Y = np.meshgrid(s.a, s.y, indexing="ij"); Q = np.stack([A.ravel(), Y.ravel()], 1); v = np.r_[-np.geomspace(35, .06, 80), 0.0, np.geomspace(.06, 35, 80)]; t = []
        for x in s.X: P = PEAU.point(np.stack([np.full(len(v), -x), v], 1)); t.append(c._polygone(np.stack([P[:, 2] - float(G.a_ba(x)), P[:, 1] - float(y_ba(x))], 1))(Q).reshape(A.shape))
        s.T = np.stack(t).astype(np.float32)

    def __call__(s, P):
        x = P[:, 0]; g = [(x - s.X[0]) / (s.X[1] - s.X[0]), (P[:, 2] - G.a_ba(x) - s.a[0]) / s.pas, (P[:, 1] - y_ba(x) - s.y[0]) / s.pas]; i, u = [], []
        for q, n in zip(g, s.T.shape): j = np.clip(q.astype(int), 0, n - 2); i.append(j); u.append(np.clip(q - j, 0, 1))
        r = 0
        for a in (0, 1):
            for b in (0, 1):
                for d in (0, 1): r = r + s.T[i[0] + a, i[1] + b, i[2] + d] * (u[0] if a else 1 - u[0]) * (u[1] if b else 1 - u[1]) * (u[2] if d else 1 - u[2])
        return r * .9935


_AILE = []
def aile(P):
    if not _AILE: _AILE.append(ChampAile())
    return _AILE[0](P)


def table(L):
    """points (a, valeur) -> fonction rapide de a"""
    L = sorted(L); A, V = np.array(L, float).T; f = pchip(A, V); g = np.arange(A[0], A[-1] + .02, .02); v = f(g); return lambda a: np.interp(a, g, v)


# corps du dessous : sous la ligne h = -E, |s/B|^p + |y/(D-E)|^p = 1 ; rond à l'anneau, en carène arrondie à la queue. D, E, p ajustés sur la silhouette basse d'EBACE 554 et F-HEGM et sur la courbe de la fente [M] +-.05 in
_D = table([(-157, 2.06), (-153.6, 2.08), (-152, 2.51), (-150, 3.26), (-147, 4.10), (-143.7, 4.80), (-140, 5.36), (-136.5, 5.75), (-133, 5.96), (-130.3, RC), (-124, RC)])
_E = table([(-157, 1.67), (-153.6, 1.67), (-148, 1.15), (-143.7, .60), (-139, .31), (-134, 0), (-130, 0), (-124, 0)])
_P = table([(-157, 1.28), (-152, 1.32), (-147, 1.50), (-143.7, 1.67), (-139, 1.78), (-135, 1.86), (-131.5, 2), (-124, 2)])
_B = table([(-157, .05), (-154.02, .05), (-153.9, .62), (-153.6, 1.05), (-153.0, 1.50), (-151.4, 2.20), (-149.2, 2.95), (-146.5, 3.76), (-144, 4.42), (-141.5, 4.85), (-139, 5.18), (-136.5, 5.48), (-134, 5.76), (-131.8, 5.88), (-130.5, RC), (-124, RC)])


def nacelle(P):
    """champ du corps du dessous (sans l'aile)"""
    w = P - OR; z = w @ UR; h = w @ NR; s = P[:, 0] - X0; a = OR[2] + z; B, D, E, p = _B(a), _D(a), _E(a), _P(a); y = h + E; bas = y < 0; r = np.where(bas, D - E, RC + E); p = np.where(bas, p, 2.0); u, v = np.abs(s) / B, np.abs(y) / r
    n = np.maximum((u ** p + v ** p) ** (1 / p), 1e-6); g = n ** (1 - p) * np.hypot(u ** (p - 1) / B, v ** (p - 1) / r); return _i((n - 1) / np.maximum(g, .05), A_QUEUE - a, .22)


# capot du dessus : le cylindre du radome prolongé tout droit, qui sort de l'extrados en langue ; bout franc de 2 in [M] F-HEGM, N694PB, TBM 980 AOPA ; [O] vue de dessus officielle
_BAISSE = table([(-16.5, .24), (-14.2, .10), (-13, .068), (-12, .048), (-11, .026), (-9.8, 0), (9, 0)])      # la crête s'abaisse à peine au bout, en fonction de z [M] ligne d'horizon de F-HEGM, à .01 in près
_EP = table([(-146, .040), (-135.9, .040), (-135.5, .0), (-135.2, -.5), (-124, -.5)])                    # semelle au-dessus de la peau : la langue seulement
_CONGE = table([(-146, .04), (-139, .05), (-137.5, .10), (-136.5, .20), (-135.6, .30), (-135.1, .04), (-124, .04)])      # petit au bout : un grand congé gonfle la langue là où elle rase la peau
EMPREINTE = np.array([(7.0, -126.0), (7.0, -134.6), (4.6, -135.1), (3.60, -135.4), (3.02, -136.3), (2.47, -137.3), (1.92, -138.4), (1.46, -139.7), (1.25, -141.0), (1.12, -142.3), (1.02, -143.1), (.75, -143.42), (0, -143.46),
                      (-.70, -143.42), (-.95, -143.1), (-1.03, -142.3), (-1.16, -141.0), (-1.38, -139.7), (-1.82, -138.4), (-2.34, -137.3), (-2.87, -136.3), (-3.44, -135.4), (-4.6, -135.1), (-7.0, -134.6), (-7.0, -126.0)])      # (X local, a) ; bord extérieur [M] F-HEGM, à .05 in près ; côté emplanture [E] d'après le TBM 980 en vol


def _courbe(E, tol=.008, lmax=1.3):
    """mêmes points mesurés, reliés par une courbe (cubique le long du contour) au lieu de segments ; les trois points de chaque bout, cachés dans le bord d'attaque, ne bougent pas"""
    M = E[3:-3]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))]; t = np.linspace(0, s[-1], 900); P = np.stack([pchip(s, M[:, 0])(t), 0 * t, pchip(s, M[:, 1])(t)], 1); return np.concatenate([E[:3], P[stations(P, tol, lmax)][:, [0, 2]], E[-3:]])


def au_ras(X, a):
    """x (H) du point de l'extrados situé à l'écart local X et à la station a"""
    x = X0 + X * EX[0]
    for _ in range(6): x = X0 + X * EX[0] + local(np.stack([x, G.y_haut(x, a), a], 1))[:, 1] * EY[0]
    return x


_couture = lambda z: np.interp(z, [-1.05, -.55], [1.27, 1.52])                  # hauteur locale Y du bas du capot : coin rabattu contre l'anneau [M] F-HEGM


def _seam(L): return _couture(L[:, 2]) - L[:, 1]                                 # > 0 sous la couture
def _joint(L): return L[:, 2] - Z_JOINT                                          # > 0 devant le joint


def coque_haute(P):
    a = P[:, 2]; L = local(P); w = aile(P); cy = np.hypot(L[:, 0], L[:, 1] + _BAISSE(L[:, 2])) - RC; d = _u(cy, w - _EP(a), _CONGE(a)); e = c._polygone(EMPREINTE)(np.stack([L[:, 0], a], 1)); d = _i(d, _i(e, _seam(L) * .97, .06), .018); d = _i(d, _joint(L), .02)
    return np.maximum(d, -.10 - w)


def corps_bas(P): L = local(P); s = _seam(L); return np.maximum(_i(_i(np.maximum(nacelle(P) + .018 * np.clip(1 - s / .10, 0, 1), -.03 - s), _joint(L), .02), A_FENTE + .020 - P[:, 2], .015), -.08 - aile(P))      # le haut du corps passe .018 in sous le capot : arête nette au lieu de deux peaux confondues
def queue_bas(P): return np.maximum(_i(nacelle(P), P[:, 2] - (A_FENTE - .020), .015), -.08 - aile(P))


# --- oreilles : deux facettes minces qui partent d'un pli sur le cylindre et passent au-dessus du bord d'attaque sans le toucher
# bord libre [M] courbe ajustée sur quatre photos calées (F-HEGM, EBACE 554, N694PB, TBM 980 AOPA), écart 0,01 à 0,3 in ; repère du radar
_BORD = np.array([(6.80, 1.28, -.98), (6.66, 1.83, -1.44), (6.52, 2.36, -1.91), (6.37, 2.87, -2.42), (6.22, 3.34, -2.95), (6.07, 3.76, -3.53), (5.91, 4.15, -4.13), (5.72, 4.48, -4.75), (5.50, 4.78, -5.39), (5.27, 5.05, -6.04), (5.19, 5.14, -6.27)])
_PLI = np.array([(77, -1.42), (71, -1.76), (66, -2.08), (61, -2.44), (56, -2.86), (50, -3.40), (44, -4.03), (38, -4.68), (33.5, -5.22), (29.5, -5.65)])                # pli : angle depuis Y (degrés) et z [M] F-HEGM, N694PB et TBM 980, +-.2 in
_LIGNE = np.array([(59, -1.32), (52, -2.03), (45.5, -2.70), (39.5, -3.36), (33, -4.08), (27, -4.80), (21, -5.43), (15, -5.98)])                                            # filet en relief, devant le pli [M] mêmes photos ; [E] nature et relief
EP_OREILLE, DEDANS = .105, .16


def _fin(L, t):      # courbe régulière par des points, t de 0 à 1
    q = np.linspace(0, 1, len(L)); return np.stack([pchip(q, L[:, i])(np.asarray(t, float)) for i in range(L.shape[1])], -1)


def _sur_cyl(phi, z, r=RC): f = np.radians(phi); return np.stack([r * np.sin(f), r * np.cos(f) - _BAISSE(z), z], -1)


def oreilles():
    """les deux oreilles (coques fermées de .105 in, coins et bord arrondis) et leurs filets ; normales exactes"""
    V, FA, NO, UV = [], [], [], []; lb = float(np.linalg.norm(np.diff(_BORD, axis=0), axis=1).sum()); rb, ra, bi = .24, .17, .034
    T_ = np.r_[rb * (1 - np.cos(np.linspace(0, PI / 2, 4))) / lb, np.linspace(.12, .89, 7), 1 - ra * (1 - np.cos(np.linspace(PI / 2, 0, 3))) / lb]; m = 2
    pli = lambda t: _sur_cyl(*np.moveaxis(_fin(_PLI, t), -1, 0)); bord = lambda t: _fin(_BORD, t)
    def S(t, w): t, w = np.broadcast_arrays(np.asarray(t, float), np.asarray(w, float)); p, b = pli(t), bord(t); return p + w[..., None] * (b - p)
    def N(t, w): h = 2e-3; t, w = np.broadcast_arrays(np.asarray(t, float), np.asarray(w, float)); a = S(np.clip(t + h, 0, 1), w) - S(np.clip(t - h, 0, 1), w); b = S(t, w + h) - S(t, w - h); n = np.cross(a, b); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * np.sign((n @ np.array([0, .8, .6])))[..., None]
    larg = np.linalg.norm(bord(T_) - pli(T_), axis=1)
    def wmax(r0):      # recul du bord dans les deux coins, plus r0 tout autour
        u, v = T_ * lb, (1 - T_) * lb; k = np.where(u < rb, rb - np.sqrt(np.maximum(rb ** 2 - (rb - u) ** 2, 0)), 0) + np.where(v < ra, ra - np.sqrt(np.maximum(ra ** 2 - (ra - v) ** 2, 0)), 0); return 1 - (k + r0) / larg
    def nappe(r0, d):      # sommets d'une face : rangées t, colonnes w ; r0 = retrait du bord, d = enfoncement sous la face
        t = r0 / lb + T_ * (1 - 2 * r0 / lb); W = wmax(r0); w = -DEDANS / larg; g = np.concatenate([w[:, None], (W[:, None] * np.arange(1, m + 1)[None] / m)], 1); tt = np.repeat(t[:, None], m + 1, 1); return S(tt, g) - d * N(tt, np.maximum(g, 0)), N(tt, np.maximum(g, 0)), np.stack([tt * lb, g * larg[:, None]], -1)
    A, NA, UA = nappe(bi, 0.0); B, NB, UB = nappe(0.0, bi); C, NC, UC = nappe(0.0, EP_OREILLE - bi); D, ND, UD = nappe(bi, EP_OREILLE); n = len(T_); tour = [(0, j) for j in range(m + 1)] + [(i, m) for i in range(1, n)] + [(n - 1, j) for j in range(m - 1, -1, -1)]
    I = tuple(np.array(tour).T); Bt = B[I]; tg = np.gradient(Bt, axis=0); tg[m] = Bt[m + 1] - Bt[m - 1]; O = np.cross(tg, NB[I]); O /= np.linalg.norm(O, axis=1, keepdims=True); O *= np.sign(((Bt - S(.5, .45)) * O).sum(1).mean())
    for sg in (1, -1):
        mi = np.array([sg, 1, 1.0])
        def met(P, F_, Nc, U):      # P (k, 3) local, F_ faces, Nc normales par coin, U uv par coin
            o = sum(len(x) for x in V); V.append(monde(P * mi)); R = MR[:3, :3].T
            for f, q, u in zip(F_, Nc, U):
                f, q, u = list(f), [np.asarray(x) * mi @ R for x in q], list(u)
                a, b, d = (V[-1][i] for i in f[:3]); g = np.cross(b - a, d - a)
                if g @ sum(q) < 0: f, q, u = f[::-1], q[::-1], u[::-1]
                FA.append(tuple(o + i for i in f)); NO.extend(q); UV.extend(u)
        dec = 40 * (sg > 0); ix = lambda i, j: i * (m + 1) + j; Q = [(ix(i, j), ix(i, j + 1), ix(i + 1, j + 1), ix(i + 1, j)) for i in range(n - 1) for j in range(m)]
        for P, Nn, U, s_, du in ((A, NA, UA, 1, 0), (D, ND, UD, -1, 14)): p, nn, uu = P.reshape(-1, 3), s_ * Nn.reshape(-1, 3), U.reshape(-1, 2) + [dec + du, 0]; met(p, Q, [[nn[i] for i in q] for q in Q], [[uu[i] for i in q] for q in Q])
        k = len(tour); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Bt, axis=0), axis=1))]; H_ = [(A[I], NA[I], 0), (B[I], O, .05), (C[I], O, .05 + EP_OREILLE - 2 * bi), (D[I], -ND[I], .1 + EP_OREILLE - 2 * bi)]; P = np.concatenate([h[0] for h in H_]); q, nn, uu = [], [], []
        for r in range(3):
            for i in range(k - 1): q.append((r * k + i, r * k + i + 1, (r + 1) * k + i + 1, (r + 1) * k + i)); nn.append([H_[r][1][i], H_[r][1][i + 1], H_[r + 1][1][i + 1], H_[r + 1][1][i]]); uu.append([(dec + 28 + L_[i], H_[r][2]), (dec + 28 + L_[i + 1], H_[r][2]), (dec + 28 + L_[i + 1], H_[r + 1][2]), (dec + 28 + L_[i], H_[r + 1][2])])
        met(P, q, nn, uu); J = [(i * 1, i + 1, n + i + 1, n + i) for i in range(n - 1)]; P = np.concatenate([A[:, 0], D[:, 0]]); g = np.array([-.8, -.6, 0]); met(P, J, [[g] * 4 for _ in J], [[(dec + 28 + i, 2), (dec + 29 + i, 2), (dec + 29 + i, 2.2), (dec + 28 + i, 2.2)] for i in range(n - 1)]); e0 = [A[0, 0], B[0, 0], C[0, 0], D[0, 0]]; e1 = [A[-1, 0], B[-1, 0], C[-1, 0], D[-1, 0]]
        for e_, g in ((e0, (0, -.6, .8)), (e1, (0, .6, -.8))): met(np.array(e_), [(0, 1, 2, 3)], [[np.array(g, float)] * 4], [[(dec + 30, 3), (dec + 30, 3.05), (dec + 30.1, 3.05), (dec + 30.1, 3)]])
        # filet en relief
        nb = 12; t = np.linspace(0, 1, nb); q = _fin(_LIGNE, t); p = _sur_cyl(q[:, 0], q[:, 1]); nr = np.stack([np.sin(np.radians(q[:, 0])), np.cos(np.radians(q[:, 0])), 0 * t], 1); tg = np.gradient(p, axis=0); tr = np.cross(nr, tg); tr /= np.linalg.norm(tr, axis=1, keepdims=True); k = np.minimum(1, np.minimum(t, 1 - t) / .10); ha = .034 * np.sqrt(k) - .004 * (k <= 0)
        prof = [(-.066, -.035 * np.ones(nb)), (-.034, ha), (.034, ha), (.066, -.035 * np.ones(nb))]; P = np.concatenate([p + e_ * tr + h_[:, None] * nr for e_, h_ in prof]); lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q, nn, uu = [], [], []; nv = [-tr, norme_(nr - .55 * tr), norme_(nr + .55 * tr), tr]
        for r in range(4):
            r2 = (r + 1) % 4
            for i in range(nb - 1): q.append((r * nb + i, r * nb + i + 1, r2 * nb + i + 1, r2 * nb + i)); nn.append([nv[r][i], nv[r][i + 1], nv[r2][i + 1], nv[r2][i]] if r < 3 else [-nr[i], -nr[i + 1], -nr[i + 1], -nr[i]]); uu.append([(dec + 28 + lg[i], 5 + .1 * r), (dec + 28 + lg[i + 1], 5 + .1 * r), (dec + 28 + lg[i + 1], 5.1 + .1 * r), (dec + 28 + lg[i], 5.1 + .1 * r)])
        for i, s_ in ((0, -1), (nb - 1, 1)): q.append(tuple(r * nb + i for r in range(4))); nn.append([s_ * norme(tg[i])] * 4); uu.append([(dec + 45, 5), (dec + 45.05, 5), (dec + 45.05, 5.1), (dec + 45, 5.1)])
        met(P, q, nn, uu)
    V, inv = np.unique(np.round(np.concatenate(V), 4), axis=0, return_inverse=True); inv = inv.ravel(); FA = [tuple(int(inv[i]) for i in f) for f in FA]      # sommets communs soudés
    return T._objet("EQ_RADAR_OREILLES", V, FA, np.array(NO), np.array(UV, float), ["fuselage_ext"] * len(FA))


def contour_mastic(h=0.0, n=421):
    """ligne (u, v) où le corps rencontre la peau levée de h : de l'extrados côté emplanture (sous l'oreille), autour de la queue, à l'extrados côté bout d'aile"""
    ce = np.array([-X0, 8.0]); v0, u0 = -4.9, 4.3; A = np.linspace(math.atan2(v0 - 8.0, u0), PI + math.atan2(8.0 - v0, u0), n); d = np.stack([np.cos(A), np.sin(A)], 1); t = np.linspace(.5, 24, 471); L = []; h = np.broadcast_to(h, n)
    for q, h_ in zip(d, h): X = PEAU.point(ce + t[:, None] * q, np.full(len(t), h_)); f = nacelle(X); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0))[0][-1]; k = f[i] / (f[i] - f[i + 1]); L.append(ce + (t[i] + k * (t[i + 1] - t[i])) * q)
    return np.array(L)


def stations(P, tol, dmax):
    """indices des points à garder d'une ligne 3D : écart à la corde au plus tol, pas au plus dmax"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; G = [(0, len(P) - 1)]; K = {0, len(P) - 1}
    while G:
        a, b = G.pop()
        if b - a < 2: continue
        t = norme(P[b] - P[a]); d = P[a:b + 1] - P[a]; e = np.linalg.norm(d - (d @ t)[:, None] * t, axis=1); i = a + int(e.argmax())
        if e.max() <= tol:
            if s[b] - s[a] <= dmax: continue
            i = int(np.clip(np.searchsorted(s, (s[a] + s[b]) / 2), a + 1, b - 1))
        K.add(i); G += [(a, i), (i, b)]
    return np.array(sorted(K))


EMPREINTE = _courbe(EMPREINTE)


def cordon():
    """congé de mastic : .17 in sur le flanc du corps, .11 in sur la peau, plus fin au bout de la queue [M] EBACE 554, F-HEGM ; rend la nappe et la ligne de contact"""
    # hauteur H lissée le long de la ligne : au bout coupé de la queue elle passait d'un coup de .02 à .09 in et le cordon y faisait une épine
    C = contour_mastic(); k = np.interp(C[:, 1], [-4, -1, 17, 21], [.6, 1, 1, .55]); H = .17 * k; e = np.linalg.norm(contour_mastic(H) - C, axis=1); H = H * np.minimum(1, .10 / np.maximum(e, 1e-6)); H = np.array([H[max(0, q - 2):q + 3].min() for q in range(len(H))]); H = np.convolve(np.pad(H, 3, mode="edge"), np.array([1, 2, 3, 4, 3, 2, 1]) / 16, "valid"); C1 = contour_mastic(H); i = stations(PEAU.point(C1, H), .010, 1.5); t = np.gradient(C, axis=0); N = np.stack([t[:, 1], -t[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(((C - [-X0, 8.0]) * N).sum(1).mean()); lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; N = np.stack([(np.exp(-.5 * ((lg - q) / .30) ** 2)[:, None] * np.gradient(lg)[:, None] * N).sum(0) for q in lg]); N /= np.linalg.norm(N, axis=1, keepdims=True)      # directions adoucies : le bout de la queue a deux coins
    k, H, C, C1, N, m = k[i, None], H[i], C[i], C1[i], N[i], len(i); o = np.ones(m)
    Q = C1 - .08 * N; z = np.linspace(0, .4, 81); de = np.stack([nacelle(PEAU.point(Q, q * o)) for q in z]) < 0; z = np.where(de.all(0), .4, z[np.argmin(de, 0)])      # hauteur du corps au droit du dernier rang : le cordon y rentre et n'en ressort nulle part, meme au coin de la queue
    V = np.concatenate([PEAU.point(C + .11 * k * N, -.006 * o), PEAU.point(C + .070 * k * N, np.minimum(.042 * k[:, 0], .45 * H)), PEAU.point(.45 * C + .55 * C1 + .042 * k * N, .58 * H), PEAU.point(Q, np.minimum(1.06 * H, z - .02))]); L = T.longueur(C, False); FA, U = [], []
    for r in range(3):
        for j in range(m - 1): FA.append((r * m + j, r * m + j + 1, (r + 1) * m + j + 1, (r + 1) * m + j)); U.append([(L[j], .1 * r), (L[j + 1], .1 * r), (L[j + 1], .1 * r + .1), (L[j], .1 * r + .1)])
    q = [V[b] for b in FA[m // 2][:3]]; ext = PEAU.normale(C[m // 2][None])[0]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ ext < 0: FA = [f[::-1] for f in FA]; U = [u[::-1] for u in U]
    # gris moyen, .29 fois la peinture, jusqu'à 1,0 in derrière la fente ; au-delà la queue démontable ne montre qu'un trait noir [M] F-HEGM ; [P] N850BN : trait deux fois plus contrasté à la queue
    ac = PEAU.point(C)[:, 2]; fi = ["garniture_grise" if min(ac[j], ac[j + 1]) > A_FENTE - 1.0 else "joint_noir" for r in range(3) for j in range(m - 1)]
    p = Piece(); p.ajoute(V, FA, U, fi); return garde_sens(lisse(p, 80)), C


def lisere(P):
    """filet de mastic de 2 mm au bord de la langue : pied sur la peau, arête, puis retour sous la surface du capot ; aminci aux deux bouts. Bande ouverte : son envers est dans le capot"""
    t = np.gradient(P, axis=0); N = np.stack([t[:, 1], -t[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(((P - uv(X0, -139.5, "h").reshape(2)) * N).sum(1).mean()); L = T.longueur(P, False); k = np.minimum(1, .35 + 1.3 * np.minimum(L, L[-1] - L)); o = np.ones(len(P)); m = len(P); FA, U = [], []
    V = np.concatenate([PEAU.point(P + (.070 * k)[:, None] * N, -.008 * o), PEAU.point(P + (.040 * k)[:, None] * N, .046 * k), PEAU.point(P - .035 * N, .026 * k)])
    for r in range(2):
        for j in range(m - 1): FA.append((r * m + j, r * m + j + 1, (r + 1) * m + j + 1, (r + 1) * m + j)); U.append([(L[j], .06 * r), (L[j + 1], .06 * r), (L[j + 1], .06 * r + .06), (L[j], .06 * r + .06)])
    q = [V[b] for b in FA[m + m // 2][:3]]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ PEAU.normale(P[m // 2][None])[0] < 0: FA = [f[::-1] for f in FA]; U = [u[::-1] for u in U]
    p = Piece(); p.ajoute(V, FA, U, "mastic_noir"); return garde_sens(lisse(p, 80))


def sur_corps(y, a, cote):
    """point du flanc du corps à la hauteur y, à la station a (cote = +1 bout d'aile, -1 emplanture), et sa normale"""
    x = X0 + cote * np.linspace(.2, 7, 400); P = np.stack([x, np.full(400, y), np.full(400, a)], 1); f = nacelle(P); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0))[0][-1]; k = f[i] / (f[i] - f[i + 1]); p = P[i] + k * (P[i + 1] - P[i]); return p, c.gradient(nacelle, p[None])[0]


# --- radome : génératrice (abscisse curviligne depuis le plan des vis) ; 24 anneaux entre lesquels la pente tourne chaque fois de 3,75 deg : serrés au nez, larges au raccord, la silhouette ne montre aucun pan
_b = np.r_[np.arctan(11.1 / RR * np.tan(np.linspace(0, PI / 2, 25)[:-1])), PI / 2]; _bf = np.linspace(0, PI / 2, 2001); _ell = lambda b: np.stack([RD["cylindre"] + 11.1 * np.sin(b), RR * np.cos(b)], -1); _gf = np.vstack([[[Z_JOINT, RR]], _ell(_bf)]); _gs = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_gf, axis=0), axis=1))] + Z_JOINT
def generatrice(v): return np.stack([np.interp(v, _gs, _gf[:, 0]), np.interp(v, _gs, _gf[:, 1])], -1)


def carte_radome(phi):
    """carte d'une bande : u = travers (vers phi croissant), v = le long de la génératrice depuis le plan des vis ; phi compté de Y local vers X local"""
    def point(u, v): q = generatrice(v); f = phi - u / np.maximum(q[:, 1], .5); P = np.stack([q[:, 1] * np.sin(f), q[:, 1] * np.cos(f), q[:, 0]], 1); return P @ MR[:3, :3].T + MR[:3, 3]
    def normale(u, v): e = .02; q0, q1 = generatrice(v - e), generatrice(v + e); t = (q1 - q0) / np.linalg.norm(q1 - q0, axis=1, keepdims=True); q = generatrice(v); f = phi - u / np.maximum(q[:, 1], .5); N = np.stack([t[:, 0] * np.sin(f), t[:, 0] * np.cos(f), -t[:, 1]], 1); return N @ MR[:3, :3].T
    return T.CarteFonction(point, normale)


V_BANDE = (-.02, 13.35)                                                        # les bandes finissent 8 cm avant le nez (axe)
_LAT = np.array([-.185, -.172, -.148, .148, .172, .185]); _HAUT = np.array([-.02, .017, .004, .004, .017, -.02])


def bandes():
    """quatre parafoudres : ruban noir à bords relevés, points métalliques au fond"""
    p, pts = Piece(), Piece(); rang = np.array([2.5] + [q for q in np.interp(_b, _bf, _gs[1:]) if q < V_BANDE[1] - .3]); V = np.r_[V_BANDE[0], rang, V_BANDE[1] - np.array([.20, .10, .03, 0])]; W = np.r_[np.ones(len(V) - 3), .86, .55, .20]; n, m = len(V), len(_LAT)
    for k in (1, 3, 5, 7):
        C = carte_radome(k * PI / 4); P = np.stack([(_LAT[None] * W[:, None]).ravel(), np.repeat(V, m)], 1); X = C.point(P, np.tile(_HAUT, n)); FA, U = [], []
        for i in range(n - 1):
            for j in range(m - 1): q = (i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j); FA.append(q); U.append([(40 * k + _LAT[r % m], V[r // m]) for r in q])
        p.ajoute(X, FA, U, "antenne_noire"); v = np.arange(.36, V_BANDE[1] - .12, .1385); r = .062; A = 2 * PI * np.arange(5) / 5; B = np.concatenate([np.stack([r * np.sin(A), q + r * np.cos(A)], 1) for q in v]); X = C.point(B, .017); FA, U = [], []      # pastilles à .013 in du fond
        for i in range(len(v)): q = tuple(5 * i + j for j in range(4, -1, -1)); FA.append(q); U.append([(40 * k + B[r_][0], B[r_][1]) for r_ in q])
        pts.ajoute(X, FA, U, "inox_poli")
    return garde_sens(p), garde_sens(lisse(pts, 60))


def radar():
    prof = [(Z_JOINT - .02, 0), (Z_JOINT - .02, RR - .07), (Z_JOINT + .006, RR - .050), (Z_JOINT + .125, RR - .050), (Z_JOINT + .125, RR - .020), (Z_JOINT + .150, RR)] + [tuple(q) for q in _ell(_b)[:-1]] + [(RD["cylindre"] + 11.1, 0.0)]; fins = ["antenne_noire", "joint_blanc", "joint_blanc", "alu_brosse", "alu_brosse"] + ["noir_brillant"] * (len(prof) - 6)      # noir brillant : reflets nets du sol et du soleil [P] F-HEGM, F-HAHF
    R = revolution(prof, 64, "noir_brillant", fins=fins, ang0=0.0).T(MR); rub, pts = bandes(); L = []
    for k in range(8): f = k * PI / 4; n = EX * math.sin(f) + EY * math.cos(f); L.append(F.repere(OR + n * (RR - .004), n, UR) @ rot("Z", 23.0 * k + 11))
    vis = garde_sens(T.seme(vis_ronde_croix(.44, 10), L)); vis.angle = 50.0
    haut = c.coule(coque_haute, (170.9, -5.4, -144.0), (185.1, 2.2, -129.4), "EQ_RADAR_COLLIER", triangles=850, fin="fuselage_ext", pas=.054); ore = oreilles()
    bas = c.coule(corps_bas, (171.6, -10.8, -144.2), (184.5, -1.0, -129.3), "EQ_RADAR_CORPS", triangles=800, fin="fuselage_ext", pas=.07)
    que = c.coule(queue_bas, (172.6, -9.8, -154.4), (183.6, -5.0, -143.6), "EQ_RADAR_QUEUE", triangles=500, fin="fuselage_ext", pas=.05)
    mas, C = cordon()
    E = EMPREINTE[3:-3]; X = np.stack([au_ras(E[:, 0], E[:, 1]), E[:, 1]], 1); lis = lisere(uv(X[:, 0], X[:, 1], "h"))
    # vis fraisées : deux derrière la fente, deux au bout de la queue, deux sur la peau du bord d'attaque à côté des oreilles
    Mv = []; av = A_FENTE - .51
    for s in (1, -1):
        q = C[np.argmin(np.where(((C[:, 0] + X0) * -s > 0) & (C[:, 1] > 2), np.abs(PEAU.point(C)[:, 2] - av), 99))]; y = PEAU.point(q[None])[0, 1] - .64; p, n = sur_corps(y, av, s); Mv.append(F.repere(p, n, (0, 0, 1)) @ rot("Z", 30 + 20 * s))
    gros = T.seme(vis_coupelle(), [assise(q, que, .20) for q in Mv]); Mb = []      # vis à coupelle de .59 in, comme aux boudins [M] F-HEGM
    X = PEAU.point(C); av2 = A_QUEUE + .80; j = int(np.argmin(np.where(C[:, 1] > 2, X[:, 2], 0))); bx = [float(X[l][np.argmin(np.abs(X[l, 2] - av2)), 0]) for l in (np.arange(max(0, j - 25), j + 1), np.arange(j, min(len(X), j + 26)))]      # les deux bords de la queue a cette station : la peau montante la coupe de biais
    for s in (.24, .76):
        x = bx[0] + (bx[1] - bx[0]) * s; y = np.linspace(-6.0, -9.0, 300); P = np.stack([np.full(300, x), y, np.full(300, A_QUEUE + .80)], 1); f = nacelle(P); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0))[0][-1]; p = P[i]; Mb.append(F.repere(p, c.gradient(nacelle, p[None])[0], (0, 0, 1)))
    gros = gros + T.seme(vis_plate(.25, 8, .014), [assise(q, que, .09) for q in Mb]) + T.seme(vis_plate(.37, 12, fin="acier_aube"), [pose(x, -134.83, "h") for x in (182.80, 172.10)])      # à côté des oreilles : .37 in, métal sombre [M] F-HEGM
    k = dict(cote="g")
    return [dict(p=R, nom="EQ_RADOME", libelle="Radome du radar météo Garmin, noir brillant, sur l'aile gauche", ref="[M] F-HEGM, EBACE 2023 ; [O] GWX 8000", eclate=(0, 0, 22), atlas="Y", densite=1.2, niv=5, **k),
            dict(p=rub, nom="EQ_RADOME_RUBANS", libelle="Quatre rainures des parafoudres du radome, à bords fins", ref="[M] F-HEGM", eclate=(0, 0, 24), atlas="Y", densite=1.1, ouvert=1, **k),
            dict(p=pts, nom="EQ_RADOME_POINTS", libelle="Parafoudres segmentés : pastilles de métal qui guident la foudre le long du radome", ref="[M] F-HEGM : pas .14 in", eclate=(0, 0, 25), atlas="X", densite=1.0, niv=1, ouvert=1, **k),
            dict(p=vis, nom="EQ_RADOME_VIS", libelle="Huit vis à tête ronde cruciforme qui tiennent le radome", ref="[M] F-HEGM", eclate=(0, 0, 27), atlas="X", densite=1.4, niv=1, ouvert=1, **k),
            dict(p=haut, nom="EQ_RADAR_COLLIER", libelle="Capot du dessus : prolonge le radome et meurt en langue sur l'extrados", ref="[M] F-HEGM, EBACE 554, TBM 980, vue de dessus officielle ; [E] congés", eclate=(0, 9, 6), atlas="Y", densite=1.2, niv=5, **k),
            dict(p=ore, nom="EQ_RADAR_OREILLES", libelle="Oreilles du capot : deux lèvres minces qui passent au-dessus du bord d'attaque sans le toucher", ref="[M] bord et pli mesurés sur quatre photos calées ; [E] épaisseur, filet en relief", eclate=(0, 9, 6), atlas="Y", densite=1.3, niv=5, **k),
            dict(p=bas, nom="EQ_RADAR_CORPS", libelle="Corps de la nacelle du radar, fondu dans le bord d'attaque", ref="[M] F-HEGM, EBACE 554, N850BN", eclate=(0, -7, 6), atlas="Y", densite=1.2, niv=5, **k),
            dict(p=que, nom="EQ_RADAR_QUEUE", libelle="Queue de la nacelle, démontable, sous l'intrados", ref="[M] EBACE 554, N850BN", eclate=(0, -10, -4), atlas="Y", densite=1.1, niv=5, **k),
            dict(p=mas, nom="EQ_RADAR_MASTIC", libelle="Cordon de mastic entre la nacelle et l'aile", ref="[P] F-HEGM, N850BN", eclate=(0, -3, 2), atlas="X", densite=.7, ouvert=1, **k),
            dict(p=lis, nom="EQ_RADAR_LISERE", libelle="Filet de mastic au bord du carénage du dessus", ref="[P] vue officielle, TBM 980", eclate=(0, 5, 0), atlas="X", densite=.7, ouvert=1, **k),
            dict(p=garde_sens(gros), nom="EQ_RADAR_VIS", libelle="Vis fraisées de la queue de nacelle et du bord d'attaque", ref="[P] F-HEGM, N850BN", eclate=(0, -14, 0), atlas="X", densite=1.2, niv=1, ouvert=1, **k)]


# ================================================================== PITOT (AN5812, un par aile)
PI_ = G.PITOT; PROFIL_AN = np.array([(.0, .0), (.053, .285), (.160, .485), (.321, .640), (.482, .711), (.696, .749), (.910, .732), (1.125, .671), (1.339, .572), (1.660, .367), (1.875, .157), (1.915, .0)])
NA = norme((.1135, -1.0, 0.0))                                                 # perpendiculaire à l'aile, vers le bas


def profil_mat(k=1.0, av=.9575):
    """contour du mât (X vers l'avant, Y) : profil de la norme agrandi k fois, corde centrée sur X = 0"""
    s, e = PROFIL_AN[:, 0] * k, PROFIL_AN[:, 1] * k / 2; x = av * k - s; return [(x[0], 0.0)] + list(zip(x[1:-1], e[1:-1])) + [(x[-1], 0.0)] + list(zip(x[1:-1][::-1], -e[1:-1][::-1]))


def tube_pitot(prof, r, tip, z0=.90, conge=.28, coude=1.15, xc=3.20, m=10):
    """tube AN5812 par sections : profil d'aile en haut, section qui pivote autour du congé avant et devient ronde, tube, nez conique percé. Rend la pièce et la ligne du dessous (dos du coude)"""
    px, pz = .9575 + conge, prof - r - conge; q = np.radians(np.linspace(0, 90, 60)); O = np.array([(-.9575, -9.0)] + [(-.9575 + coude * (1 - math.cos(a)), prof + r - coude * (1 - math.sin(a))) for a in q] + [(9.0, prof + r)]); t = (1 - np.cos(np.linspace(0, PI, m + 1))) / 2; e0 = np.interp(t, PROFIL_AN[:, 0] / PROFIL_AN[-1, 0], PROFIL_AN[:, 1] / 2); e1 = r * 2 * np.sqrt(np.clip(t * (1 - t), 0, None)); S, fi = [], []
    def sec(o, d, a, b, k):      # points d'une section : o + d.rho (plan de symétrie), demi-épaisseur en Y ; aller par +Y, retour par -Y
        w = (1 - k) * e0 + k * e1; c = o + d * (a + (b - a) * t)[:, None]; return np.vstack([np.stack([c[:, 0], w, c[:, 1]], 1), np.stack([c[1:-1, 0], -w[1:-1], c[1:-1, 1]], 1)[::-1]])
    def dehors(d):      # distance du pivot au contour extérieur du coude, dans la direction d
        for A, B in zip(O[:-1], O[1:]):
            M2 = np.stack([d, A - B], 1); D_ = np.linalg.det(M2)
            if abs(D_) < 1e-9: continue
            u, v = np.linalg.solve(M2, A - np.array([px, pz]))
            if u > 0 and -1e-9 <= v <= 1 + 1e-9: return u
    S.append(sec(np.array([px, z0]), np.array([-1.0, 0.0]), conge, conge + 1.915, 0.0))
    dirs = [math.atan2(prof + r - coude * (1 - math.sin(b)) - pz, px + .9575 - coude * (1 - math.cos(b))) for b in np.radians(np.linspace(0, 90, 8))] + [math.radians(g) for g in (56, 73, 90)]      # le dos du coude avance de 13 degrés par section
    for a in dirs: d = np.array([-math.cos(a), math.sin(a)]); k = max(a, 0) * 2 / PI; S.append(sec(np.array([px, pz]), d, conge / math.cos(min(a, 0)), dehors(d), k * k * (3 - 2 * k)))
    rond = lambda x, R: np.vstack([np.stack([np.full(m + 1, x), R * np.sin(np.linspace(0, PI, m + 1)), prof - R * np.cos(np.linspace(0, PI, m + 1))], 1), np.stack([np.full(m - 1, x), -R * np.sin(np.linspace(0, PI, m + 1))[1:-1], prof - R * np.cos(np.linspace(0, PI, m + 1))[1:-1]], 1)[::-1]])
    S += [rond(xc, r), rond(tip - .625, r), rond(tip - .02, .165), rond(tip, .145), rond(tip - .01, .118), rond(tip - .42, .118)]; X = np.array(S); n, c_ = X.shape[:2]; V = np.vstack([X.reshape(-1, 3), X[0].mean(0)[None], X[-1].mean(0)[None]]); dec = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=2).mean(1))]; FA, U = [], []
    for i in range(n - 1):
        ab = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([X[1], X[1][:1]]), axis=0), axis=1))]; mat = "chrome" if i <= len(dirs) else "acier_chaud" if i < n - 2 else "interieur_noir"
        for j in range(c_): l = (j + 1) % c_; FA.append((i * c_ + j, i * c_ + l, (i + 1) * c_ + l, (i + 1) * c_ + j)); U.append([(ab[j], dec[i]), (ab[j + 1], dec[i]), (ab[j + 1], dec[i + 1]), (ab[j], dec[i + 1])]); fi.append(mat)
    for j in range(c_): l = (j + 1) % c_; FA.append((n * c_, l, j)); U.append([(9.0, 0), (9 + X[0][l, 1], X[0][l, 0]), (9 + X[0][j, 1], X[0][j, 0])]); fi.append("chrome"); FA.append((n * c_ + 1, (n - 1) * c_ + j, (n - 1) * c_ + l)); U.append([(9.0, 4), (9 + X[-1][j, 1], 4 + X[-1][j, 2] - prof), (9 + X[-1][l, 1], 4 + X[-1][l, 2] - prof)]); fi.append("interieur_noir")
    return garde_sens(lisse(Piece().ajoute(V, FA, U, fi), 38)), X[:, m]


def pitot():
    # la cote a est le PIED du mât (milieu de l'embase), pas son bord avant. Place [M] : silhouette du pitot posée sur trois photos calées, D-FBNV (x 149,2 ; a -166,0), RIAT 700A (149,7 ; -166,5), N850BN (149,5 ; -164,7), pour un tube à 90 mm sous la peau.
    # Hauteurs [M] F-HAHF 2022 et N961PG, à l'échelle du tube de .625 in : mât peint .90 in, vis à .65 in, axe du tube à 3,6 in ; l'embase dépasse le mât de .8 in devant et derrière [P] F-HAHF
    x, a = PI_["x"], PI_["a"]; o = PEAU.point(uv(x, a, "b"))[0]; M = F.repere(o, NA, (0, 0, 1)); prof = float(PI_["sous_peau"]); D = Decale(x, a, "b"); z1 = .90      # le mât peint descend à .90 in, le tube coudé continue
    ovale = F.adouci([(1.88, -.26), (1.88, .26), (.60, .68), (-.80, .60), (-1.80, .20), (-1.80, -.20), (-.80, -.60), (.60, -.68)], [.24, .24, .9, .9, .18, .18, .9, .9], 24)
    emb = semelle("EQ_PITOT_EMBASE", D, ovale, d0=-.06, d1=.055, maille=(1.2, 1.2)); mat = F.bloc(profil_mat(1.075), -.045, z1, .035, "fuselage_ext").T(M); L = []
    for sx in (.9575 * 1.075 - .336, .9575 * 1.075 - .336 - 1.10):
        for sy in (1, -1): st = (.9575 * 1.075 - sx) / 1.075; e = float(np.interp(st, PROFIL_AN[:, 0], PROFIL_AN[:, 1])) * 1.075 / 2; de = float(np.interp(st + .05, PROFIL_AN[:, 0], PROFIL_AN[:, 1]) - np.interp(st - .05, PROFIL_AN[:, 0], PROFIL_AN[:, 1])) / .2; L.append(F.repere((sx, sy * (e - .004), z1 - .25), (de, sy, 0), (0, 0, 1)))
    vis = T.seme(petite_vis(.21, 12), [M @ q for q in L]); vis = vis + T.seme(petite_vis(.20, 12), [q for q in D.reperes([(1.58, .0), (-1.52, .0)], .05)])
    # tube coudé chromé : mât profilé à coin arrière-bas arrondi, tube horizontal, nez conique percé
    r = PI_["d"] / 2; tip = PI_["bout"] - a
    tb, dos = tube_pitot(prof, r, tip, z0=z1 - .15); tb = tb.T(M); pc = (dos[7] + dos[8]) / 2; nc = norme(np.cross((0, 1, 0), dos[8] - dos[7])); nc = nc * np.sign(nc[2])
    trous = somme([revolution([(0, .055), (.004, 0)], 8, "fond_vis").T(M @ F.repere(p, n, (0, 1, 0))) for p, n in (((1.9, 0, prof + r - .001), (0, 0, 1)), (tuple(pc - .001 * nc), tuple(nc)))])
    return [dict(p=emb, nom="EQ_PITOT_EMBASE", libelle="Embase du pitot, qui épouse l'intrados", ref="[P] F-HAHF, N961PG ; [E] contour", eclate=(0, -4, 0), atlas="Y"), dict(p=mat, nom="EQ_PITOT_MAT", libelle="Mât caréné du pitot, peint", ref="[P] ; [E] hauteur", eclate=(0, -7, 0), atlas="Y", densite=1.2),
            dict(p=tb, nom="EQ_PITOT_TUBE", libelle="Tube de Pitot AN5812 chauffant, chromé, bout bruni par la chaleur", ref="[O] AN5812", eclate=(0, -11, 0), atlas="X", densite=1.4), dict(p=trous, nom="EQ_PITOT_TROUS", libelle="Prise de pression totale et trous de drainage du pitot", ref="[O] AN5812", eclate=(0, -11, 0), atlas="X", niv=1, ouvert=1),
            dict(p=vis, nom="EQ_PITOT_VIS", libelle="Vis du mât et de l'embase du pitot", ref="[O] quatre vis du mât ; [E] deux vis d'embase", eclate=(0, -14, 0), atlas="X", niv=1, densite=1.2, ouvert=1)]


# ================================================================== PALETTE DE DECROCHAGE (aile droite)
def palette():
    x, l = G.PALETTE_D["x"], G.PALETTE_D["l"]; h = l / 2; v0, v1 = -1.35, 3.05; C = np.array(F.rect(l, v1 - v0, .34, -x, (v0 + v1) / 2)); vf = (.80, 1.18); fente = np.array(F.rect(1.02, vf[1] - vf[0], .06, -x, sum(vf) / 2))      # [M] N961PG, caméra calée sur les quatre vis de la platine (écart .05 px) : trait noir de .9 in de large à v = .95, lame de .9 in dessous ; F-HAHF : même fente en travers
    pl = T.tole("EQ_PALETTE_PLATINE", PEAU, C, [fente], d0=-.03, d1=.066, maille=(1.5, .30), bord=(1.0, .32), biseau=.018, fin="alu_brosse", fin_dos="alu_brosse", fin_chant="alu_brosse"); fo = T.tole("EQ_PALETTE_FENTE", PEAU, np.array(F.rect(1.10, vf[1] - vf[0] + .08, .08, -x, sum(vf) / 2)), d0=-.02, d1=.046, maille=(.5, .30), bord=(.5, .3), biseau=.004, fin="interieur_noir", fin_dos="interieur_noir")
    M = T.reperes(PEAU, [(-x, 1.05)], .03, (0, 1.0))[0]      # X local vers l'arrière (sous l'aile), Z sortant
    pal = extrusion(F.adouci([(-.43, 0), (.43, 0), (.43, .56), (-.43, .56)], [0, 0, .08, .08], 30), -.022, .022, fin="acier_nu").T(M @ rot("Y", 8) @ F.repere((0, 0, 0), (1, 0, 0), (0, 1, 0)))
    vis = T.seme(vis_plate(.30, 12), T.reperes(PEAU, [(-x + s * (h - .34), v) for s in (1, -1) for v in (v0 + .32, v1 - .32)], .066)); k = dict(cote="d")
    return [dict(p=pl, nom="EQ_PALETTE_PLATINE", libelle="Platine de métal nu du détecteur de décrochage, au bord d'attaque de l'aile droite", ref="[M] N961PG, F-HAHF", eclate=(0, 0, 10), atlas="X", densite=1.2, **k), dict(p=fo, nom="EQ_PALETTE_FENTE", libelle="Fond de la fente de la palette", ref="[P]", eclate=(0, 0, 8), atlas="X", densite=.6, **k),
            dict(p=pal, nom="EQ_PALETTE", libelle="Palette du détecteur de décrochage, dégivrée électriquement", ref="[M] N961PG : largeur et place, saillie .5 in ; [P] F-HAHF", eclate=(0, 0, 14), atlas="X", densite=1.4, **k), dict(p=garde_sens(vis), nom="EQ_PALETTE_VIS", libelle="Quatre vis de la platine", ref="[P]", eclate=(0, 0, 16), atlas="X", niv=1, ouvert=1, **k)]


# ================================================================== SONDE DE TEMPERATURE (aile gauche)
def sonde():      # hauteur G.OAT["h"] : 25 mm [M] F-HAHF EBACE 651, caméra calée, 15 px à 15,3 px/in ; le reste de la tache est le reflet dans la peau brillante
    o = G.OAT; x, a, r, h = o["x"], o["a"], o["d"] / 2, float(o["h"]); D = Decale(x, a, "b"); M = pose(x, a, "b"); pl = semelle("EQ_SONDE_EMBASE", D, F.enveloppe([(0, 0, .40), (.52, 0, .20), (-.52, 0, .20)], 16), d0=-.04, d1=.05, fin="alu_brosse", maille=(.6, .6))
    p = six_pans(.55, .20, 0, "acier_nu", .045, deux_faces=True) + revolution([(.20, 0), (.20, .215), (.30, .215), (.34, r), (h - .06, r), (h - .015, r * .72), (h, 0)], 14, "acier_chaud"); vis = T.seme(petite_vis(.20, 8), D.reperes([(.52, 0), (-.52, 0)], .046)); k = dict(cote="g")
    return [dict(p=pl, nom="EQ_SONDE_EMBASE", libelle="Embase de la sonde de température extérieure", ref="[P] F-HAHF EBACE ; [E] contour", eclate=(0, -4, 0), atlas="X", **k), dict(p=p.T(M), nom="EQ_SONDE", libelle="Sonde de température extérieure, sous l'aile gauche", ref="[M] F-HAHF EBACE 651 : tige de 7,5 mm, haute de 25 mm", eclate=(0, -8, 0), atlas="X", densite=1.4, **k),
            dict(p=vis, nom="EQ_SONDE_VIS", libelle="Vis de l'embase de la sonde", ref="[P]", eclate=(0, -11, 0), atlas="X", niv=1, ouvert=1, **k)]


# ================================================================== CARBURANT
BO = G.BOUCHON


def bouchon():
    x, a, rb, rt, rw = BO["x"], BO["a"], BO["d"] / 2, BO["trou"], BO["d_blanc"] / 2; D = Decale(x, a, "h"); M = pose(x, a, "h"); n = 40; ri = rt - .10
    blanc = T.moulure(PEAU, D(cercle(0, 0, (ri + rw) / 2, n)), [((rw - ri) / 2, -.05), ((rw - ri) / 2 - .008, .014), (-(rw - ri) / 2 + .02, .018)], "autocollant_blanc")
    emb = revolution([(-.16, rb - .45), (-.16, rt + .32), (-.24, rt + .32), (-.24, rb + .02), (-1.05, rb - .02)], 18, "alu_noir_fond", ferme=True).T(M); joint = revolution([(-.18, rt - .20), (-.065, rt - .24), (-.065, rt - .015)], 28, "gris_boitier", ferme=True).T(M)
    # bouchon rouge : couronne à vingt crans carrés, calotte, poignée en T repliée dans son logement
    N, pr = 20, .17; q = 2 * PI / N; dents = []
    for i in range(N): t = i * q; dents += [(rb * math.cos(t - .27 * q), rb * math.sin(t - .27 * q)), (rb * math.cos(t + .27 * q), rb * math.sin(t + .27 * q)), ((rb - pr) * math.cos(t + .31 * q), (rb - pr) * math.sin(t + .31 * q)), ((rb - pr) * math.cos(t + .69 * q), (rb - pr) * math.sin(t + .69 * q))]
    cap = F.bloc(dents, -.12, .058, .02, "rouge_peint") + revolution([(.04, 0), (.04, rb - pr - .03), (.085, rb - pr - .06), (.118, rb - .36), (.118, 0)], 32, "rouge_peint", seuil=50)
    # poignée : barre arquée côté arrière, tige vers l'axe [O] dessin du manuel, pivotée pour que « FWD » soit vers le nez
    R0, R1 = 1.02, 1.80; an = np.radians(np.linspace(180 - 52, 180 + 52, 9)); arc = [(R1 * math.cos(t), R1 * math.sin(t)) for t in an] + [(R0 * math.cos(t), R0 * math.sin(t)) for t in an[::-1] if abs(math.degrees(t) - 180) > 28];
    haut_ = [p for p in arc[9:] if p[1] < 0]; bas_ = [p for p in arc[9:] if p[1] >= 0]; T_ = arc[:9] + haut_ + [(-.83, -.56), (.18, -.56), (.46, -.26), (.46, .26), (.18, .56), (-.83, .56)] + bas_; poi = F.bloc(T_, .10, .205, .035, "rouge_vif")
    creux = extrusion([(1.93 * math.cos(t), 1.93 * math.sin(t)) for t in np.radians(np.linspace(180 - 57, 180 + 57, 12))] + [(.80 * math.cos(t), .80 * math.sin(t)) for t in np.radians(np.linspace(180 + 62, 180 - 62, 8))], .10, .134, fin="joint_brun"); axe = revolution([(.19, 0), (.19, .24), (.225, .24), (.245, .20), (.245, .07), (.215, .05), (.215, 0)], 14, "inox", seuil=30)
    L = [dict(p=blanc, nom="EQ_BOUCHON_ANNEAU", libelle="Anneau blanc du remplissage de carburant", ref="[M] DGA, F-HAHF ; [P]", eclate=(0, 5, 0), atlas="Y", densite=1.2), dict(p=emb + joint, nom="EQ_BOUCHON_EMBASE", libelle="Embase usinée du remplissage, serrée sous la peau, et son joint", ref="[E] coupe de l'embase", eclate=(0, 2, 0), atlas="X", densite=.6),
         dict(p=cap.T(M), nom="EQ_BOUCHON", libelle="Bouchon de carburant rouge à vingt crans", ref="[O] dessin du manuel ; [M] diamètre", eclate=(0, 9, 0), atlas="X", densite=1.3), dict(p=creux.T(M), nom="EQ_BOUCHON_LOGEMENT", libelle="Logement de la poignée dans le bouchon", ref="[O] dessin du manuel", eclate=(0, 10, 0), atlas="X"),
         dict(p=poi.T(M) + axe.T(M), nom="EQ_BOUCHON_POIGNEE", libelle="Poignée en T repliée : soulever et tourner", ref="[O] dessin du manuel", eclate=(0, 13, 0), atlas="X", densite=1.3)]
    return L


PLAQ = (208.65, -149.1, 5.5, 2.10)                                              # plaquette du carburant [O] manuel ; place [M] : juste vers le bout d'aile


def pan_plaquette(k):
    """moitié arrière (k = -1) ou avant (k = 1) de la plaquette : pan plan tendu entre quatre points de la peau. Rend la fonction (X vers l'avant, Y) -> point"""
    x, a, l, h = PLAQ; D = Decale(x, a, "h"); e = PEAU.point(D([(0, 0), (.5, 0), (0, .5)])); b = float((e[1] - e[0]) @ (e[2] - e[0]) / ((e[2] - e[0]) @ (e[2] - e[0])))      # b : la corde n'est pas tout à fait perpendiculaire à l'envergure, on redresse le rectangle
    q = PEAU.point(D([(X, Y - b * X) for X, Y in ((0, -l / 2), (0, l / 2), (k * h / 2, -l / 2), (k * h / 2, l / 2))]), .009)
    def point(P): P = np.asarray(P, float).reshape(-1, 2); u, v = (P[:, :1] / (k * h / 2)), P[:, 1:] / l + .5; return (1 - u) * ((1 - v) * q[0] + v * q[1]) + u * ((1 - v) * q[2] + v * q[3])
    return point


def plaquette():
    x, a, l, h = PLAQ; r, p, N = .12, Piece(), PEAU.normale(uv(x, a, "h"))[0]
    for k in (-1, 1):
        t = np.radians([0, 45, 90]); C = [(0, -l / 2)] + [(k * (h / 2 - r + r * math.sin(b)), -l / 2 + r - r * math.cos(b)) for b in t] + [(k * (h / 2 - r + r * math.cos(b)), l / 2 - r + r * math.sin(b)) for b in t] + [(0, l / 2)]; V = pan_plaquette(k)(C); n = len(C); W = V - .045 * N; F_ = [tuple(range(n))] + [(i + 1, i, n + i, n + i + 1) for i in range(n - 1)]; U = [[(c_[1], c_[0]) for c_ in C]] + [[(8 + i + 1, k * 3), (8 + i, k * 3), (8 + i, k * 3 + .045), (8 + i + 1, k * 3 + .045)] for i in range(n - 1)]
        if np.cross(V[3] - V[0], V[-1] - V[0]) @ N < 0: F_ = [f_[::-1] for f_ in F_]; U = [u[::-1] for u in U]
        p.ajoute(np.vstack([V, W]), F_, U, "autocollant_blanc")
    return [dict(p=garde_sens(lisse(p, 20)), nom="EQ_PLACARD", ouvert=1, libelle="Plaquette du carburant, autocollante", ref="[O] manuel, dessin 8", eclate=(0, 4, 0), atlas="Y", densite=.6)]


def plaque_terre():
    """plaque dressée dans le sens de la corde, dessus descendant vers l'arrière [P] DGA1372, guide 960 p. 6"""
    t = G.TERRE; af, ar = t["a"]; a = (af + ar) / 2; l = af - ar; D = Decale(t["x"], a, "h"); o = PEAU.point(uv(t["x"], a, "h"))[0]; q = PEAU.point(D([(l / 2, 0), (-l / 2, 0)])); X = norme(q[0] - q[1]); N = norme(np.cross(np.cross(X, (-.1135, 1, 0)), X)); M = F.repere(o, np.cross(X, N), X); h = float(t["h"])
    lame = F.bloc(F.adouci([(l / 2, -.12), (l / 2 - .10, h), (-l / 2 + .12, h * .62), (-l / 2, -.12)], [0, .30, .30, 0], 23), -.05, .05, .02, "alu_brosse", bas=.02, trous=[cercle(l / 2 - .62, h * .55, .14, 12)]).T(M); pied = semelle("EQ_TERRE_PIED", D, F.rect(l + .30, .74, .22), d0=-.04, d1=.055, fin="alu_brosse", maille=(2.4, .8))
    prise = tube(-.075, .075, .10, .185, 12, "inox", .015).T(M @ tra(l / 2 - .62, h * .55, 0)); vis = T.seme(petite_vis(.21, 8), D.reperes([(sx, sy) for sx in (1.45, -1.45) for sy in (.22, -.22)], .05))
    return [dict(p=lame + prise, nom="EQ_TERRE", libelle="Plaque de mise à la terre pour l'avitaillement, en métal nu, avec sa prise", ref="[M] DGA1372, 960 ; [E] prise", eclate=(0, 6, 0), atlas="X", densite=1.2), dict(p=pied, nom="EQ_TERRE_PIED", libelle="Pied de la plaque de mise à la terre", ref="[E]", eclate=(0, 3, 0), atlas="X"), dict(p=vis, nom="EQ_TERRE_VIS", libelle="Vis du pied de la plaque de terre", ref="[E]", eclate=(0, 9, 0), atlas="X", niv=1, ouvert=1)]


# G.MISE_A_L_AIR [M] N850BN (carte de l'intrados calée sur quatre plaques et deux purges, à .15 in près) : vissée SUR la plaque de visite de x 205,1, un peu vers le bout d'aile ; longueur 4,0 in sur N850BN et sur F-HAHF EBACE 651, hauteur 1,0 in sur EBACE 651


def mise_a_l_air():
    """demi-ogive creuse, pointe vers l'avant, ouverte vers l'arrière [M] N850BN, F-HAHF EBACE 651 ; [P] D-FBNV"""
    m_ = G.MISE_A_L_AIR; af, ar = m_["a"]; L = af - ar; w, h = float(m_["l"]) / 2, float(m_["h"]); D = Decale(m_["x"], af, "b"); st = np.r_[.004, .02, .06, .13, .24, .38, .55, .76, 1.0]; f = (1 - (1 - st) ** 2.15) ** .60; th = np.linspace(0, PI, 11); e = .055
    def rang(s, k, de=0.0, fd=-.07):      # une section : demi-ellipse posée, plus un bord enfoui sous la peau
        y = np.r_[(w * k - de) * np.cos(th[0]), (w * k - de) * np.cos(th), (w * k - de) * np.cos(th[-1])]; z = np.r_[fd, (h * k - de) * np.sin(th), fd]; return PEAU.point(D(np.stack([np.full(len(y), -s * L), y], 1)), z)
    X = np.stack([rang(s, k) for s, k in zip(st, f)] + [rang(1.0, 1.0, .018), rang(1.0, 1.0, e), rang(.93, .99, e + .02)]); n, m = X.shape[:2]; V = np.vstack([X.reshape(-1, 3), X[0].mean(0)[None], X[-1].mean(0)[None]]); FA, U, fi = [], [], []; dec = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=2).max(1))]; ab = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[len(st) - 1], axis=0), axis=1))]
    for i in range(n - 1):
        for j in range(m): l = (j + 1) % m; FA.append((i * m + j, (i + 1) * m + j, (i + 1) * m + l, i * m + l)); a1 = ab[l] if l else ab[-1] + 2 * w; U.append([(ab[j], dec[i]), (ab[j], dec[i + 1]), (a1, dec[i + 1]), (a1, dec[i])]); fi.append("fuselage_ext" if i < n - 2 else "interieur_noir")
    for j in range(m): l = (j + 1) % m; FA.append((n * m, j, l)); U.append([(0, -.1), (ab[j], 0), (ab[l] if l else ab[-1] + .1, 0)]); fi.append("fuselage_ext"); FA.append((n * m + 1, (n - 1) * m + l, (n - 1) * m + j)); U.append([(50, 0), (50 + np.cos(6.28 * l / m), np.sin(6.28 * l / m)), (50 + np.cos(6.28 * j / m), np.sin(6.28 * j / m))]); fi.append("interieur_noir")
    og = lisse(Piece().ajoute(V, FA, U, fi), 40); Mv = []
    for a in (af - .55, ar + 1.10): Mv += [pose(m_["x"] + 1.12 * q, a, "b", .005) for q in (1, -1)]      # vis de fixation sur la plaque, de part et d'autre de l'ogive [M] trois vues sur N850BN, les deux du côté du bout d'aile aussi sur F-HAHF EBACE 651, à .15 in près ; la quatrième [E] par symétrie
    return [dict(p=og, nom="EQ_MISE_A_L_AIR", libelle="Mise à l'air libre du réservoir : demi-ogive ouverte vers l'arrière, sous l'aile", ref="[M] N850BN, F-HAHF EBACE 651 ; [P] D-FBNV", eclate=(0, -6, 0), atlas="Y", densite=1.3), dict(p=garde_sens(T.seme(vis_rase(.24), Mv)), nom="EQ_MISE_A_L_AIR_VIS", libelle="Quatre vis de la mise à l'air libre", ref="[M] N850BN, F-HAHF EBACE 651", eclate=(3, -8, 0), atlas="X", niv=1, ouvert=1)]


def purges():
    """robinets de purge : bride sombre à fleur, à huit vis, et tête ronde de laiton à deux méplats, percée au centre, qui dépasse de 7 mm [O] dessin du manuel p. 790, pièce TB1052050001 ; [M] photo Daher des portes : tête .56 de la bride, flanc de .26 à .29 in"""
    L = []; q = np.radians(np.linspace(-58.5, 58.5, 12)); t = [(.61 * math.cos(v), .61 * math.sin(v)) for v in np.r_[q, q + PI]]
    for i, (x, a) in enumerate(G.PURGES):
        M = pose(x, a, "b"); br = revolution([(-.05, 1.10), (.014, 1.10), (.028, 1.07), (.032, .52)], 40, "alu_noir_fond"); po = lisse(tete([(.92 * x_, .92 * y_) for x_, y_ in t], cercle(0, 0, .13, 12), .300, .09, "bronze", "interieur_noir", flancs=[(t, .255), (t, .02)]), 25)
        vis = T.seme(revolution([(.022, .092), (.046, .074), (.036, 0)], 10, "acier_sombre", seuil=60), [tra(.86 * math.cos(q), .86 * math.sin(q), 0) for q in np.radians(np.arange(8) * 45 + 22.5)])
        n = "EXT" if i == 0 else "INT"; mot = "extérieure, derrière le puits" if i == 0 else "d'emplanture"
        L += [dict(p=garde_sens((br + po).T(M)), nom="EQ_PURGE_" + n, ouvert=1, libelle="Purge de carburant " + mot + " : bride sombre et tête de laiton à deux méplats", ref="[O] manuel ; [M] place, tête et saillie", eclate=(0, -5, 0), atlas="X", densite=1.2), dict(p=vis.T(M), nom="EQ_PURGE_VIS_" + n, libelle="Huit vis de la purge " + mot, ref="[O] manuel", eclate=(0, -8, 0), atlas="X", niv=1, ouvert=1)]
    return L


# G.AMARRAGE [M] place à .5 in près, compromis de deux photos : N850BN, caméra calée sur quatre plaques et deux purges (1,2 px), donne x 170,5 à 171,5 et a -163,3 à -163,8 ; F-HEGM, où la ferrure dépasse derrière la queue du radar, la voudrait encore .5 in plus vers le fuselage. Forme : F-HAHF EBACE 651 (11,3 px/in) et N961PG : bout en demi-cercle, trou ROND de 20 mm, de même centre ; les photos montrent la ferrure et son reflet dans la peau, d'où les 45 mm et le trou allongé des fiches. Peinte comme l'aile [M] D-FBNV (ferrure blanche sous une aile blanche), N850BN, N961PG


def amarrage():
    """ferrure plate dans le sens de la corde, bout en demi-cercle percé d'un trou rond ; semelle mince peinte, à peine visible sous l'aile"""
    m_ = G.AMARRAGE; x, a, l, h = m_["x"], m_["a"], float(m_["l"]), float(m_["h"]); D = Decale(x, a, "b"); o = PEAU.point(uv(x, a, "b"))[0]; M = F.repere(o, NA, (0, 0, 1)); Mp = M @ F.repere((0, 0, 0), (0, -1, 0), (1, 0, 0))      # plan (a, profondeur)
    q = np.linspace(0, PI, 13); C = [(-l / 2, -.045), (l / 2, -.045)] + [(l / 2 * math.cos(t), h - l / 2 + l / 2 * math.sin(t)) for t in q]; lug = F.bloc(C, -.125, .125, .035, "fuselage_ext", bas=.035, trous=[cercle(0, h - l / 2, float(m_["trou"]) / 2, 20)]).T(Mp)
    emb = semelle("EQ_AMARRAGE_EMBASE", D, F.rect(2.45, 1.10, .26), d0=-.05, d1=.035, biseau=.015, maille=(1.4, 1.4)); vis = T.seme(vis_rase(.26), D.reperes([(sx, sy) for sx in (1.00, -1.00) for sy in (.33, -.33)], .035))
    return [dict(p=lug, nom="EQ_AMARRAGE", libelle="Ferrure d'amarrage et de mise sur vérin, percée d'un trou rond", ref="[M] F-HAHF EBACE 651, N961PG, N850BN ; [E] épaisseur", eclate=(0, -7, 0), atlas="X", densite=1.2), dict(p=emb, nom="EQ_AMARRAGE_EMBASE", libelle="Semelle peinte de la ferrure d'amarrage", ref="[E] contour ; [P] N850BN : aucune semelle nue visible", eclate=(0, -4, 0), atlas="Y"),
            dict(p=garde_sens(vis), nom="EQ_AMARRAGE_VIS", libelle="Quatre vis de la ferrure d'amarrage", ref="[E]", eclate=(0, -10, 0), atlas="X", niv=1, ouvert=1)]


def pieces():
    L = radar() + pitot() + palette() + sonde() + bouchon() + plaquette() + plaque_terre() + mise_a_l_air() + purges() + amarrage()
    for d in L: d.setdefault("os_", "AILE")
    return L


# ================================================================== MARQUAGES (dessins redessinés : dessins_aile_equipement.py)
def _sur(x, a, face): P = uv(x, a, face); return tuple(map(float, PEAU.point(P)[0])), tuple(map(float, PEAU.normale(P)[0]))


def _decors():
    L = []; bx, ba = BO["x"], BO["a"]
    def e(nom, x, a, face, sens, l, h, libelle, ref, sur=None, **k): o, n = _sur(x, a, face); L.append(dict(nom=nom, sur=sur or ("AILE_EXTRADOS" if face == "h" else "AILE_INTRADOS"), o=o, n=n, x=sens, l=l, h=h, libelle=libelle, ref=ref, **k))
    # lecture par quelqu'un debout devant l'aile : sens de lecture vers le bout de l'aile gauche, haut des lettres vers l'arrière
    e("eq_jet_arriere", bx, ba - 3.60, "h", (1, 0, 0), 3.6, .86, "Marquage « JET FUEL ONLY » autour du bouchon", "[O] dessin du manuel, redessiné"); e("eq_jet_avant", bx, ba + 3.60, "h", (1, 0, 0), 3.6, .86, "Marquage « JET A1 - JP4 » autour du bouchon", "[O] dessin du manuel, redessiné")
    for k, da in ((1, -1), (2, 1)):      # texte de la plaquette, à .05 in du bord : une bande de 1,01 in par pan (« _1 » vers l'arrière)
        q = pan_plaquette(da)([(da * .495, 0), (da * .495, -1), (da * .495, 1), (0, 0), (da, 0)]); t = q[2] - q[1]; t = norme(t * np.sign(t[0])); n = norme(np.cross(q[4] - q[3], t)); n = n * np.sign(n[1])
        L.append(dict(nom="eq_placard_carburant_%d" % k, sur="EQ_PLACARD", o=tuple(map(float, q[0])), n=tuple(map(float, n)), x=tuple(map(float, t)), l=PLAQ[2] - .10, h=1.01, libelle="Plaquette du carburant : type, capacité, additif, bande %d" % k, ref="[O] manuel, redessinée"))
    o, n = _sur(bx, ba, "h"); o = tuple(np.array(o) + .12 * np.array(n)); L.append(dict(nom="eq_bouchon_textes", sur="EQ_BOUCHON", o=o, n=n, x=(1, 0, 0), l=2.80, h=2.80, plat="haut", libelle="Textes du bouchon : OPEN, CLOSE, U.S. GALLONS, FWD", ref="[O] dessin du manuel, redessiné"))
    p = PEAU.point(Decale(bx, ba, "h")([(-1.36, 0)]), .205)[0]; L.append(dict(nom="eq_bouchon_poignee", sur="EQ_BOUCHON_POIGNEE", o=tuple(map(float, p)), n=n, x=(1, 0, 0), l=1.50, h=.36, plat="haut", libelle="« LIFT & TURN » sur la poignée du bouchon", ref="[O] dessin du manuel, redessiné"))
    # rien sous l'aile : le manuel (§ 2.9, trente-trois plaquettes) n'y cite aucun marquage, et N850BN (14 px/in), D-FBNV et N961PG n'en montrent ni aux purges, ni au pitot, ni à la ferrure ; la flèche rouge de la ferrure n'est vue que sur un 700A militaire
    return L


DECORS = _decors()
