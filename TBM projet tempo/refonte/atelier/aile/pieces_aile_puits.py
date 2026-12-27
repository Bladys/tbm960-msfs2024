# -*- coding: utf-8 -*-
"""Module « puits » : poche ronde de la roue, tranchee de la jambe et du verin, paliers de la jambe, axe de l'oeil du verin, porte de jambe et porte basse avec leurs cols de cygne, leur bielle et leurs ferrures.
Aile GAUCHE, train SORTI, amortisseur detendu. Les portes sont dessinees FERMEES sur la peau d'intrados puis ramenees sorties par G.de_ferme : elles ferment donc au ras de la peau.

Formes relevees sur des photos dont la camera a ete calee : N850BN en vol (poche, pli du plafond, vis, echancrure, goussets), vue officielle du verin (etoile de l'oeil, raidisseurs), photo Daher « trappe basse b » d'un TBM 960
(cols, equerre, bandes en biseau des portes, ferrures de la porte basse), photo Daher « c » (contour de la porte de jambe vu de l'exterieur), photo Daher « e » (ame peinte en clair : la tranchee n'est pas verte), D-FBNV et photo officielle du TBM 960 en vol (contours, fentes de la levre)."""
import math
import numpy as np
import bpy, bmesh
from mathutils import Matrix
from geo import *
from formes import *
import cotes_aile as G
import mouv_aile_jambe as MJ                                                          # bout fixe du flexible du verin
import tolerie as T
from fonte import cylindre, prisme, plan, union, moins, inter, coule, pave

RD = math.pi / 180; I4 = np.eye(4); UX, UY, UA = (1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0)
CX, CA = G.PUITS_ROUE["centre"]; R_P = G.PUITS_ROUE["r"] + .04                         # paroi de la poche : derriere le bord plie de la peau
TOIT = .10                                                                            # doublage du plafond de la tranchee, sous la face exterieure de l'extrados
AV = -145.0                                                                           # face arriere du longeron avant
BLANC, PEINT, NID, LAQUE = "puits_blanc", "fuselage_ext", "porte_tissee", "train_laque"
STATIONS = (53.4, 62.2, 71.0)                                                         # nervures : moyenne de N850BN (52,4 ; 61,2) et de la vue officielle du verin (54,8 ; 63,4 ; 71)
VB = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
J_, B_ = G.de_ferme("porte_jambe"), G.de_ferme("porte_basse")
P3 = lambda *p: np.array(p, float)
lin = np.linspace


def ame(x): return G.LONGERON_AR(x) + .15                                             # face avant du doublage de l'ame du longeron arriere
def yb(x, a): x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); return G.peau(x.ravel(), a.ravel(), "b", 0)[:, 1].reshape(x.shape)
def yh(x, a): x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); return G.peau(x.ravel(), a.ravel(), "h", 0)[:, 1].reshape(x.shape)


# ================================================================== outils
def bouge(o, M):
    """deplace un objet Blender (metres, repere Blender) par une matrice de H (pouces) ; ses normales suivent"""
    B = np.eye(4); M = np.asarray(M, float); B[:3, :3] = M[:3, :3]; B[:3, 3] = M[:3, 3] * IN; o.data.transform(Matrix((VB @ B @ VB.T).tolist())); o.data.update(); return o


def nappe(P, fin, uv, sens, garde=None):
    """grille de points (m, n, 3) -> faces tournees vers le point sens ; garde(i, j) : faces a garder"""
    P = np.asarray(P, float); m, n = P.shape[:2]; F, U = [], []
    for i in range(m - 1):
        for j in range(n - 1):
            if garde is not None and not garde[i, j]: continue
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; X = np.array([P[a] for a in q]); N = np.cross(X[2] - X[0], X[3] - X[1])
            if N @ (np.asarray(sens, float) - X.mean(0)) < 0: q = q[::-1]
            F.append([a * n + b for a, b in q]); U.append([tuple(uv[a, b]) for a, b in q])
    return propre(Piece().ajoute(P.reshape(-1, 3), F, U, fin))


def profile(P, U, V, prof, fin):
    """solide de section constante : prof [(u, v)] place aux points P suivant les vecteurs U et V (un par point ou un seul)"""
    P = np.asarray(P, float); n, m = len(P), len(prof); U, V = (np.broadcast_to(np.asarray(q, float), P.shape) for q in (U, V)); X = np.stack([P + u * U + v * V for u, v in prof], 1).reshape(-1, 3)
    L = longueur(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; pr = np.asarray(prof, float); H = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[pr, pr[:1]], axis=0), axis=1))]; F, W = [], []
    for i in range(n - 1):
        for q in range(m): r = (q + 1) % m; F.append((i * m + q, (i + 1) * m + q, (i + 1) * m + r, i * m + r)); W.append([(L[i], H[q]), (L[i + 1], H[q]), (L[i + 1], H[q + 1]), (L[i], H[q + 1])])
    for i, s in ((0, 40), (n - 1, 60)): F.append(tuple(i * m + q for q in range(m))); W.append([(s + x, y) for x, y in prof])
    return Piece().ajoute(X, F, W, fin)


def plan_x(x): return np.array([[0, 0, 1.0, x], [0, 1.0, 0, 0], [-1.0, 0, 0, 0], [0, 0, 0, 1.0]])      # contour (-a, y) extrude suivant x


def rivets(P, n, r=.085, fin="visserie"):
    """tetes rondes basses aux points P, normale n ; dessous ouvert, contre la tole"""
    q = revolution([(0, r), (.50 * r, .78 * r), (.80 * r, 0)], 5, fin, seuil=70); return somme([q.T(repere(p, n)) for p in P])


def vis(r, e, R, h, fin="acier_sombre", rt=0.0, t=0.0, n=8):
    """tete ou ecrou six pans (rayon R sur angles, hauteur h) sur rondelle (rayon r, epaisseur e), bout de filet (rayon rt, longueur t) ; dessous ouvert, contre la piece"""
    q = revolution([(0, r), (e, r), (e, R * .8)], n, fin) + revolution([(e, R), (e + h * .84, R), (e + h, R * .86), (e + h, .9 * rt)], 6, fin, seuil=20)
    return q + revolution([(e + h - .02, rt), (e + h + t, rt), (e + h + t + .035, 0)], 6, fin, seuil=20) if rt else q


def gradins(C, prof, fin, fond=True, dessous=False):
    """boucles empilees sur un contour plan : prof = [(retrait vers l'interieur, hauteur), ...] ; fond : ferme la derniere boucle, dessous : la premiere"""
    P = [tuple(q) for q in C]; P = P if aire(P) > 0 else P[::-1]; m = len(P); B = [np.array(rentre(P, e) if abs(e) > 1e-6 else P) for e, _ in prof]; V = np.concatenate([np.c_[b, np.full(m, z)] for b, (_, z) in zip(B, prof)])
    L = np.r_[0, np.cumsum([math.dist(P[i], P[(i + 1) % m]) for i in range(m)])]; h = np.r_[0, np.cumsum([math.hypot(prof[k + 1][0] - prof[k][0], prof[k + 1][1] - prof[k][1]) for k in range(len(prof) - 1)])]; F, U = [], []
    for k in range(len(prof) - 1):
        for i in range(m): j = (i + 1) % m; F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); U.append([(L[i] + 30, h[k]), (L[i + 1] + 30, h[k]), (L[i + 1] + 30, h[k + 1]), (L[i] + 30, h[k + 1])])
    if fond: k = len(prof) - 1; F.append(tuple(k * m + i for i in range(m))); U.append([tuple(q) for q in B[-1]])
    if dessous: F.append(tuple(reversed(range(m)))); U.append([(-q[0] + 90, q[1]) for q in B[0][::-1]])
    return Piece().ajoute(V, F, U, fin)


def fonte(f, lo, hi, nom, n, fin, M=None, pas=.05):
    """piece moulee sans trou : quand une face plane tombe juste sur la grille de calcul, le maillage garde une fente ; on decale alors un peu la grille"""
    for k in range(7):
        o = coule(f, np.asarray(lo, float) - np.array([.0137, .0171, .0113]) * (k + 1), hi, nom, n, fin, M, pas); b = bmesh.new(); b.from_mesh(o.data); mal = sum(1 for e in b.edges if len(e.link_faces) != 2) + sum(1 for v in b.verts if not v.link_faces); b.free()
        if not mal: return o
        if k < 6: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    print("   fente restante :", nom, mal); return o


def clairseme(Q, d, ferme=True):
    """garde un point tous les d au moins : les arcs denses restent des arcs"""
    Q = np.asarray(Q, float); g = [0]
    for i in range(1, len(Q)):
        if np.linalg.norm(Q[i] - Q[g[-1]]) >= d: g.append(i)
    if ferme and len(g) > 3 and np.linalg.norm(Q[g[-1]] - Q[0]) < d: g.pop()
    return Q[g]


def anneau(C, e, ferme=True):
    """contour direct rentre de e, sans les boucles que font les coins serres"""
    D = T.serre(C, .7, .7, ferme); Q = T.decale(D, -e, ferme); return clairseme(Q[T.distance(Q, D, ferme) > e - .03], .22, ferme)


# ================================================================== 1. poche ronde
H_PLI = 8.1                                                                           # [M] N850BN, onze points du pli de 184 a 280 degres : 7,9 a 8,3 in au-dessus du bord, donc parallele a la peau d'intrados et non au plafond ; [E] cote nez
_PAN = G.pchip([0, 6.4, 7.5, 8.4, 9.2, 10.0, 10.5], [0, 0, .035, .18, .48, 1.0, 1.4])      # pan arrondi entre le plafond et le pli
_DD = lin(0, 360, 73); _XM, _AM = CX + R_P * np.cos(_DD * RD), CA + R_P * np.sin(_DD * RD); _CHUTE = np.maximum(yh(_XM, _AM) - G.PLAFOND_PUITS - yb(_XM, _AM) - H_PLI, 0)
def _poids(d): return np.interp(d, [0, 43, 62, 281.5, 303.5, 317, 360], [0, 0, 1, 1, .55, 0, 0])      # le pan s'efface vers le passage de la tranchee
def y_fond(x, a):
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); r = np.hypot(x - CX, a - CA); d = np.degrees(np.arctan2(a - CA, x - CX)) % 360
    return yh(x, a) - G.PLAFOND_PUITS - _PAN(np.minimum(r, 10.5)) * _poids(d) * np.interp(d, _DD, _CHUTE)


