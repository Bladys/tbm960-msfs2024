# -*- coding: utf-8 -*-
"""quincaillerie.py (dans Blender) : pieces dures du siege, en mm. Chaque fonction rend une geo.Piece locale ou posee dans S."""
import math
import numpy as np
import geo, pieces as P
from geo import Piece, somme, extrusion, tra, rot
from formes import rect, rentre, adouci, balaye, souple, coude, enveloppe
from assemblage import cadre_S


def boite(l, h, z0, z1, r=2.0, c=.6, k=2, fin="noir_satin", dessous=True):
    """Bloc a coins ronds (rayon r) et aretes chanfreinees c ; l en X, h en Y, de z0 a z1."""
    k = max(2, k); p = P.coussin(l, h, r, [(c, z0), (0, z0 + c), (0, z1 - c), (c, z1)], k=k, fin=fin)
    if dessous: d = P.coussin(l, h, r, [(c, 0)], k=k, fin=fin).T(np.diag([1, 1, -1.0, 1])).T(tra(0, 0, z0)); d.uv = [[(a + 900, b) for a, b in u] for u in d.uv]; p = p + d
    return p


def plaque(contour, e, c=.5, fin="acier"):
    """Tole de contour donne (x, y), de z = 0 a e, aretes chanfreinees des deux cotes."""
    C = np.array(contour if geo.aire(contour) > 0 else contour[::-1], float); n = len(C); I = np.array(rentre(C, c)); N = [(0, I), (c, C), (e - c, C), (e, I)]; V = np.vstack([np.c_[q, np.full(n, z)] for z, q in N]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([C, C[:1]]), axis=0), axis=1))]; F, U = [], []; H = [0, c * 1.4, c * 1.4 + e - 2 * c, 2 * c * 1.4 + e - 2 * c]
    for i in range(n):
        j = (i + 1) % n
        for k in range(3): F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); U.append([(3000 + L[i], H[k]), (3000 + L[i + 1], H[k]), (3000 + L[i + 1], H[k + 1]), (3000 + L[i], H[k + 1])])
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    T = tessellate_polygon([[Vector((x, y, 0)) for x, y in I]])
    for a, b, d in T:
        if geo.aire([I[a], I[b], I[d]]) < 0: b, d = d, b
        F.append((3 * n + a, 3 * n + b, 3 * n + d)); U.append([tuple(I[q]) for q in (a, b, d)]); F.append((a, d, b)); U.append([(-I[q][0] - 1500, I[q][1]) for q in (a, d, b)])
    return Piece().ajoute(V, F, U, fin)


def barre(P0, r, n=10, fin="acier", R=None, lg=1e9, pas=18):
    return balaye(coude(P0, R if R is not None else 3 * r, pas), r, n, fin, lg=lg)


def anneau_section(G, fin):
    """Tore de section quelconque : G[m][n][3], les deux sens se referment."""
    G = np.asarray(G, float); G = np.concatenate([G, G[:1]], 0); m, n = G.shape[:2]; p = P.nappe(G, fin, boucle=True); return soude_bouts(p, (m - 1) * n, n)


def soude_bouts(p, dep, n):
    """Le dernier rang reprend les sommets du premier."""
    q = Piece(); q.v = p.v[:dep]; q.f = [tuple(i - dep if i >= dep else i for i in f) for f in p.f]; q.uv, q.m = p.uv, p.m; return q


# ------------------------------------------------------------------ dessous du siege
VERS_BAS = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])      # (x, y, z) local, z vers le haut -> S (X, Y = z, Z = -y)


def caisson(x0, x1, z0, z1, y0, y1, r=5.0, c=1.0, k=2, fin="peinture_satinee"):
    """Bloc droit pose dans S : X de x0 a x1, Z de z0 a z1, Y de y0 a y1."""
    return boite(x1 - x0, z1 - z0, 0, y1 - y0, r, c, k, fin).T(VERS_BAS).T(tra((x0 + x1) / 2, y0, (z0 + z1) / 2))


BAC = 188.0                                               # demi-largeur du bac : en retrait sous le cuir, comme sur le vrai siege


def jupe():
    """Coque noire sous l'assise (photo 10b) : flancs plans, un pli franc qui descend du haut de l'avant vers le bas de l'arriere, coins ronds de 12 mm. Tient dans le volume de l'ancien bac ; les pattes et les leviers restent sur la partie haute du flanc, inchangee.
    La grille ronde de la photo n'est PAS ici : elle est sur l'encadrement de la porte pilote (REFERENCES.md, raccord d'air)."""
    X, Z0, Z1, Y0, Y1, R, D, YA, ZB = BAC, -104.0, 285.0, -318.0, -206.5, 12.0, 22.0, -235.0, 10.0; k = 8
    yc = lambda z: float(np.interp(z, [ZB, Z1], [Y0, YA])); rentre_ = lambda z, y: D * max(0.0, yc(z) - y) / (YA - Y0)      # recul du flanc sous le pli
    C = [(0.0, Z1)] + [(X - R + R * math.sin(t), Z1 - R + R * math.cos(t)) for t in np.linspace(0, math.pi / 2, k + 1)] + [(X, z) for z in (190.0, 100.0, ZB)] + [(X, Z0 + R)] + [(X - R + R * math.cos(t), Z0 + R - R * math.sin(t)) for t in np.linspace(0, math.pi / 2, k + 1)[1:]] + [(0.0, Z0)]      # demi-contour vu de dessus, de l'avant a l'arriere
    L = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(C, C[1:])])]; O = Piece()
    P_ = lambda j, y: (C[j][0] * (1 - rentre_(C[j][1], y) / X), y, C[j][1]); U_ = lambda j, y: (L[j], y - Y0)      # trois ilots : devant, flanc, derriere
    def pose(pts):
        q = []
        for a in pts:
            if a not in q: q.append(a)
        if len(q) < 3: return
        V = np.array([P_(j, y) for j, y in q]); W = [U_(j, y) for j, y in q]; e_ = min(j for j, _ in q); e_ = 0 if e_ < k + 1 else 1 if e_ < k + 5 else 2; W = [(a + 2000 * (e_ + 1), b) for a, b in W]
        for s_ in (1, -1): f = tuple(range(len(q))); f = f[::-1] if s_ < 0 else f; O.ajoute(V * [s_, 1, 1], [f], [[W[i] for i in f]], "cuir_jupe")
    for j in range(len(C) - 1):
        a, b = yc(C[j][1]), yc(C[j + 1][1]); pose([(j, Y1), (j, a), (j + 1, b), (j + 1, Y1)]); pose([(j, a), (j, Y0), (j + 1, Y0), (j + 1, b)])
    for y, s_ in ((Y1, 1), (Y0, -1)):                        # dessus (cache par le cuir) et dessous : bandes entre les deux moities
        n = len(C); lig = [P_(j, y) for j in range(n)]
        for i in range(n - 1):
            V = [lig[i], lig[i + 1], (-lig[i + 1][0], y, lig[i + 1][2]), (-lig[i][0], y, lig[i][2])]; V = [v for h, v in enumerate(V) if v not in V[:h]]
            if len(V) < 3 or abs(lig[i][2] - lig[i + 1][2]) < 1e-6: continue
            W = [(v[0] + 1500 + 600 * s_, v[2]) for v in V]; f = tuple(range(len(V))); q = np.array(V); nn = np.cross(q[1] - q[0], q[2] - q[0])[1]; f = f if nn * s_ > 0 else f[::-1]; O.ajoute(q, [f], [[W[a] for a in f]], "cuir_jupe")
    return O


def soude_piece(p):
    """Sommets communs : les ilots de carte ne se cassent plus face par face."""
    i, k = np.unique(np.round(p.v * 500).astype(np.int64), axis=0, return_index=True, return_inverse=True)[1:]; p.v = p.v[i]; p.f = [tuple(int(k.ravel()[a]) for a in f) for f in p.f]; return p