def sur_mur(t, r=R_P): t = np.asarray(t, float) * RD; return CX + r * np.cos(t), CA + r * np.sin(t)
D_FIN = 307.5; _OT = np.array([(np.degrees(np.arctan2(a - CA, x - CX)) % 360, np.hypot(x - CX, a - CA)) for x, a in G.OUVERTURE_TRAIN]); _OT = _OT[(_OT[:, 0] > 276) & (_OT[:, 0] < D_FIN + 3) & (_OT[:, 1] < 10.6)]; _OT = _OT[np.argsort(_OT[:, 0])]      # la paroi s'arrete a la dent arriere de l'ouverture
def r_mur(d): d = np.asarray(d, float); return np.where(d > 280, np.maximum(np.interp(d, _OT[:, 0], _OT[:, 1]) + .04, R_P), R_P)      # elle suit l'epaulement de l'ouverture : .2 in de plus que le cercle entre 284 et 307 degres
def h_coupe(d): return np.interp(d, [281.5, 286.3, D_FIN], [7.2, 4.4, .06])            # echancrure octogonale : hauteur du bord libre au-dessus de la peau [M] N850BN
def _mur(u, v): d = np.asarray(u, float) / R_P / RD; x, a = sur_mur(d, r_mur(d % 360)); return np.stack([x, yb(x, a) + v, a], 1)
MUR = T.CarteFonction(_mur, lambda u, v: np.stack([-np.cos(u / R_P), 0 * u, -np.sin(u / R_P)], 1))
FOND = T.CarteFonction(lambda u, v: np.stack([u, y_fond(u, v), v], 1))                 # u = x, v = a : la normale regarde vers le bas
FENTES = [(166.5, 171.5, .20, .42), (179.0, 191.5, .16, .40)]; TROU = (199.0, .50, .17)      # [M] photo officielle du 960 : deux fentes et un trou dans la levre cote fuselage


def p_mur():
    d = np.r_[32, lin(37, 281.5, 50)]; x, a = sur_mur(d); top = np.where(d < 42.9, yh(x, a) - TOIT, y_fond(x, a)) + .03 - yb(x, a); u = lambda q: np.asarray(q, float) * RD * R_P
    bas = lin(32, D_FIN, 57); C = np.concatenate([np.stack([u(bas), 0 * bas + .06], 1), [(u(299), h_coupe(299)), (u(286.3), 4.4)], np.stack([u(d), top], 1)[::-1]])
    tr = [T.arrondi([(u(a0), h0), (u(a1), h0), (u(a1), h1), (u(a0), h1)], .10, .06) for a0, a1, h0, h1 in FENTES] + [np.array(cercle(u(TROU[0]), TROU[1], TROU[2], 14))]
    return T.tole("PUITS_POCHE", MUR, C, tr, d0=-.06, d1=0, maille=(2.0, 3.4), bord=(1.0, 3.0), biseau=.015, fin=PEINT, fin_dos=BLANC, fin_chant=PEINT)


def p_fond():
    d = lin(43.2, 281.5, 49); x, a = sur_mur(d, R_P + .03); C = np.concatenate([np.stack([x, a], 1), [(46.2, -164.5), (48.0, -162.9)], np.stack([np.full(5, 48.0), lin(-160.0, -151.5, 5)], 1)])
    p = 238.3 / 48; r = [np.stack(sur_mur(43.2 + p * np.arange(k0, k1, s), q), 1) for q, k0, k1, s in ((9.62, 1, 50, 1), (9.2, 1, 51, 1), (8.4, 1, 52, 1), (7.4, 1, 53, 2))]      # memes angles que la paroi : triangles reguliers dans le pan arrondi
    return T.tole("PUITS_POCHE_PLAFOND", FOND, C, d0=-.07, d1=0, maille=(2.6, 2.6), bord=(1.0, 1.0), biseau=.02, fin=PEINT, fin_chant=PEINT, dos=False, aretes=r)


def p_fentes():
    """fond sombre derriere les fentes et le trou de la levre"""
    d = lin(160, 206, 8); x, a = sur_mur(d, R_P + .42); y = yb(x, a); P = np.array([np.stack([x, y + h, a], 1) for h in (.05, 2.0)]); return garde_sens(nappe(P, "noir_mat", np.stack([np.tile(d * .18, (2, 1)), np.repeat([[0.], [2.]], 8, 1)], -1), (CX, -23, CA)))


def p_vis_poche():
    """deux rangees de vis sombres : sur le pli du plafond et juste au-dessus du bord"""
    v = revolution([(0, .175), (.045, .165), (.085, .110), (.045, .055), (.045, 0)], 11, "acier_phosphate", seuil=30); q = Piece()
    for d in (74, 98, 122, 146, 170, 193, 218, 256): x, a = sur_mur(d, R_P); q = q + v.T(repere((x, float(y_fond(x, a)) - .40, a), (-math.cos(d * RD), 0, -math.sin(d * RD))))
    for d, h in ((40, .70), (64, .70), (88, .70), (112, .70), (134, .60), (157, .35), (221, 1.70), (261, .70), (287.5, 3.70), (299, .95)): x, a = sur_mur(d, float(r_mur(d))); q = q + v.T(repere((x, float(yb(x, a)) + h, a), (-math.cos(d * RD), 0, -math.sin(d * RD))))
    return garde_sens(q)


# ================================================================== 2. tranchee
def _bord(x, avant):
    O = np.array(sorted([tuple(p) for p in G.OUVERTURE_TRAIN if np.hypot(p[0] - CX, p[1] - CA) > 10.05 and (p[1] > -160) == avant])); return np.interp(x, O[:, 0], O[:, 1])
def bord_av(x): return _bord(x, True)
def bord_ar(x): return _bord(x, False)


def p_tranchee():
    """doublages clairs : ame du longeron arriere, longeron avant, plafond, cloison devant la poche, bout exterieur, fond derriere la poche"""
    v = (66, -17.6, -156); X = np.r_[36, 40, 44, 47.9, 50.55, 53.4, 56.4, 57, 60, 63, 66, 66.8, 71, 75, 80, 84.3]; A = ame(X); bas = np.where((X > 56.5) & (X < 66.7), .13, .06); q = Piece()
    P = np.array([np.stack([X, yb(X, A) + bas, A], 1), np.stack([X, yh(X, A) - TOIT, A], 1)]); q = q + nappe(P, BLANC, np.stack([P[..., 0], P[..., 1]], -1), v)
    x = X[4:]; P = np.array([np.stack([x, yb(x, AV) + .06, 0 * x + AV], 1), np.stack([x, yh(x, AV) - TOIT, 0 * x + AV], 1)]); q = q + nappe(P, BLANC, np.stack([P[..., 0] + 200, P[..., 1]], -1), v)
    x = X[3:]; t = lin(0, 1, 8)[:, None]; a = AV + (ame(x) - AV) * t; xx = np.broadcast_to(x, a.shape); P = np.stack([xx, yh(xx, a) - TOIT, a], -1); q = q + nappe(P, BLANC, np.stack([xx + 400, a], -1), v)
    x = X[:4]; t = lin(0, 1, 3)[:, None]; a = -162.4 + (ame(x) + 162.4) * t; xx = np.broadcast_to(x, a.shape); P = np.stack([xx, yh(xx, a) - TOIT, a], -1); q = q + nappe(P, BLANC, np.stack([xx + 400, a + 40], -1), (42, -20, -165))
    C = np.array([(50.55, AV), (50.55, -148.0), (50.55, float(bord_av(50.55)) + .15), (CX + R_P * math.cos(32 * RD), CA + R_P * math.sin(32 * RD))]); P = np.array([np.stack([C[:, 0], yb(C[:, 0], C[:, 1]) + .06, C[:, 1]], 1), np.stack([C[:, 0], yh(C[:, 0], C[:, 1]) - TOIT, C[:, 1]], 1)]); q = q + nappe(P, BLANC, np.stack([P[..., 2] - P[..., 0] + 700, P[..., 1]], -1), (60, -17.6, -175))
    for x0, a0, a1, s in ((84.3, AV, ame(84.3), (60, -17, -156)), (36.0, -165.25, ame(36.0), (60, -20, -166.5))):
        a = lin(a0, a1, 7); xx = np.full(7, x0); P = np.array([np.stack([xx, yb(xx, a) + .06, a], 1), np.stack([xx, yh(xx, a) - TOIT, a], 1)]); q = q + nappe(P, BLANC, np.stack([P[..., 2] + 900 + x0, P[..., 1]], -1), s)
    x = lin(56.45, 66.75, 9); a = np.array([ame(x), np.minimum(bord_ar(x), ame(x)) - .12]); xx = np.tile(x, (2, 1)); P = np.stack([xx, yb(xx, a) + .165, a], -1); q = q + nappe(P, BLANC, np.stack([xx + 1100, a], -1), (62, -60, -166.5))      # entre l'ame et le bord plie, la ou l'ouverture passe derriere l'ame
    return garde_sens(q)


def nervure(x, gousset, h=1.15):
    """nervure transversale : pied avant plein jusqu'au bord de l'ouverture, talon sous le plafond, gousset sur l'ame ; semelle sur le bord libre"""
    af = float(bord_av(x)) + (.48 if x > 70 else .26); ar = float(ame(x)); yt = lambda a: float(yh(x, a)) - h; d, y1 = gousset
    L = np.array([(-af, float(yb(x, af)) + .10), (-af, yt(af) - .9), (-af + .9, yt(af - .9))] + [(-a, yt(a)) for a in lin(af - 2.6, ar + d, 4)] + [(-ar + .02, y1)]); R = [0, .5, .5] + [0] * (len(L) - 5) + [.8, 0]
    L = np.concatenate([L[:1], np.array(adouci([tuple(p) for p in L], R, 30))[1:-1], L[-1:]])
    haut = [(-a, float(yh(x, a)) - .07) for a in lin(ar, AV, 6)]; C = [tuple(p) for p in L] + [(-ar + .02, haut[0][1])] + haut[1:-1] + [(-AV - .02, haut[-1][1]), (-AV - .02, float(yb(x, AV)) + .10)]
    mil = .5 * (float(yb(x, -148)) + float(yh(x, -148))); r, c = (1.55, (148.3, mil - .2)) if af < -150.5 else (min(1.1, .5 * abs(AV - af) - .45), (.5 * (-AV - af), mil))
    q = extrusion(C, -.035, .035, [cercle(*c, r, 16)], BLANC).T(plan_x(x)); s = T.bande(L, .07); q = q + extrusion([tuple(p) for p in s], -.30, .30, (), BLANC).T(plan_x(x))
    return q + revolution([(-.09, r - .01), (-.09, r + .07), (.09, r + .07), (.09, r - .01)], 16, BLANC, ferme=True).T(plan_x(x) @ tra(*c, 0))


def corniere(x, y0, y1, a0, sens=1, l=.55, h=.62, e=.055, cote=1):
    """raidisseur vertical en L sur un longeron ; sens +1 : tourne vers l'avant"""
    C = [(-e / 2, 0), (l, 0), (l, e), (e / 2, e), (e / 2, h), (-e / 2, h)]; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = (cote, 0, 0), (0, 0, sens), (0, -cote * sens, 0); M[:3, 3] = (x, 0, a0 - .015 * sens); z = sorted((-cote * sens * y0, -cote * sens * y1)); return extrusion(C, z[0], z[1], fin=BLANC).T(M)


EQ = [(-.02, .02), (-.02, -.80), (.055, -.80), (.055, -.05), (.75, -.02), (.75, .03)]
def p_raidisseurs():
    q = Piece()
    for x, y0, y1, h in ((42.6, .12, 8.28, .55), (47.0, .12, 1.55, .80), (48.1, .12, 1.15, .80), (57.8, .95, 7.9, .50), (66.6, .95, 7.7, .50), (81.2, .12, 7.5, .62)): a = float(ame(x)); b = float(yb(x, a)); q = q + corniere(x, b + y0, b + y1, a, 1, h=h)
    for x, k, b, h in zip(STATIONS, (2.6, 3.4, 4.0), (.20, .95, .50), (.5, .35, .5)): a = float(ame(x)); q = q + corniere(x, float(yb(x, a)) + b, float(yh(x, a)) - k, a, 1, h=h)
    for x in (57.8, 66.6, 74.6, 81.2): q = q + corniere(x, float(yb(x, AV)) + .12, float(yh(x, AV)) - .15, AV, -1, h=.6)
    for x0, x1 in ((36.2, 53.3), (53.5, 62.1), (62.3, 70.9), (71.1, 84.2)): x = lin(x0, x1, 5); a = ame(x); q = q + profile(np.stack([x, yh(x, a) - TOIT, a], 1), UA, UY, EQ, BLANC)      # cornieres entre le plafond et les ames
    for x0, x1 in ((48.04, 53.33), (53.47, 62.13), (62.27, 70.93), (71.07, 84.2)):         # deux lisses sous le plafond, d'une nervure a l'autre, la premiere butee contre le rebord du plafond de la poche [E]
        for a in (-151.6, -158.4): x = lin(x0, x1, 3); q = q + profile(np.stack([x, yh(x, a) - TOIT, 0 * x + a], 1), UA, UY, [(-.03, .02), (-.03, -.50), (.36, -.50), (.36, -.44), (.03, -.44), (.03, .02)], BLANC)
    for x0, x1 in ((50.7, 53.3), (53.5, 62.1), (62.3, 70.9), (71.1, 84.2)): x = lin(x0, x1, 4); q = q + profile(np.stack([x, yh(x, AV) - TOIT, 0 * x + AV], 1), (0, 0, -1), UY, EQ, BLANC)
    return q


def p_nervures(): return somme([nervure(x, g) for x, g in zip(STATIONS, ((3.4, -17.35), (3.6, -15.6), (2.6, -15.0)))])


def p_rivets():
    q = []
    for x in np.arange(51.5, 84, 1.35): a = float(ame(x)); q.append((x, float(yh(x, a)) - TOIT - .45, a + .055))
    for x, y0, y1 in ((53.4, .8, 4.9), (62.2, 1.35, 5.0), (57.8, 1.35, 7.4), (66.6, 1.35, 7.2), (81.2, .8, 7.0)): a = float(ame(x)); b = float(yb(x, a)); q += [(x + .30, y, a + .04) for y in np.arange(b + y0, b + y1, 1.25)]
    return garde_sens(rivets(q, UA))


# ================================================================== 3. etoile de l'oeil du verin, axe
VF = np.asarray(G.VERIN_FIXE, float); ZE = float(ame(VF[0])); H_MOYEU = float(VF[2] - .56 - ZE)      # repere de l'etoile : (x, y) depuis l'axe de l'oeil, z depuis l'ame vers l'avant ; le moyeu finit juste derriere la rotule de l'oeil
PENTE = float(ame(60) - ame(50)) / 10                                                 # le longeron arriere est un peu en biais