def separe(p, axe, seuil=.95):
    """Coupe une piece en deux : faces d'aplomb sur l'axe (bouts) et le reste."""
    O = [Piece(), Piece()]; a = np.asarray(axe, float)
    for f, u, m in zip(p.f, p.uv, p.m):
        q = p.v[list(f)]; n = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(f) - 1)); k = int(abs(n @ a) > seuil * np.linalg.norm(n)); O[k].ajoute(q, [tuple(range(len(f)))], [list(u)], m)
    return O


def chariot():
    """Chassis sur les rails : deux longerons, tiroir de devant, traverse arriere, quatre fourreaux. Rend [(piece, cle, densite)]."""
    O = []; lon = caisson(-17, 17, -132, 306, -392.9, -348, 4, 1.4)
    for x in (-184.15, 72.4): O.append((lon.T(tra(x, 0, 0)), "longeron", .38))
    O.append((caisson(-166.5, 54.8, 206, 304, -391.5, -351, 3, 1.0), "caisse_av", .33)); O.append((caisson(-158, 46, 304.5, 311, -388, -354, 2.2, .9), "tiroir", .6)); t = P.coussin(44, 7, 3, [(0, 0), (0, 2.6), (1, 3.6)], k=2, fin="noir_satin").T(tra(-56, -365, 311)); O.append((t, "tiroir_prise", 1.2)); O.append((balaye(np.array([(-166.5, -371, -96), (54.8, -371, -96)]), 11, 10, "peinture_satinee", lg=1e9), "traverse_ar", .5))
    f = P.tour([(12.5, 0), (12.5, 4), (9.2, 4), (9.2, 0)], 10, "acier", dessus=False).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]]))
    for x in (-184.15, 72.4):
        for z in (-60, 236): O.append((f.T(tra(x, -347.8, z)), "fourreau", .6))
    return O


def tiges():
    """Quatre tiges du reglage de hauteur, sous le bac (elles coulissent dans les fourreaux)."""
    t = P.tour([(8, 0), (8, 56.6)], 8, "acier", dessus=False, dessous=True).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])); return [t.T(tra(x, -374.0, z)) for x in (-184.15, 72.4) for z in (-60, 236)]


# ------------------------------------------------------------------ articulation du dossier
def flasque(cote):
    """Plaque noire boulonnee sur le bac, un de chaque cote. Dans S ; cote : +1 exterieur, -1 allee."""
    c = [(-97, -234), (-14, -234), (-8, -228), (-9, -190), (-34, -166)] + [(-75 + 21 * math.cos(t), -137 + 21 * math.sin(t)) for t in np.linspace(math.radians(18), math.radians(168), 6)] + [(-98, -176)]; M = np.array([[0, 0, 1.0, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1]]); q = plaque([(-z, y) for z, y in c], 5.0, .7, "alu_anodise_noir").T(M); return q.T(tra(212.4, 0, 0)) if cote > 0 else q.T(tra(-217.4, 0, 0))


def patte_flasque(cote):
    """Cale d'acier entre le bac et la plaque : la plaque est vraiment portee."""
    b = caisson(BAC - .3, 212.6, -88, -22, -230, -213, 1.5, .8, 2, "alu_anodise_noir"); return b if cote > 0 else b.T(tra(-(BAC + 212.3), 0, 0))


def bras_dossier(cote):
    """Biellette polie le long du bas du dossier, avec son axe et son chapeau. Dans D (X, h, f)."""
    c = [(13 * math.cos(t) - 1, 13 * math.sin(t)) for t in np.linspace(math.pi * .98, math.pi * 2.02, 7)] + [(8, 118), (3, 126), (-7, 126), (-11, 118)]; b = plaque(c, 4.0, .9, "chrome"); ax = P.tour([(15.5, 4.0), (15.5, 5.6), (14.6, 6.4), (6.0, 6.4), (5.4, 5.6)], 14, "chrome", dessus=True); e = P.tour([(10, -7.6), (10, 0.2)], 10, "acier", dessus=False); p = b + ax + e; M = np.array([[0, 0, 1.0 * cote, 0], [0, 1, 0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1]]); return p.T(M).T(tra(cote * 222.6, 0, 0))