def _nerf(p0, p1, z0, z1, e=.19):
    """nervure effilee du moyeu vers l'ame"""
    p0, p1 = P3(*p0, 0), P3(*p1, 0); u = norme(p1 - p0); L = float(np.linalg.norm(p1 - p0)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, UA, np.cross(u, UA), p0; return prisme([(-.5, -.5), (L, -.5), (L, z1 - .06), (L - .06, z1), (0, z0), (-.5, z0)], M, -e / 2, e / 2, .03)


def contre_ame(f, s=1): n = np.array([PENTE * s, 0, -1.0]); return inter(f, plan((0, 0, -.03), n / np.linalg.norm(n)))


def p_etoile():
    """moyeu a pans et ses nervures, sur l'ame du longeron arriere [M] vue officielle du verin, recentree sur l'oeil"""
    oct_ = lambda r, t=22.5: [(r * math.cos((t + 45 * i) * RD), r * math.sin((t + 45 * i) * RD)) for i in range(8)]; H = H_MOYEU
    f = union(prisme(oct_(2.55), I4, -.5, .13, .04), prisme(oct_(1.72), I4, -.5, H - .74, .10, .10), r=.20); f = union(f, cylindre((0, 0, 0), (0, 0, H - .06), 1.02, .06), r=.12); f = union(f, cylindre((0, 0, 0), (0, 0, H), .56, .03), r=.03)
    B = [((-1.2, -.13), (-5.6, 1.34), 1.05, .26), ((-.9, .87), (-3.9, 2.74), .95, .24), ((.2, 1.2), (.86, 4.75), 1.0, .24), ((-1.45, -.95), (-5.6, -2.08), 1.0, .24), ((.15, -1.2), (.15, -2.85), .95, .30), ((1.25, .85), (3.1, 2.05), .62, .22), ((1.25, -.85), (3.1, -1.9), .62, .22)]
    for b in B: f = union(f, _nerf(*b), r=.14)
    c = T.bande(np.array(souple([(-2.35, -1.15, 0), (-1.75, -1.45, 0), (-1.25, -1.95, 0), (-1.05, -2.75, 0)], .3))[:, :2], .13); f = union(f, prisme([tuple(p) for p in c], I4, -.5, .42, .02), r=.05)
    f = contre_ame(moins(f, cylindre((0, 0, H - .55), (0, 0, H + .2), .378, .01), r=.02)); return fonte(f, (-6.0, -3.2, -.5), (3.5, 5.1, H + .1), "PUITS_BOSSAGE", 2000, BLANC, tra(VF[0], VF[1], ZE), .05)


def p_axe_verin():
    """axe en porte-a-faux, rondelle, ecrou crenele jaune ; la partie prise dans l'oeil et dans le moyeu n'est pas dessinee"""
    M = tra(*VF); r = G.D_AXES["verin"] / 2; q = revolution([(.545, r), (1.02, r), (1.06, r - .04), (1.06, .15), (.86, .15), (.86, 0)], 18, "acier_usine") + revolution([(.555, r), (.555, .60), (.60, .60), (.61, .585), (.61, r)], 20, "noir_satin")
    q = q + revolution([(.605, .566), (.86, .566), (.925, .50), (.925, r - .01)], 6, "cadmium_jaune", seuil=20)
    for i in range(6): q = q + boite((r - .01, .455), (-.115, .115), (.90, 1.02), "cadmium_jaune").T(rot("Z", 60 * i + 30))
    return garde_sens(q.T(M))


def p_fil_verin():
    P = souple([VF + np.array(p) for p in ((.42, .10, .97), (.34, .47, .98), (-.02, .66, .90), (-.24, .78, .76), (-.33, .88, .66))], .30); return balaye(P, .028, 4, "or_verin") + balaye(P + P3(.03, .05, .01), .028, 4, "or_verin")


# ================================================================== 4. paliers de la jambe
AXJ = norme(np.asarray(G.ROTULE_AV, float) - np.asarray(G.ROTULE_AR, float))
def sur_axe(a): return np.asarray(G.ROTULE_AV, float) + AXJ * ((a - G.ROTULE_AV[2]) / AXJ[2])


def palier(nom, a_ame, a_bout, r_trou, R, plaque, vis, triangles, pente=0.0):
    """boite de rotule boulonnee sur un longeron : platine, corps rond, quatre nervures"""
    s = 1 if a_bout > a_ame else -1; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (s, 0, 0), UY, (0, 0, s), sur_axe(a_ame)      # z local : du longeron vers la jambe
    b = (np.linalg.inv(M) @ np.r_[sur_axe(a_bout), 1])[:3]; H = abs(a_bout - a_ame); f = union(prisme(plaque, I4, -.3, .20, .05), cylindre((0, 0, -.2), b, R + .16, .06, R), r=.20)
    for x, y in vis:
        l = math.hypot(x, y); u = norme((x, y, 0)); N = np.eye(4); N[:3, 0], N[:3, 1], N[:3, 2] = u, UA, np.cross(u, UA); f = union(f, prisme([(0, -.1), (l - .34, -.1), (l - .34, .22), (R, max(.24, H - .10)), (0, max(.24, H - .10))], N, -.11, .11, .03), r=.10); f = union(f, cylindre((x, y, -.1), (x, y, .26), .36, .03), r=.06)
    A = np.linalg.inv(M)[:3, :3] @ AXJ * s; f = moins(f, cylindre(b - A * 1.6, b + A * .3, r_trou, .01), r=.01); f = moins(f, cylindre(b - A * .10, b + A * .3, r_trou + .11, .01), r=.02); f = contre_ame(f, 1) if pente else inter(f, plan((0, 0, -.03), (0, 0, -1)))
    c = np.array(plaque); return fonte(f, (c[:, 0].min() - .1, c[:, 1].min() - .1, -.3), (c[:, 0].max() + .1, c[:, 1].max() + .1, H + .1), nom, triangles, LAQUE, M, .05), M


PL_AV = adouci([(-1.75, -1.55), (1.65, -1.55), (1.95, 0), (1.65, 1.75), (-1.75, 1.75), (-2.05, 0)], .45); VIS_AV = [(-1.42, -1.20), (1.32, -1.20), (1.32, 1.38), (-1.42, 1.38)]
PL_AR = adouci([(-2.05, -1.95), (2.05, -1.95), (2.35, 0), (1.95, 2.25), (-1.95, 2.25), (-2.35, 0)], .50); VIS_AR = [(-1.68, -1.55), (1.68, -1.55), (1.60, 1.80), (-1.60, 1.80)]
def p_palier_av(): return palier("PUITS_PALIER_AV", AV, -145.48, .582, .98, PL_AV, VIS_AV, 680)
def p_palier_ar(): return palier("PUITS_PALIER_AR", float(ame(G.ROTULE_AR[0])), -165.09, .647, 1.14, PL_AR, VIS_AR, 720, 1)


def p_vis_paliers(L):
    q = Piece(); e = vis(.30, .05, .27, .22, "cadmium_jaune", .13, .12)
    for M, V, r, a, s in L:
        for i, (x, y) in enumerate(V): q = q + e.T(M @ tra(x, y, .25) @ rot("Z", 17 * i + 8))
        q = q + revolution([(0, r + .10), (.025, r + .09), (.025, r), (-.03, r), (-.03, r - .16)], 20, "bronze").T(repere(sur_axe(a), AXJ * s))
    return garde_sens(q)


# ================================================================== 5. tuyauterie et faisceau qui prolongent ceux du verin, derriere la poche
MV_ = repere(VF, np.asarray(G.VERIN_TIGE0, float) - VF, UY)                            # repere du verin du module jambe : x vers le haut, y vers l'avant, z le long de l'axe depuis l'oeil fixe
def tv(*p): return (MV_ @ np.r_[np.array(p, float), 1])[:3]


def ecrou_tuyau(p, d, r):
    """ecrou de raccord et sa manchette, bouts perdus dans les tuyaux"""
    return (revolution([(0, r), (0, 1.62 * r), (1.7 * r, 1.62 * r), (1.7 * r, 1.2 * r)], 6, "inox", seuil=20) + revolution([(1.68 * r, 1.32 * r), (3.0 * r, 1.32 * r), (3.0 * r, r)], 8, "inox")).T(repere(p, d))


def p_tuyaux():
    """tuyaux hydrauliques gris clair : l'un part du flexible du verin et passe derriere la poche vers le fuselage, l'autre descend de l'ame puis suit le plafond [M] vue officielle"""
    d = MJ.T_TUYAU_V; A = MJ.TUYAU_V + d * .56; g = "alu_brosse"; q = ecrou_tuyau(A, d, .15) + balaye(coude([A + d * .3, (45.45, -16.86, -165.70), (44.7, -17.26, -166.50), (41.0, -17.8, -166.78), (35.9, -18.4, -167.0)], .6, 15), .13, 9, g)
    q = q + balaye(coude([(35.9, -19.7, -167.02), (41.0, -19.75, -166.82), (44.2, -19.35, -166.55), (45.3, -18.6, -166.35), (47.4, -18.1, -166.30), (52.3, -17.95, -166.10), (52.3, -15.6, -166.10), (52.3, -15.35, -165.4), (52.3, -15.0, -164.2), (54.6, -14.75, -164.2), (60.9, -14.2, -164.2), (69.6, -13.5, -164.2), (71.9, -13.4, -164.9), (72.2, -13.6, -165.6), (72.2, -14.6, -165.72)], .5, 15), .13, 9, g)
    return garde_sens(q + ecrou_tuyau((72.2, -14.0, -165.68), (0, -1, 0), .15))


def bride(p, d, r, t, ep=.07, l=.34):
    """collier de tuyau : bande de silicone bleue, feuillard, patte et vis"""
    M = repere(p, d, t); q = revolution([(-l / 2, r), (-l / 2, r + ep), (l / 2, r + ep), (l / 2, r)], 10, "silicone_bleu", seuil=20) + revolution([(-.06, r + ep), (-.06, r + ep + .03), (.06, r + ep + .03), (.06, r + ep)], 10, "inox", seuil=20)
    return (q + boite((r + ep - .02, r + ep + .56), (-.05, .05), (-.11, .11), "inox") + vis(.11, .02, .10, .09, "inox", n=6).T(repere((r + ep + .34, .05, 0), (0, 1, 0)))).T(M)


def p_colliers():
    q = Piece()
    for p, d, t in (((43.4, -17.45, -166.60), (-1, -.14, -.075), (0, 0, -1)), ((39.0, -18.05, -166.87), (-1, -.12, -.04), (0, 0, -1)), ((42.4, -19.62, -166.74), (1, .12, .08), (0, 0, -1)), ((49.8, -18.05, -166.2), (1, .03, .04), (0, 0, -1)), ((57.7, -14.48, -164.2), (1, .087, 0), UY), ((66.5, -13.75, -164.2), (1, .08, 0), UY)): q = q + bride(p, d, .13, t)
    return garde_sens(q)


BOUT = [(39.6, -17.206, -166.798), (35.9, -17.6, -166.95)]                       # dernier bout droit du fourreau : il traverse la cloison x = 36
def p_faisceau_bout(): return balaye(BOUT, .20, 10, "gaine_noire")


def p_faisceau():
    """gaine noire du verin prolongee vers le fuselage, gaine brune sous la corniere du plafond"""
    A = tv(3.05, .18, .20); t = norme(tv(3.05, .18, -.80) - A); q = revolution([(-.17, .272), (-.17, .30), (.66, .30), (.90, .215), (.90, .19), (.62, .272)], 14, "caoutchouc_noir", ferme=True, seuil=35).T(repere(A, t))      # fourreau : le bout de la gaine du verin y coulisse de .5 in pendant le repli [E]
    q = q + balaye(souple([A + .80 * t, A + 1.35 * t, (48.2, -16.42, -165.15), (47.0, -16.35, -165.65), (45.2, -16.55, -166.45), (42.0, -16.95, -166.7), BOUT[0]], .45), .20, 10, "gaine_noire")
    P = souple([(48.6, -16.42, -165.15), (50.4, -15.95, -165.9), (52.5, -15.45, -166.05), (56, -15.15, -165.98), (61.5, -14.75, -165.75), (66, -14.3, -165.62), (70.6, -13.95, -165.5), (74.2, -12.75, -164.95), (78.8, -12.6, -164.9), (84.2, -12.3, -164.75)], 1.3); return q + balaye(P, .16, 9, "ruban_brun")


def p_connecteurs():
    """deux fiches rondes enfilees sur la gaine et trois ligatures bleues"""
    def fiche(r, l, f, m, lm): return revolution([(0, .7 * r), (0, r), (.22 * l, r), (.22 * l, 1.14 * r), (.56 * l, 1.14 * r), (.56 * l, .92 * r), (l, .88 * r)], 12, f, seuil=20) + revolution([(l - .05, .90 * r), (l + .45 * lm, .80 * r), (l + lm, .56 * r)], 12, m, seuil=40)
    q = fiche(.27, 1.15, "noir_satin", "gaine_noire", .45).T(repere((57.3, -15.06, -165.93), (1, .075, .04))) + fiche(.24, 1.0, "noir_satin", "manchon_rouge", .4).T(repere((67.6, -14.18, -165.58), (1, .08, .03)))
    for p, d in (((54.2, -15.3, -166.0), (1, .09, .03)), ((63.8, -14.53, -165.68), (1, .1, .03)), ((79.6, -12.55, -164.88), (1, .06, .03))): q = q + (revolution([(-.08, .15), (-.08, .205), (.08, .205), (.08, .15)], 9, "nylon_bleu", seuil=20) + boite((.18, .33), (-.11, .11), (-.10, .10), "nylon_bleu")).T(repere(p, d, (0, 0, -1)))
    return garde_sens(q)


# ================================================================== 6. portes
def _sur_peau(P, pas=1.8): Q = T.propre(T.serre(np.asarray(P, float), pas, pas), .02); return T.direct(np.asarray(G.uv(Q[:, 0], Q[:, 1], "b"), float))      # (x, a) -> carte de la peau ; les coins gardent leurs points serres
def contour_jambe(): return _sur_peau(G.PORTE_JAMBE)                                    # contours lisses des cotes, dont l'ouverture de la peau est le decalage exact : coins du bas presque vifs, grands conges en haut [M] photo Daher c, D-FBNV
def contour_basse(): return _sur_peau(G.PORTE_BASSE)                                    # bord droit, cercle de la poche, epaulement et col arriere en biais [M] D-FBNV, F-HAHF
XH = max(p[0] for p in G.PORTE_BASSE)                                                  # levre haute de la porte basse : elle passe sous la porte de jambe, qui la recouvre de .7 a 1 in [M] photo Daher b (51,3) et D-FBNV (51,0)
def bas_jambe(a): b, h = G.PORTE_JAMBE[-1], G.PORTE_JAMBE[0]; return b[0] + (np.asarray(a, float) - b[1]) * (h[0] - b[0]) / (h[1] - b[1])      # bord bas de la porte de jambe fermee
RECUL = .10
def jour(a): return np.full(np.shape(a), .12)                                            # largeur du trait entre les deux portes fermees [M] Sirocco : .12 a a -154, .17 a -156
def recul(P): a = G.PEAU.point(P)[:, 2]; return RECUL * G.lisse((-P[:, 0] - bas_jambe(a) + jour(a)) / .045)      # la levre rentre par une marche de .045 in [M] Sirocco : trait sombre de .24 in entre les deux portes
def _marche(e, n=17, a0=-164.14, a1=-151.70): a = lin(a1, a0, n); return np.asarray(G.uv(bas_jambe(a) - jour(a) + e, a, "b"), float)


def panneau(nom, C, M, d0=-.05, carte=G.PEAU, m=3.6, **k):
    """peau exterieure d'une porte et sa tranche, de la couleur du dessous d'aile. Pas de dos : le caisson le couvre jusqu'au bord et ferme la porte a tous les niveaux"""
    return bouge(T.tole(nom, carte, C, d0=d0, d1=0.0, maille=(m, m), bord=(1.9, 1.9), biseau=.012, fin=PEINT, fin_chant=PEINT, dos=False, **k), M)


def caisson(nom, bord, hauteur, plis, M, tisse=None, maille=3.6, lignes=()):
    """face interieure d'une porte, peinte et brillante : hauteur(P) au-dessus de la peau pour des points (u, v) ; bord : contour de la porte ; plis : aretes vives ; tisse(P) : vrai la ou le tissage se lit sous la peinture, en relief seul [M] photo Daher b ; lignes : lignes du maillage dans la partie bombee.
    Le bord du caisson finit dans l'epaisseur de la peau exterieure, .05 mm au-dela de sa tranche : la porte est fermee sur tout son tour, sans bande a part"""
    mi = lambda P: np.asarray(P, float) * (-1, 1)
    def pt(u, v): P = np.stack([-u, v], 1); return G.PEAU.point(P) - hauteur(P)[:, None] * G.PEAU.normale(P)
    o = T.tole(nom, T.CarteFonction(pt), mi(T.decale(bord, .002))[::-1], d0=-.012, d1=0.0, maille=(maille, maille), bord=(1.9, 1.9), biseau=.012, fin=LAQUE, dos=False, pliures=[mi(p) for p in plis], aretes=[mi(p) for p in lignes]); me = o.data; u = me.uv_layers[0].data; c = np.array([np.mean([u[l].uv[:] for l in p.loop_indices], 0) for p in me.polygons]); k = c[:, 0] < 3000; k[k] = tisse(mi(c[k])) if tisse is not None else False; me.materials.append(matiere(NID)) if k.any() else None
    for p in np.nonzero(k)[0]: me.polygons[int(p)].material_index = len(me.materials) - 1
    return bouge(o, M)


_BANDE = G.pchip([0, .012, .04, .10, .20, .36, .52, .70, .95, 1.20, 1.27, 1.31], [.052, .062, .084, .110, .130, .165, .225, .335, .540, .740, .787, .80])      # porte de jambe : un seul gros bord rond et lisse, 1,35 in de large en tout [M] photo Daher b (camera calee), C-GOWX ; il monte de la tranche, s'aplatit, puis rejoint le plateau a 37 degres, par un pli net de 2 mm de rayon
_BANDE_B = G.pchip([0, .012, .04, .14, .50, .60, 1.16, 1.27], [.090, .098, .108, .114, .130, .165, .555, .58])      # porte basse : les deux peaux collees sur un demi-pouce (chant de 2 mm), lisses, puis la rampe ou se lit le tissage [M] photo Daher b
EP_J, EP_B = .80, .58                                                                 # hauteur du plateau interieur des deux portes


def portes_jambe():
    C = contour_jambe(); D = C.copy(); D[:, 0] = np.minimum(D[:, 0], -51.50); D = D[np.linalg.norm(D - np.roll(D, 1, 0), axis=1) > .05]      # vers le bas, la peau exterieure depasse le caisson d'un pouce
    h = lambda P: np.maximum(.060, np.where(T.dedans(P, D), _BANDE(np.clip(T.distance(P, D), 0, 1.31)), 0)); boucle_ = lambda e: (lambda a: np.r_[a, a[:1]])(anneau(D, e)); v = D[D[:, 0] > -51.52][:, 1]; pied = np.stack([np.full(9, -51.50), lin(v.min(), v.max(), 9)], 1)      # sous le caisson, la levre basse : un pouce de peau seule
    return panneau("PORTE_JAMBE_PANNEAU", C, J_), caisson("PORTE_JAMBE_CAISSON", C, h, [], J_, None, 4.6, [boucle_(e) for e in (.10, .32, .56, .92, 1.21, 1.31)] + [pied])


def _sans_haut(C, x):
    """contour ferme coupe a la hauteur x : (tour ouvert sans le bout haut, bout haut)"""
    C = C.copy(); C[:, 0] = np.maximum(C[:, 0], -x); C = T.propre(C, .02); h = -C[:, 0] > x - .02; i = int(np.nonzero(h & ~np.roll(h, 1))[0][0]); C = np.roll(C, -i, 0); n = int((-C[:, 0] > x - .02).sum()); return C, np.r_[C[n - 1:], C[:1]], C[:n]


PAIRE = np.array([.2425, .9701]) * .39                                                # demi-ecart des vis d'une paire : 20 mm entre elles, en ligne avec le bord droit [M] D-FBNV
VIS_B = [G.uv(x + s * PAIRE[0], a + s * PAIRE[1], "b") for x, a in G.VIS_PORTE_BASSE for s in (-1, 1)]; VIS_B = np.array([np.ravel(q)[:2] for q in VIS_B], float)


def portes_basse():
    """panneau dont le haut est en retrait de .10 sous la levre de la porte de jambe, et caisson coupe droit en haut ; le maillage du panneau passe par ses vis, qui posent alors a plat"""
    C = contour_basse(); D, L, H = _sans_haut(C, XH - .04); L = T.serre(L, .7, .7, False); d = (VIS_B[1] - VIS_B[0]) / np.linalg.norm(VIS_B[1] - VIS_B[0])
    h = lambda P: np.maximum(np.minimum(_BANDE_B(np.clip(T.distance(P, L, False), 0, 1.28)), .17 + 12.0 * np.maximum(T.distance(P, H, False) - .055, 0)) * T.dedans(P, D), np.maximum(.090, .080 + recul(P))); bout, pied = (np.stack([np.full(9, -(XH - q)), lin(H[:, 1].min(), H[:, 1].max(), 9)], 1) for q in (.13, .095))
    creuse = T.CarteFonction(lambda u, v: G.PEAU.point(np.stack([u, v], 1)) - recul(np.stack([u, v], 1))[:, None] * G.PEAU.normale(np.stack([u, v], 1)), lambda u, v: G.PEAU.normale(np.stack([u, v], 1)))      # les deux faces du panneau reculent ensemble
    def ligne(e): a = T.decale(L, -e, False); a = a[(T.distance(a, L, False) > e - .03) & (T.distance(a, H, False) > .25)]; return clairseme(a, .22, False)
    vis_ = [np.array([VIS_B[i] - d * .45, VIS_B[i], VIS_B[i + 1], VIS_B[i + 1] + d * .45]) for i in range(0, 8, 2)]
    return panneau("PORTE_BASSE_PANNEAU", C, B_, d0=-.088, aretes=[_marche(0), _marche(.045)] + vis_, carte=creuse, m=2.4), caisson("PORTE_BASSE_CAISSON", C, h, [ligne(.58), ligne(1.24), bout], B_, lambda P: (T.distance(P, L, False) < 1.18) & (T.distance(P, L, False) > .59) & (T.distance(P, H, False) > .13), lignes=[ligne(.10), ligne(.70), ligne(1.10), pied, _marche(0), _marche(.045)])


def p_joints():
    """levre de caoutchouc noir entre la peau et le caisson : ligne sombre et fine le long du bord, porte ouverte [M] photo Daher e, C-GOWX, et fond sombre du joint, porte fermee ; elle laisse .25 mm au bord plie de l'ouverture. Entre les deux portes, un filet gris mat de .10 in au pied de la marche de la porte basse, .09 derriere sa face peinte : portes fermees il fait le trait sombre [M] Sirocco ; train sorti il se lit comme l'ombre de la marche, car aucune photo n'y montre de noir [M] Daher e (vue de l'avant exterieur), F-HAHF, D-FBNV, N2PD (de derriere) ; le gris est [E]"""
    P = [(-.012, -.036), (.045, -.056), (.045, -.076), (-.030, -.066)]; Pb = [(-.012, -.070), (.045, -.092), (.045, -.112), (-.030, -.096)]; k = dict(ferme=False, boucle=False); C = contour_basse(); FJ = ["joint_noir", LAQUE, LAQUE]      # dehors noir ; tranche et dedans peints : la photo Daher b montre un bord clair, la photo e un trait sombre
    bande = T.moulure(G.PEAU, _marche(.047, 15, -164.09, -151.77), [(-.10, -.101), (-.10, -.090), (0, -.090), (0, -.101)], "garniture_grise", bord=(1.9, 1.9), **k)
    return garde_sens(T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9), fins=FJ).T(J_)), garde_sens((T.moulure(G.PEAU, _sans_haut(C, 50.0)[1], Pb, "joint_noir", bord=(1.9, 1.9), fins=FJ, **k) + bande).T(B_))


DOUBLEUR = [(-164.3, -28.7), (-160.2, -28.7), (-159.95, -31.9), (-160.9, -34.1), (-161.0, -37.6), (-164.3, -37.6)]      # (a, y) porte sortie [M] photo Daher b (coin haut avant) et vue officielle (cran vers y -34) ; [E] bas et arriere
def p_doubleur():
    """plaque de renfort mince collee sur la face interieure de la porte de jambe"""
    I = np.linalg.inv(J_); C = np.array(adouci(DOUBLEUR, [.3, .4, .4, .4, .3, .3], 30)); Q = G.applique(I, np.stack([np.full(len(C), 83.3), C[:, 1], C[:, 0]], 1)); D = np.asarray(G.uv(Q[:, 0], Q[:, 2], "b"), float); mi = lambda P: np.asarray(P, float) * (-1, 1)
    def pt(u, v): P = np.stack([-u, v], 1); return G.PEAU.point(P) - (EP_J + .03) * G.PEAU.normale(P)
    return bouge(T.tole("PORTE_JAMBE_DOUBLEUR", T.CarteFonction(pt), T.direct(mi(D)), d0=-.04, d1=0.0, maille=(4.0, 4.0), bord=(4.0, 4.0), biseau=.012, fin=LAQUE, dos=False), J_)


def _trait_porte(x=63.2):
    """trait fin en travers de la face exterieure de la porte de jambe, a 15,7 in du bord de charniere [R]"""
    P = np.array(G.PORTE_JAMBE, float); n = len(P); c = [P[i, 1] + (x - P[i, 0]) / (P[(i + 1) % n, 0] - P[i, 0]) * (P[(i + 1) % n, 1] - P[i, 1]) for i in range(n) if (P[i, 0] - x) * (P[(i + 1) % n, 0] - x) < 0]; a = lin(max(c) - .06, min(c) + .06, 9); return G.applique(J_, G.peau(np.full(9, x), a, "b", 0)).tolist()
LIGNES = [dict(genre="joint", largeur=.02, P=_trait_porte())]


# ------------------------------------------------------------------ cols de cygne
CH = np.asarray(G.CHARNIERE_AV, float); X_PL = 81.34                                    # face visible de la semelle vissee dans la porte
COLS = (dict(a=(-149.15, -149.80), T=[(80.70, -17.47), (79.95, -17.14), (79.15, -17.22), (78.68, -17.75), (78.56, -18.40), (78.55, -18.88)], e=(.34, .26, .17, .15),
             B=[(78.49, -18.80), (78.59, -19.24), (78.92, -19.66), (79.42, -20.12), (79.97, -20.84), (80.50, -21.37), (80.98, -21.78), (81.28, -21.88), (81.62, -21.90)],
             H=[(78.61, -18.80), (78.67, -19.10), (78.82, -19.38), (79.17, -19.62), (79.60, -19.81), (80.14, -20.02), (80.55, -20.10), (81.0, -20.12), (81.62, -20.13)], y=(-21.97, -20.06), v=(-20.42, -21.57)),
        dict(a=(-160.80, -161.58), T=[(80.70, -17.47), (79.95, -17.12), (79.30, -17.24), (78.90, -17.68), (78.745, -18.30), (78.73, -18.80), (78.73, -19.28)], e=(.34, .25, .15, .125),
             B=[(78.69, -19.15), (78.70, -19.50), (78.98, -19.82), (79.46, -20.18), (80.10, -20.77), (80.79, -21.53), (81.02, -21.80), (81.30, -21.95), (81.62, -21.97)],
             H=[(78.77, -19.15), (78.785, -19.48), (78.92, -19.70), (79.27, -19.91), (79.78, -20.11), (80.41, -20.25), (81.0, -20.26), (81.62, -20.26)], y=(-22.04, -20.19), v=(-20.56, -21.66), fond=1.02))