def moyeu_accoudoir():
    """Entre le flanc du dossier et l'accoudoir. Axe X, origine a la charniere (dans D)."""
    return P.tour([(24, 0), (24, 3.6), (22.8, 4.8)], 24, "alu_anodise_noir", dessus=False).T(np.array([[0, 0, -1.0, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]]))


def bout_accoudoir():
    """Embout en aluminium satine au bout du bras. Dans D quand il est releve : le long de +h."""
    p = P.coussin(50.5, 41, 11, [(.6, 0), (0, .6), (0, 6.4), (1.6, 8.0)], k=4, fin="alu_satine"); d = P.coussin(50.5, 41, 11, [(.6, 0)], k=4, fin="alu_satine").T(np.diag([1, 1, -1.0, 1])); d.uv = [[(a + 300, b) for a, b in u] for u in d.uv]; return p + d


# ------------------------------------------------------------------ ceintures
def languette(l=47.0, fin="acier_ceinture"):
    """Languette : barre large prise dans l'ourlet de la sangle, col, tete. A plat, Z vers le haut, la tete vers +Y ; origine au bout de la sangle."""
    return plaque([(-l / 2 - 4, -11), (l / 2 + 4, -11), (l / 2 + 4, 2.5), (13, 13), (10.5, 34), (-10.5, 34), (-13, 13), (-l / 2 - 4, 2.5)], 2.6, .6, fin)


def reglage(l=47.0, fin="acier_ceinture", patte=62.0):
    """Boucle de reglage de la ceinture (photo EB655) : deux joues en trapeze, rouleau noir, barre avant, tirette. Z vers l'exterieur, sangle suivant Y, tirette vers +Y."""
    j = [(-21, -2.6), (18, -2.6), (22, 2), (12, 13.5), (-8, 13.5), (-21, 3)]; M = np.array([[0, 0, 1.0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]); jo = plaque(j, 2.6, .6, fin).T(M); O = [jo.T(tra(l / 2 + 1.0, 0, 0)), jo.T(tra(-l / 2 - 3.6, 0, 0))]; h = l / 2 + 1.2
    O.append(balaye(np.array([(-h, -5, 6.4), (h, -5, 6.4)]), 4.6, 10, "noir_satin", bouts=False, lg=1e9)); r = lambda a, b: [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)]; O.append(plaque(r(2 * h, 7.0), 3.4, .8, fin).T(tra(0, 13.4, 2.6))); O.append(plaque(r(2 * h, 5.0), 2.4, .6, fin).T(tra(0, -17.4, 1.0))); O.append(plaque([(-12.5, -patte / 2), (12.5, -patte / 2), (12.5, patte / 2 - 3), (9.5, patte / 2), (-9.5, patte / 2), (-12.5, patte / 2 - 3)], 1.8, .4, "sangle").T(rot("X", -2.0)).T(tra(0, 18 + patte / 2, 4.2))); return somme(O)


def boucle_ceinture(n=36):
    """Boucle tournante a cinq verrous : corps, couronne a neuf lobes. Rend (corps, couronne) ; Z = axe, base en z = 0."""
    corps = P.tour([(23.5, 0), (25.8, 1.6), (25.8, 13.4)], 24, "noir_brillant", dessus=False, dessous=True); lob = lambda t, i, r: r + (0 if r < 27.0 else 1.7 * (1 if (int(round((t * n / (2 * math.pi)))) % 4) in (0, 1) else -1)); cour = P.tour([(26.3, 13.8), (31.4, 15.2), (31.4, 18.6), (29.6, 21.2), (23.0, 22.6), (20.4, 20.9), (15.4, 20.9), (14.2, 22.0), (11.5, 22.6)], n, "noir_brillant", dessus=True, dessous=True, rayon=lob, a0=0.0); return corps, cour