# a : plan de la charniere et plan de la patte ; T : cou, e : ses demi-epaisseurs ; B, H : semelles basse et haute ; y : patte ; v : vis. [M] silhouette de la photo Daher b, camera recalee sur la porte.
# Meme forme pour les deux ; le cou arriere est plus mince et passe a .05 du fut, que la photo montre un peu plus loin vers le fuselage.


def p_col(nom, c, triangles=820):
    """col de cygne : bossage sur l'axe, cou mince qui contourne le bord de l'ouverture, puis bras en U ouvert vers l'avant (voile derriere, deux semelles) qui s'evase jusqu'a la patte arrondie a deux vis [M] photo Daher b (TBM 960)"""
    (a0, a1), TR_, (y0, y1) = c["a"], np.array(souple([(x, y, 0) for x, y in c["T"]], .28))[:, :2], c["y"]

    def droit(f):
        def g(Q): t = G.lisse((-19.0 - Q[:, 1] + .30 * (Q[:, 0] - 78.6)) / 1.5); return f(np.column_stack([Q[:, 0], Q[:, 1], (Q[:, 2] - a0 - (a1 - a0) * t) * .5 / (.33 + .16 * t)]))      # .66 de large au cou, .98 a la patte
        return g
    A, B = TR_[:-1], TR_[1:]; D = B - A; l2 = (D * D).sum(1); ep = np.interp(lin(0, 1, len(TR_)), lin(0, 1, len(c["e"])), c["e"])

    def cou(Q):
        d = np.full(len(Q), 9.0)
        for i in range(len(A)): w = Q[:, :2] - A[i]; t = np.clip(w @ D[i] / l2[i], 0, 1); d = np.minimum(d, np.linalg.norm(w - t[:, None] * D[i], axis=1) - (ep[i] + (ep[i + 1] - ep[i]) * t))
        e = np.abs(Q[:, 2]) - .50; r = .08; return np.minimum(np.maximum(d + r, e + r), 0) + np.hypot(np.maximum(d + r, 0), np.maximum(e + r, 0)) - r
    ruban = lambda P, e: prisme([tuple(p) for p in T.bande(np.array(P, float), e)], I4, -.50, .50, .03); voile = prisme(c["B"] + c["H"][::-1], I4, -.50, -.33, .02)
    patte = prisme(adouci([(-.5, y0), (.5, y0), (.5, y1), (-.5, y1)], [.36, .36, .26, .26], 30), repere((0, 0, 0), UX, (0, 0, -1)), X_PL, X_PL + c.get("fond", .46), .05)
    f = union(cou, union(voile, ruban(c["B"], .15), ruban(c["H"], .14), r=.07), r=.06); f = droit(union(f, patte, r=.04)); f = union(f, cylindre((CH[0], CH[1], a0 - .50), (CH[0], CH[1], a0 + .50), .44, .04), r=.06); f = moins(f, cylindre((CH[0], CH[1], a0 - 1), (CH[0], CH[1], a0 + 1), .165, .01))
    return fonte(f, (77.9, -22.3, min(a0, a1) - .62), (82.0 if "fond" not in c else 82.45, -16.9, max(a0, a1) + .62), nom, triangles, LAQUE, None, .05)


def p_vis_cols():
    """deux vis superposees par patte, freinees par un fil"""
    q = Piece(); v = vis(.20, .035, .185, .16)
    for c in COLS:
        a, (y0, y1) = c["a"][1], c["v"]
        for k, y in enumerate((y0, y1)): q = q + v.T(repere((X_PL, y, a), (-1, 0, 0), UY) @ rot("Z", 20 + 25 * k))
        q = q + balaye([(X_PL - .13, y0 - .15, a + .10), (X_PL - .05, y0 - .34, a + .04), (X_PL - .05, y1 + .34, a - .01), (X_PL - .13, y1 + .15, a - .10)], .016, 4, "inox")
    return garde_sens(q)


def p_support(a0):
    """chape fixe de la charniere, boulonnee sur la peau d'intrados au bord de l'ouverture"""
    q = Piece(); xs = lin(79.5, 82.6, 3); P = np.array([np.stack([xs, yb(xs, a0 + s) + z, xs * 0 + a0 + s], 1) for s, z in ((-1.35, .055), (1.35, .055), (1.35, .16), (-1.35, .16))]); F, U = [], []
    for k in range(4):
        for i in range(2): m = ((k + 1) % 4) * 3; F.append((k * 3 + i, k * 3 + i + 1, m + i + 1, m + i)); U.append([(i, k * 3), (i + 1, k * 3), (i + 1, k * 3 + 2.6), (i, k * 3 + 2.6)])
    for i in (0, 2): F.append(tuple(k * 3 + i for k in range(4))); U.append([(20, 0), (22.6, 0), (22.6, .1), (20, .1)])
    q = q + Piece().ajoute(P.reshape(-1, 3), F, U, LAQUE)
    for s in (-1, 1):
        z = a0 + s * .68; y0, y1 = (float(yb(x, z)) + .10 for x in (80.30, 82.45)); q = q + extrusion(adouci([(80.18, -17.70), (80.30, -17.02), (81.10, -17.02), (82.45, y1 + .12), (82.45, y1), (80.30, y0)], [.3, .42, .42, 0, 0, 0], 36), -.085, .085, fin=LAQUE).T(tra(0, 0, z))
    for s in (-1, 1): q = q + revolution([(.505, .158), (.80, .158)], 10, "acier_usine").T(repere((CH[0], CH[1], a0), (0, 0, s)))
    for s in (-1, 1): q = q + vis(.27, .03, .25, .17, "cadmium_jaune").T(repere((CH[0], CH[1], a0 + s * .765), (0, 0, s))) + vis(.25, .04, .22, .18, "cadmium_jaune", .10, .10).T(repere((81.95, float(yb(81.95, a0 + s * 1.07)) + .15, a0 + s * 1.07), UY))
    return garde_sens(q)


# ------------------------------------------------------------------ bielle de la porte de jambe
BF, BP = np.asarray(G.BIELLE_FUT0, float), np.asarray(G.BIELLE_PORTE0, float); LB = float(np.linalg.norm(BP - BF)); MB = repere(BF, BP - BF, UA)      # z le long de la bielle, x vers l'avant (l'axe des articulations)


def p_bielle():
    """embout noir a oeil pris entre les joues de la chape cadmiee du fut et son contre-ecrou brun dore [M] photo Daher e, [P] photo Daher b ; tube d'acier, carre et manchon clairs, bague noire, embout d'acier [M] photo Daher b pour le bout visible. Les faces perdues dans une autre piece ne sont pas dessinees ; les noyaux des deux rotules sont avec le fut et avec la porte"""
    L = LB; F = MB @ repere((0, 0, 0), UX, UY); q = revolution([(-.12, .264), (-.12, .40), (-.09, .435), (.09, .435), (.12, .40), (.12, .264)], 20, "noir_satin", ferme=True, seuil=30).T(F)
    t = revolution([(.38, .11), (.46, .14), (.62, .15), (.78, .205), (1.36, .205)], 12, "noir_satin", seuil=50) + revolution([(1.34, .13), (1.34, .27), (1.37, .30), (1.56, .30), (1.59, .27), (1.59, .16)], 6, "bronze", seuil=20) + revolution([(1.58, .17), (L - 1.42, .17)], 12, "acier_usine") + boite((-.18, .18), (-.18, .18), (L - 1.44, L - 1.08), "alu_brosse", .035) + revolution([(L - 1.10, .165), (L - .76, .165)], 12, "alu_brosse")
    t = t + revolution([(L - .78, .15), (L - .78, .22), (L - .755, .235), (L - .645, .235), (L - .62, .22), (L - .62, .15)], 12, "noir_satin") + revolution([(L - .64, .19), (L - .30, .20)], 14, "acier_usine") + revolution([(0, .075), (.012, .075), (.012, 0)], 8, "noir_satin").T(repere((.18, 0, L - 1.26), UX, UY))
    E = MB @ tra(0, 0, L) @ repere((0, 0, 0), UX, UY); q = q + t.T(MB) + revolution([(-.115, .262), (-.115, .305), (-.085, .335), (.085, .335), (.115, .305), (.115, .262)], 20, "acier_usine").T(E)
    return garde_sens(q)


VIS_EQ = ((-156.62, -31.38), (-156.10, -32.90))                                       # vis de l'equerre (a, y), porte sortie [M] photo Daher b, camera recalee sur la porte
CONTOUR_EQ = [(-156.72, -31.02), (-156.28, -31.20), (-155.58, -33.02), (-155.76, -33.24), (-156.34, -33.30), (-156.56, -33.12), (-157.12, -32.30), (-157.24, -31.88), (-157.10, -31.22)]      # [M] meme photo : plaque penchee, plus large en haut
LANGUETTE = [(-157.05, -31.22), (-156.34, -31.24), (-156.14, -31.98), (-156.44, -32.12), (-157.0, -32.14), (-157.14, -31.84)]      # [M] meme photo : seconde epaisseur autour de la vis du haut
def plan_porte(y, a, d):
    """repere pose sur la face interieure de la porte de jambe sortie, a la hauteur d : X vers le nez, Y vers la charniere, Z vers le fuselage ; origine au point (y, a)"""
    q = G.applique(np.linalg.inv(J_), (83.4, y, a)); s, n = G.peau(q[0], q[2], "b", -d)[0], -G.norm(q[0], q[2], "b")[0]; return J_ @ repere(s, n, UA)