# ------------------------------------------------------------------ poignees
def palette(l=104.0, fin="noir_satin", pied=-5.0):
    """Levier de reglage : moyeu rond et palette arrondie, le long de +X ; Z = vers l'allee. Origine au moyeu."""
    c = [(-11 * math.cos(t), -11 * math.sin(t)) for t in np.linspace(-1.05, 1.05, 6)]; h = [(6, 9.6), (32, 7.4), (l - 34, 9.2), (l - 8, 9.4), (l, 4), (l, -3), (l - 8, -8), (l - 34, -7.2), (32, -6.2), (6, -9.6)]; q = c + h[::-1]; p = plaque(q, 9.0, 1.6, fin); m = P.tour([(10.0, pied), (10.0, 0.2)], 14, fin, dessus=False, dessous=False); v = P.tour([(6.4, 9.0), (6.4, 10.0), (4.6, 11.4)], 12, "acier", dessus=True); return p + m + v


def poignee_avant():
    """Barre en T sous l'avant de l'assise (figure 7.3.19) : tige d'acier et petite barre noire a bouts ronds. Dans S."""
    t = balaye(coude([(0, -341, 286.5), (0, -341, 318), (0, -330, 350)], 14, 30), 4.6, 8, "acier", lg=1e9, bouts=False); g = balaye(np.array([(-46, -329.5, 351), (-43, -329.5, 351), (-32, -329.5, 351), (32, -329.5, 351), (43, -329.5, 351), (46, -329.5, 351)]), [4.4, 7.6, 6.2, 6.2, 7.6, 4.4], 12, "noir_mat", lg=1e9); return t + g


def interrupteur_chauffage():
    """Plaque, cadre et bascule II O I (figure 7.3.18). Z vers le dehors, X vers la droite de celui qui regarde. Rend (plaque et cadre, bascule)."""
    pl = P.coussin(66, 40, 7, [(0, -6), (0, .9), (.7, 1.6)], k=4, fin="noir_satin").T(tra(0, 2.0, 0)); c = P.coussin(30, 18.5, 3.4, [(.4, 1.6), (0, 2.0), (0, 3.4), (.9, 4.2), (2.7, 4.2), (3.1, 3.7), (3.1, 1.2)], k=4, fin="noir_satin", dessus=False); n = 9; X = np.linspace(-11.3, 11.3, n); z = 4.2 + np.abs(X) ** 1.4 * .055; ys = [-6.0, -5.5, 5.5, 6.0]; G = np.array([[(x, y, zz + (0 if abs(y) < 5.8 else -.5)) for x, zz in zip(X, z)] for y in ys]); zb = 1.75 + np.abs(X) * .13; G = np.concatenate([[[(x, -6.0, q) for x, q in zip(X, zb)]], G, [[(x, 6.0, q) for x, q in zip(X, zb)]]]); b = P.nappe(G, "noir_mat")
    for k in (0, n - 1): q = [(X[k], y, zz) for y, zz in zip([-6, -6, -5.5, 5.5, 6, 6], [zb[k], z[k] - .5, z[k], z[k], z[k] - .5, zb[k]])]; f = tuple(range(6))[::-1] if k else tuple(range(6)); b.ajoute(q, [f], [[(200 + 30 * k + q[i][1], q[i][2]) for i in f]], "noir_mat")
    return pl + c, b


# ------------------------------------------------------------------ dos rigide : corps en bouteille qui monte derriere l'appuie-tete
from scipy.interpolate import PchipInterpolator as _P
_h = np.array([-24, 60, 200, 330, 425, 452, 470, 490, 573, 630, 652, 662, 667.0]); _r = _P(_h, [190, 197, 201, 193, 177, 168, 148, 126, 79, 47, 33, 22, 11.0])      # demi-largeur au pied
_g = _P([-24, 40, 200, 330, 450, 540, 573, 592, 622, 660, 667], [-63, -66, -72.5, -78, -84, -90, -101, -111.5, -112.5, -105.5, -103])      # dessous, 1 mm derriere la coque et l'appuie-tete
_a = _P([-24, 40, 120, 200, 330, 450, 540, 600, 640, 658, 667], [-76, -91, -99, -104, -110, -115, -119, -122, -122, -119, -114.0])      # crete arriere