def p_equerre():
    """equerre blanche a bord releve, vissee dans la porte ; son oreille tient l'axe de l'embout de la bielle [M] photo Daher b"""
    O = (-32.0, -156.6); M = plan_porte(O[0], O[1], EP_J - .01); C = adouci([(a - O[1], y - O[0]) for a, y in CONTOUR_EQ], [.18, .16, .12, .16, .16, .3, .3, .3, .18], 40); q = gradins(C, [(0, 0), (0, .19), (.025, .215), (.10, .215), (.125, .10)], LAQUE).T(M)
    q = q + gradins(adouci([(a - O[1], y - O[0]) for a, y in LANGUETTE], [.14, .16, .18, .18, .16, .2], 40), [(0, .10), (0, .13), (.015, .145)], LAQUE).T(M)
    c = (np.linalg.inv(M) @ np.r_[BP, 1])[:3]; YZ = np.array([[0, 0, 1.0, 0], [1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]]); e = enveloppe([(c[1], c[2], .29), (c[1] - .62, .10, .08), (c[1] + .22, .10, .08)], 14); q = q + bloc(e, -.72, -.566, .03, LAQUE, bas=.03).T(M @ YZ) + boite((-.72, -.40), (c[1] - .52, c[1] + .10), (0, .12), LAQUE).T(M)
    return garde_sens(q), M


def p_vis_equerre(M):
    """deux vis, axe et ecrou de l'embout, fil a freiner et goupille a chainette avec son etiquette jaune"""
    q = Piece(); v = vis(.22, .03, .21, .15)
    for (a, y), h in zip(VIS_EQ, (.145, .10)): q = q + v.T(M @ tra(a + 156.6, y + 32.0, h) @ rot("Z", 12))
    q = q + balaye([(M @ (x, y, z, 1))[:3] for x, y, z in ((.03, .44, .23), (.13, .20, .18), (.36, -.50, .14), (.45, -.72, .20))], .016, 4, "inox"); N = repere(BP, UA, UY); r = G.D_AXES["bielle"] / 2
    q = q + revolution([(-.19, r)] + [(z, math.sqrt(.25 ** 2 - z * z)) for z in (-.19, -.07, .07, .19)] + [(.19, r)], 14, "inox_poli", seuil=50).T(N)      # rotule de l'embout
    q = q + revolution([(-.27, r - .004), (.62, r - .004)], 10, "acier_usine").T(N) + vis(.23, .03, .22, .15, "cadmium_jaune", .13, .07).T(N @ tra(0, 0, -.25) @ rot("X", 180)) + vis(.22, .02, .21, .11, "acier_usine").T(N @ tra(0, 0, .60))
    P = souple([BP + P3(-.02, -.20, -.40), BP + P3(-.08, -.55, -.33), BP + P3(.02, -1.05, .02), BP + P3(.10, -1.50, .34)], .4); q = q + balaye(P, .020, 4, "inox") + tore(0, .13, .018, 8, 3, "inox").T(repere(BP + P3(0, -.14, -.42), UA, UY))
    return garde_sens(q + boite((-.13, .13), (-.32, .02), (-.02, .02), "cadmium_jaune").T(repere(P[-1], norme((-.8, 0, .6)), norme((.6, 0, .8)))))


# ------------------------------------------------------------------ ferrures de la porte basse (repos : amortisseur detendu)
def x_porte(p): q = G.applique(np.linalg.inv(B_), np.asarray(p, float).reshape(1, 3))[0]; s = G.peau(q[0], q[2], "b", -(EP_B - .01)); return float(G.applique(B_, s)[0, 0])      # face interieure de la porte basse sortie, au droit du point p


YA = np.array([[0, 0, -1.0, 0], [0, 1.0, 0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])          # contour (a, y) pose dans l'espace, Z local vers le fuselage
def biais(P0, P1): u = norme(P3(*P1, 0) - P3(*P0, 0)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = UA, u, (-u[1], u[0], 0), P3(*P0, 0); return M      # plan qui contient l'axe a et la droite P0-P1 (x, y) : X = a, Y monte, Z vers la roue
MF = biais((81.70, -44.26), (80.42, -40.58))                                           # plaque triangulaire : elle part du bas contre la porte et monte en biais vers le compas [M] photo Daher b et vue officielle croisees : 19 degres
PLAQUE = [(-157.66, 3.92), (-157.42, 2.60), (-156.98, 1.40), (-156.84, .70), (-157.05, .06), (-158.72, .02), (-158.90, .60), (-158.90, 2.40), (-158.90, 3.92)]
BOULONS = ((-158.34, .62, .31), (-157.10, .72, .31), (-157.86, 2.75, .22))               # (a, hauteur dans le plan, rayon de la rondelle) [M]
JOUE = [(-158.26, -41.16), (-158.20, -41.78), (-157.84, -42.73), (-157.36, -43.58)]     # pied de la joue avant sur la porte (a, y) [M] photo Daher b


def coque(A, B, e, fin):
    """bande de tole d'epaisseur e entre deux lignes de points"""
    A, B = np.asarray(A, float), np.asarray(B, float); n = len(A); t = np.gradient(A, axis=0) + np.gradient(B, axis=0); N = np.cross(t, B - A); N /= np.linalg.norm(N, axis=1)[:, None]; V = np.concatenate([A + N * e / 2, B + N * e / 2, B - N * e / 2, A - N * e / 2]); F, U = [], []
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; w = np.linalg.norm(B - A, axis=1); H = [0 * w, w, w + e, 2 * w + e, 2 * w + 2 * e]
    for k in range(4):                                                                # les deux grandes faces, gauches, sont coupees suivant la meme diagonale : sans cela celle de derriere perce celle de devant
        for i in range(n - 1):
            j = (k + 1) % 4; s = (k * n + i, k * n + i + 1, j * n + i + 1, j * n + i); u = ((L[i], H[k][i]), (L[i + 1], H[k][i + 1]), (L[i + 1], H[k + 1][i + 1]), (L[i], H[k + 1][i]))
            for t in {0: ((0, 1, 2), (0, 2, 3)), 2: ((0, 1, 3), (1, 2, 3))}.get(k, ((0, 1, 2, 3),)): F.append(tuple(s[m] for m in t)); U.append([u[m] for m in t])
    F += [(0, n, 2 * n, 3 * n), (n - 1, 4 * n - 1, 3 * n - 1, 2 * n - 1)]; U += [[(50, 0), (50 + w[0], 0), (50 + w[0], e), (50, e)], [(60, 0), (60, e), (60 + w[-1], e), (60 + w[-1], 0)]]; q = Piece().ajoute(V, F, U, fin); return q


def p_ferrure():
    """ferrure gris clair de la porte basse : plaque triangulaire en biais, joue avant a levre posee sur la porte, bras qui contourne le flexible jusqu'au bout de l'axe bas du compas [M] photo Daher b, vue officielle ; plaque ajouree autour du bout de l'essieu [E]"""
    g = "cadre_porte_gris"; C = adouci(PLAQUE, [.08, .6, .6, .5, .34, .30, .3, 0, .12], 30); q = gradins(C, [(0, 0), (0, .07), (.025, .095)], g, dessous=True).T(MF)
    pied = np.array([(x_porte((82, y, a)) - .13, y, a) for a, y in JOUE]); haut = np.array([(MF @ (a + .02, s, .03, 1))[:3] for a, s in ((-157.68, 3.86), (-157.44, 2.66), (-157.02, 1.44), (-156.90, .76))]); q = q + coque(haut, pied, .06, g) + coque(pied + P3(0, 0, -.03), pied + P3(0, 0, .21), .05, g)
    H = np.array([(79.33, -39.45, -158.18, .29), (79.33, -39.68, -158.30, .27), (79.52, -39.85, -158.52, .23), (80.02, -39.98, -158.62, .22), (80.28, -40.16, -158.62, .23), (80.44, -40.60, -158.52, .30)]); T_ = np.gradient(H[:, :2], axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N = np.stack([-T_[:, 1], T_[:, 0]], 1) * .05      # bras : (x, y, a, demi-largeur)
    q = q + coque(H[:, :3] - np.c_[0 * N, H[:, 3]], H[:, :3] + np.c_[0 * N, H[:, 3]], .10, g); c = np.asarray(G.COMPAS_B0, float); q = q + gradins(cercle(c[2] - .35, c[1], .29, 14), [(0, -.05), (0, .05)], g, dessous=True).T(tra(79.33, 0, 0) @ YA) + vis(.20, .03, .18, .12, "cadmium_jaune").T(repere((79.38, c[1], c[2] - .35), UX, UY))
    e = np.asarray(G.ESSIEU, float); c = [(-159.05, e[1] + .95), (-159.9, e[1] + 1.55), (-162.3, e[1] + 1.55), (-163.3, e[1] + .95), (-163.3, e[1] - 2.75), (-162.5, e[1] - 2.0), (-159.8, e[1] - 2.0), (-159.05, e[1] - 2.75)]; q = q + extrusion(adouci(c, [.35, .9, .9, .35, .4, .9, .9, .4], 45), 0, .11, [cercle(e[2], e[1], 1.27, 18)], g).T(tra(81.61, 0, 0) @ YA) + revolution([(81.62, 1.31), (81.33, 1.31), (81.33, 1.42), (81.62, 1.42)], 18, g).T(repere((0, e[1], e[2]), UX, UY))
    return garde_sens(q)


def _attache(y, a):
    """attache sombre oblongue de la porte basse : coupelle a bord releve, deux boulons dans le creux ; le bout arrondi regarde loin de l'essieu"""
    k = 1 if a > G.ESSIEU[2] else -1; x1 = x_porte((82, y, a)) + .03; M = tra(x1, 0, 0) @ YA; C = [(a + k * u, y + v) for u, v in adouci([(-1.36, -.56), (1.36, -.58), (1.36, .10), (.95, .58), (-1.0, .58), (-1.36, .20)], [.35, .34, .45, .5, .5, .35], 30 if k > 0 else 60)]
    if k < 0: return gradins(C, [(0, 0), (0, .42), (.04, .45)], "attache_sombre").T(M)          # les deux de derriere restent cachees par la fourche et la roue
    q = gradins(C, [(-.05, 0), (0, .06), (0, .42), (.03, .45), (.12, .45), (.16, .20)], "attache_sombre").T(M)
    for s in (-1, 1): q = q + vis(.25, .04, .23, .17, "acier_sombre", n=7).T(M @ tra(a + .39 * s, y, .20))
    return q


def p_attaches():
    """quatre attaches de la porte basse au niveau de l'essieu ; cale noire sous la ferrure triangulaire et ses trois boulons noirs"""
    q = Piece()
    for x, a in G.VIS_PORTE_BASSE: p = G.applique(B_, G.peau(x, a, "b", 0))[0]; q = q + _attache(p[1], p[2])
    P0, P1 = [(x_porte((82, y, -158)), y) for y in (-44.30, -41.68)]; C = [(-157.80, 3.12), (-157.74, 2.66), (-157.54, 2.02), (-157.20, 1.46), (-156.86, 1.02), (-156.68, .62), (-156.78, .10), (-157.15, -.16), (-157.70, -.20), (-158.60, -.14), (-159.04, .10), (-159.10, .60), (-158.50, 1.6), (-158.40, 3.15)]; C = adouci(C, [0, .8, .9, .9, .6, .5, .42, .30, .5, .3, .3, .3, 0, 0], 24); q = q + gradins(C, [(0, 0), (0, .10), (.03, .12)], "joint_caoutchouc").T(biais(P0, P1))      # garniture noire entre la ferrure et la porte : elle depasse en liseré a l'avant et dessous [M] photo Daher b
    for a, s, r in BOULONS: h = .42 if r > .3 else .18; q = q + (revolution([(0, r), (.05, r - .01), (.05, .68 * r), (h, .65 * r), (h + .06, .42 * r), (h + .06, 0)], 10 if r > .3 else 9, "noir_satin", seuil=30)).T(MF @ tra(a, s, .09))      # celui du haut, court, laisse passer le flexible de frein
    return garde_sens(q)


def p_vis_basse():
    """quatre paires de vis a 20 mm sur la face exterieure de la porte basse, peintes avec elle : seul le relief se voit [P] photo officielle du 960, en ligne avec son bord droit [M] D-FBNV ; chacune sur la normale locale, un sommet du panneau sous son centre : elle depasse de .002 au bord a .008 au milieu"""
    v = T.vis_fraisee(.34, "vis_peinte", "croix", h=.010, prof=.0055, n=10, fond="vis_peinte"); return garde_sens(somme([v.T(m) for m in T.reperes(G.PEAU, VIS_B, .004, (-.2425, -.9701))]).T(B_))


# ================================================================== liste
def pieces():
    L_ = []

    def a(nom, p, g, lib, ref, ecl, atlas=None, **k):
        if nom in ("PUITS_TUYAUX", "PUITS_FAISCEAU", "PUITS_FAISCEAU_BOUT"): p.angle = 54.0      # tubes ronds a 9 ou 10 cotes : pas d'arete dure le long du tube
        L_.append(dict(p=p, nom=nom, os_=g, libelle=lib, ref=ref, eclate=ecl, atlas=atlas or ("P" if nom.startswith("PUITS_") else "J"), **k))      # planche P : le logement, dans les modeles des ailes ; J : les portes, avec le train
    H = (0, 7, 0)
    a("PUITS_POCHE", p_mur(), "AILE", "Paroi de la poche ronde où se loge la roue, peinte comme la peau, avec ses deux fentes et son échancrure vers le vérin", "[M] N850BN, photo officielle du TBM 960", (0, 5, 0))
    a("PUITS_POCHE_PLAFOND", p_fond(), "AILE", "Plafond de la poche, à pan arrondi", "[M] N850BN ; [P] poli du bord", (0, 9, 0), ouvert=1)
    a("PUITS_FENTES", p_fentes(), "AILE", "Fond sombre derrière les fentes de la lèvre", "[E]", (-2, 5, 0), densite=.3, ouvert=1)
    a("PUITS_POCHE_VIS", p_vis_poche(), "AILE", "Deux rangées de vis sombres de la poche", "[M] N850BN : azimuts et hauteurs relevés ; [E] côté nez", (0, 5, 0), niv=1, ouvert=1)
    a("PUITS_TRANCHEE", p_tranchee(), "AILE", "Tranchée de la jambe et du vérin : longerons, plafond et cloisons, peints en clair", "[M] photo Daher e, N850BN ; [E] partie avant", H, ouvert=1)
    a("PUITS_NERVURES", p_nervures(), "AILE", "Trois nervures sous le plafond de la tranchée, avec leurs goussets sur le longeron arrière", "[M] N850BN et vue officielle du vérin (goussets) ; [E] pieds avant", H)
    a("PUITS_RAIDISSEURS", p_raidisseurs(), "AILE", "Raidisseurs des longerons et cornières du plafond", "[M] vue officielle : x 42,6, 47, 48,1 et 53,4 ; [E] les autres", H, densite=.9)
    a("PUITS_BOSSAGE", p_etoile(), "AILE", "Bossage de l'œil fixe du vérin et ses nervures en étoile, sur le longeron arrière", "[M] vue officielle du vérin ; [E] côté caché par le vérin", (0, 0, -4))
    a("PUITS_AXE_VERIN", p_axe_verin(), "AILE", "Axe de l'œil fixe du vérin et son écrou crénelé", "[P] vidéo d'un TBM 940 ; [M] diamètre des cotes", (0, 0, 3), ouvert=1)
    a("PUITS_FIL_VERIN", p_fil_verin(), "AILE", "Fil à freiner de l'écrou de l'œil", "[P] vidéo d'un TBM 940", (0, 0, 4), niv=1)
    av, Mav = p_palier_av(); ar, Mar = p_palier_ar()
    a("PUITS_PALIER_AV", av, "AILE", "Palier avant de la jambe, boulonné au longeron avant", "[M] position ; [E] forme", (0, 0, 5)); a("PUITS_PALIER_AR", ar, "AILE", "Palier arrière de la jambe, boulonné au longeron arrière", "[M] position ; [E] forme", (0, 0, -5))
    a("PUITS_PALIERS_VIS", p_vis_paliers([(Mav, VIS_AV, .588, -145.48, -1), (Mar, VIS_AR, .650, -165.09, 1)]), "AILE", "Boulons et bagues des paliers", "[E]", (0, 4, 0), niv=1, ouvert=1)
    a("PUITS_TUYAUX", p_tuyaux(), "AILE", "Tuyaux hydrauliques rigides, au-dessus du vérin et derrière la poche", "[M] vue officielle du vérin ; [E] bouts", (0, 6, -2), ouvert=1); a("PUITS_COLLIERS", p_colliers(), "AILE", "Colliers des tuyaux", "[E]", (0, 6, -3), niv=1, ouvert=1)
    a("PUITS_FAISCEAU", p_faisceau(), "AILE", "Faisceau électrique du puits", "[P] photo Daher e et vidéo d'un TBM 940 ; [E] trajet", (0, 6, -2)); a("PUITS_FAISCEAU_BOUT", p_faisceau_bout(), "AILE", "Bout du fourreau noir, dans la cloison", "[E]", (0, 6, -2), ouvert=1); a("PUITS_CONNECTEURS", p_connecteurs(), "AILE", "Connecteurs et ligatures du faisceau", "[P] vidéo d'un TBM 940", (0, 6, -2), niv=1, ouvert=1)
    pj, cj = portes_jambe(); pb, cb = portes_basse(); j1, j2 = p_joints()
    a("PORTE_JAMBE_PANNEAU", pj, "PORTE_JAMBE", "Porte de jambe, face extérieure", "[M] D-FBNV, photo Daher b", (9, 0, 0), "Y", niv=5, ouvert=1); a("PORTE_JAMBE_CAISSON", cj, "PORTE_JAMBE", "Porte de jambe : caisson en nid d'abeilles à bord rond", "[M] photo Daher b, vue officielle", (7, 0, 0), densite=.9, ouvert=1, niv=5)
    a("PORTE_JAMBE_DOUBLEUR", p_doubleur(), "PORTE_JAMBE", "Plaque de renfort mince sur la face intérieure de la porte de jambe", "[M] photo Daher b, vue officielle ; [E] bas et arrière", (6, 0, 0), densite=.6, ouvert=1, niv=3)
    a("PORTE_JAMBE_JOINT", j1, "PORTE_JAMBE", "Joint noir du chant de la porte de jambe", "[E]", (9, 0, 0), densite=.5, niv=1, ouvert=1)
    a("PORTE_COL_AV", p_col("PORTE_COL_AV", COLS[0]), "PORTE_JAMBE", "Col de cygne avant de la porte de jambe", "[M] photo Daher b, vue officielle", (5, 2, 3)); a("PORTE_COL_AR", p_col("PORTE_COL_AR", COLS[1]), "PORTE_JAMBE", "Col de cygne arrière de la porte de jambe", "[M] photo Daher b", (5, 2, -3))
    a("PORTE_COLS_VIS", p_vis_cols(), "PORTE_JAMBE", "Vis des platines des deux cols et leur fil à freiner", "[M] photo Daher b", (4, 1, 0), niv=1, ouvert=1)
    a("PORTE_SUPPORT_AV", p_support(COLS[0]["a"][0]), "AILE", "Chape fixe avant de la charnière de porte", "[E] forme ; [M] axe", (0, 5, 3), ouvert=1); a("PORTE_SUPPORT_AR", p_support(COLS[1]["a"][0]), "AILE", "Chape fixe arrière de la charnière de porte", "[E] forme ; [M] axe", (0, 5, -3), ouvert=1)
    a("PORTE_BIELLE", p_bielle(), "BIELLE_PORTE", "Bielle réglable qui entraîne la porte de jambe", "[M] longueur et bout visible : photo Daher b ; [P] embout noir : photo Daher e", (4, -2, 4), ouvert=1); e, Me = p_equerre()
    a("PORTE_EQUERRE", e, "PORTE_JAMBE", "Équerre blanche de la bielle, vissée dans la porte", "[M] photo Daher b", (6, 0, 0), ouvert=1); a("PORTE_EQUERRE_VIS", p_vis_equerre(Me), "PORTE_JAMBE", "Vis, axe et goupille de l'équerre", "[P] photo Daher b", (5, 0, 0), niv=1, ouvert=1)
    a("PORTE_BASSE_PANNEAU", pb, "COULISSE", "Porte basse, solidaire de la fourche : face extérieure", "[M] D-FBNV, photo Daher b", (7, -5, 0), "Y", niv=5, ouvert=1); a("PORTE_BASSE_CAISSON", cb, "COULISSE", "Porte basse : face intérieure à bord en biseau", "[M] photo Daher b", (5, -5, 0), densite=1.0, ouvert=1, niv=5)
    a("PORTE_BASSE_JOINT", j2, "COULISSE", "Joint noir du chant de la porte basse", "[E]", (7, -5, 0), densite=.5, niv=1, ouvert=1); a("PORTE_FERRURE", p_ferrure(), "COULISSE", "Ferrures gris clair qui tiennent la porte basse sur la fourche", "[M] photo Daher b (ferrure haute) ; [E] plaque de l'essieu", (3, -5, 0), ouvert=1)
    a("PORTE_ATTACHES", p_attaches(), "COULISSE", "Attaches sombres, cale et boulons noirs de la porte basse", "[M] photo Daher b", (4, -5, 0), ouvert=1); a("PORTE_BASSE_VIS", p_vis_basse(), "COULISSE", "Quatre paires de vis de la porte basse", "[M] D-FBNV, à 20 mm", (8, -5, 0), "Y", niv=1, ouvert=1)
    return L_