def contour_dos(sig=15.0):
    """Moitie droite du contour du dos rigide, du pied (i = 0) a la pointe sur l'axe : courbe lisse, epaules et pointe arrondies. Rend (points (x, h), normales vers le dehors) sur une courbe dense."""
    h = np.linspace(-24, 667, 6000); p = np.stack([_r(h), h], 1); p = np.vstack([p, [[0, 675.0]]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = 4000; t = np.linspace(0, s[-1], n); q = np.stack([np.interp(t, s, p[:, i]) for i in range(2)], 1); bas = 2 * q[0] - q[1:601][::-1]; haut = q[::-1][1:601] * [-1, 1]
    from scipy.ndimage import gaussian_filter1d
    q = gaussian_filter1d(np.vstack([bas, q, haut]), sig / (t[1] - t[0]), axis=0)[600:600 + n]; q[-1, 0] = 0; d = np.gradient(np.vstack([q, q[-2:-1] * [-1, 1]]), axis=0)[:-1]; d /= np.linalg.norm(d, axis=1, keepdims=True); return q, np.stack([d[:, 1], -d[:, 0]], 1)


def dos_rigide(n=33, biseau=15.0):
    """Corps du dos, dans D (X, h, f) : le contour lisse, un bord arrondi de largeur constante tout autour (anneaux paralleles au contour), un fond a peine bombe. Le dessous, colle au cuir, n'a pas de faces.
    Rend (piece, normales par coin, bout du pied)."""
    q, m = contour_dos(); ds = np.linalg.norm(np.diff(q, axis=0), axis=1); s = np.r_[0, np.cumsum(ds)]; an = np.unwrap(np.arctan2(m[:, 1], m[:, 0])); k = np.abs(np.gradient(an, s)); w = np.sqrt(k + 8e-4); F = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * ds)]; i = np.unique(np.searchsorted(F, np.linspace(0, F[-1], n + 1) - 1e-9)); i[-1] = len(q) - 1; q, m = q[i], m[i]; m[-1] = (0, 1); m[0] = (1, 0); n = len(q) - 1
    th = np.radians([0, 32, 62, 90]); C, NN, UV = [], [], []
    for (x, h), (nx, nh) in zip(q, m):
        hi = min(max(h, -24), 667); g = float(_g(hi)); a0 = float(_a(min(max(h - biseau * nh, -24), 660))); pr = min(13.0, (g - a0) * .62); P_, N_, U_ = [], [], []; larg = 0.0; prec = None
        li = biseau if nh < .999 else biseau
        for t in th:
            r = li * (1 - math.sin(t)); f = a0 + pr * (1 - math.cos(t)); v = np.array([x - nx * r, h - nh * r, f]); nn = np.array([nx * math.sin(t) / li, nh * math.sin(t) / li, -math.cos(t) / pr]); nn /= np.linalg.norm(nn); larg += 0 if prec is None else float(np.linalg.norm(v - prec)); prec = v; P_.append(v); N_.append(nn); U_.append((x + nx * (larg - li), h + nh * (larg - li)))
        v = np.array([x, h, g]); larg += abs(g - prec[2]); P_.append(v); N_.append(np.array([nx, nh, 0.0])); U_.append((x + nx * (larg - li), h + nh * (larg - li))); C.append(P_); NN.append(N_); UV.append(U_)
    C, NN, UV = np.array(C), np.array(NN), np.array(UV); V, F_, U, No = [], [], [], []; idx = {}
    def pt(cle, v): idx.setdefault(cle, len(V)) == len(V) and V.append(v); return idx[cle]
    bomb = lambda i: 3.0 * min(1.0, C[i, 0, 0] / 120)
    for sg in (1, -1):
        def S_(i, j): return pt((i, j, sg if i < n else 0), C[i, j] * [sg, 1, 1])
        def nor(i, j): return NN[i, j] * [sg, 1, 1]
        def M_(i): return pt((i, "m"), np.array([0, C[i, 0, 1], C[i, 0, 2] - bomb(i)]))
        def pose(f, no, uv): F_.append(tuple(f if sg < 0 else f[::-1])); No.append(np.array(no if sg < 0 else no[::-1])); U.append([tuple(map(float, x)) for x in (uv if sg < 0 else uv[::-1])])
        dr = np.array([0, 0, -1.0])
        for i in range(n):
            for j in range(4): c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; pose([S_(*k_) for k_ in c], [nor(*k_) for k_ in c], [UV[k_] for k_ in c])
            f = [M_(i), S_(i, 0), S_(i + 1, 0)] + ([M_(i + 1)] if i < n - 1 else []); pose(f, [dr, nor(i, 0), nor(i + 1, 0)] + ([dr] if i < n - 1 else []), [(0, C[i, 0, 1]), UV[i, 0], UV[i + 1, 0]] + ([(0, C[i + 1, 0, 1])] if i < n - 1 else []))
    p = Piece(); p.ajoute(np.array(V), F_, U, "coque_siege")
    g0 = np.array([C[0, j] for j in range(5)]); L = np.vstack([g0[::-1], [[0, C[0, 0, 1], C[0, 0, 2] - bomb(0)]], g0 * [-1, 1, 1]]); b = Piece(); k = len(L); b.ajoute(L, [(k - 1 - i, k - 2 - i, i + 1, i) for i in range((k - 1) // 2 - 1)] + [((k - 1) // 2 + 1, (k - 1) // 2, (k - 1) // 2 - 1)], [[(1500 + L[z, 0], L[z, 2]) for z in (k - 1 - i, k - 2 - i, i + 1, i)] for i in range((k - 1) // 2 - 1)] + [[(1500 + L[z, 0], L[z, 2]) for z in ((k - 1) // 2 + 1, (k - 1) // 2, (k - 1) // 2 - 1)]], "coque_siege"); return p, No, b


# ------------------------------------------------------------------ rails
def rail(L=1041.4):
    """Rail complet, 33,5 mm de large, dessus en z = 0, le long de Y. Quatre troncons identiques."""
    s = [(-16.75, -5.8), (-16.75, -.5), (-16.25, 0), (-5.4, 0), (-4.9, -.5), (-4.9, -5.2), (4.9, -5.2), (4.9, -.5), (5.4, 0), (16.25, 0), (16.75, -.5), (16.75, -5.8)]; y = np.array([0, L / 4]); return P.nappe(np.array([[(x, b, z) for x, z in s] for b in y]), "alu_rail"), s


def rails(x0, z0=533.4, y0=-393.45, L=1041.4):
    """Un rail complet dans S, d'axe X = x0, de z0 vers l'arriere : quatre troncons aux memes pixels et deux bouts. Rend [(piece, cle)]."""
    p, s = rail(L); M = np.array([[-1, 0, 0, x0], [0, 0, 1, y0], [0, -1, 0, z0], [0, 0, 0, 1.0]]); M[0, 0] = 1; M[2, 1] = -1; O = [(p.T(M @ tra(0, i * L / 4, 0)), "rail") for i in range(4)]; C = [(-16.75, -5.8), (-16.75, -.5), (-16.25, 0), (-5.4, 0), (-4.9, -.5), (-4.9, -5.2), (-4.9, -5.8)]
    for b, sg in ((0.0, -1), (L, 1)):
        for m in (1, -1):
            c = [(m * x, z) for x, z in C]; V = np.array([(x, b, z) for x, z in c]); f = tuple(range(len(c))); a = geo.aire(c); f = f if (a > 0) == (sg < 0) else f[::-1]; T = [f]; O.append((Piece().ajoute(V, T, [[(V[i][0] * m + 40, V[i][2]) for i in t] for t in T], "alu_rail").T(M), "rail_bout%d%d" % (sg > 0, m > 0)))
    return O
