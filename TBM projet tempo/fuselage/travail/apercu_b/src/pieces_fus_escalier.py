# -*- coding: utf-8 -*-
"""Escalier de cabine, main courante et marchepied du pilote (TBM 960).

Chaque mecanisme est dessine DEPLOYE, dans les reperes de mouv_fus_escalier.py (= K), puis ramene a l'etat releve par K.FERME[groupe].
  escalier    : repere local (u vers l'exterieur, v vers le haut, f vers l'avant) ; |f| = 7,11 a 8,05 pour les limons, 6,5 pour les marches
  main courante, marchepied : plan (x, y) de l'avion, a = epaisseur
Cotes relevees par cameras calees sur N960DH et F-HAHF (960) et sur N2PD (930, meme escalier, photo de pres) ; mecanisme : manuel, figures 7.3.11 a 7.3.13."""
import math
import numpy as np
from geo import *
from formes import repere, rect, adouci, rentre, bloc, enveloppe, balaye, coude, souple, propre, bombee
from geo import tessellate_polygon, Vector
import cotes_fuselage as F
import mouv_fus_escalier as K

POLI, NOIR, GARNI, LAITON, VIS = "alu_poli_ext", "peinture_noire", "garniture_noire", "cadmium_jaune", "visserie"
MIR = np.diag([1.0, 1.0, -1.0, 1.0])


# ================================================================== outils
def _tri(boucles, z, haut, fin, du):
    """face plane percee : boucles[0] le bord, les suivantes les trous."""
    plat = [q for b in boucles for q in b]; Fa, U = [], []
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in boucles]):
        a, b, c = (plat[i] for i in t); s = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(s) < 1e-11: continue
        t = tuple(t) if (s > 0) == haut else (t[0], t[2], t[1]); Fa.append(t); U.append([((1 if haut else -1) * plat[i][0] + du, plat[i][1]) for i in t])
    return Piece().ajoute([(x, y, z) for x, y in plat], Fa, U, fin)


def _mur(A, B, za, zb, fin, du, ferme=True):
    """bande entre deux boucles de meme taille : A a la cote za, B a la cote zb."""
    m = len(A); Fa, U = [], []; arc = 0.0; dec = du
    for i in range(m if ferme else m - 1):
        j = (i + 1) % m; l = max(math.dist(A[i], A[j]), math.dist(B[i], B[j])); h = max(abs(zb - za), math.dist(A[i], B[i]))
        if arc > 9.0: arc = 0.0; dec += 14.0
        Fa.append((i, j, m + j, m + i)); U.append([(dec + arc, za), (dec + arc + l, za), (dec + arc + l, za + h), (dec + arc, za + h)]); arc += l
    return Piece().ajoute([(x, y, za) for x, y in A] + [(x, y, zb) for x, y in B], Fa, U, fin)


def direct(C): C = [tuple(map(float, q)) for q in C]; return C if aire(C) > 0 else C[::-1]


def dalle(C, z0, z1, c=.03, b=0.0, poches=(), fin=POLI, fin_cote=None):
    """Plaque de contour C entre z0 et z1, aretes chanfreinees : c dessus, b dessous. poches : (contour, cote du fond ou None si le trou traverse, chanfrein, finition du fond ou None)."""
    P = direct(C); Q = rentre(P, c) if c else P; B = rentre(P, b) if b else P; fc = fin_cote or fin; R = Piece(); H = [(direct(h), zf, ch, ff) for h, zf, ch, ff in poches]
    haut = [Q] + [rentre(h, -ch) if ch else h for h, _, ch, _ in H]; bas = [B] + [rentre(h, -ch) if ch else h for h, zf, ch, _ in H if zf is None]
    R = R + _tri(haut, z1, True, fin, 0) + _tri(bas, z0, False, fin, 1000)
    N = ([(z0, B)] if b else []) + [(z0 + b, P), (z1 - c, P)] + ([(z1, Q)] if c else [])
    for i in range(len(N) - 1): R = R + _mur(N[i][1], N[i + 1][1], N[i][0], N[i + 1][0], fc, 2000 + 60 * i)
    for k, (h, zf, ch, ff) in enumerate(H):
        g = h[::-1]; t = haut[1 + k][::-1]; du = 4000 + 120 * k
        if ch: R = R + _mur(g, t, z1 - ch, z1, fin, du)
        if zf is None:
            if ch: R = R + _mur(t, g, z0, z0 + ch, fin, du + 20)
            R = R + _mur(g, g, z0 + ch, z1 - ch, fin, du + 40)
        else: R = R + _mur(g, g, zf, z1 - ch, fin, du + 40) + _tri([h], zf, True, ff or fin, du + 80)
    return propre(R)


def loft(S, fin=POLI, bouts=True):
    """Volume ferme passant par des sections (n, 3) de meme taille."""
    S = [np.asarray(s, float) for s in S]; m = len(S[0]); V = np.concatenate(S); Fa, U = [], []; L = np.r_[0, np.cumsum([np.linalg.norm(b.mean(0) - a.mean(0)) for a, b in zip(S[:-1], S[1:])])]; per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(S[0], -1, 0) - S[0], axis=1))]
    for i in range(len(S) - 1):
        for j in range(m): k = (j + 1) % m; Fa.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j)); U.append([(per[j], L[i]), (per[j + 1], L[i]), (per[j + 1], L[i + 1]), (per[j], L[i + 1])])
    R = Piece().ajoute(V, Fa, U, fin)
    if bouts:
        for s, haut, du in ((S[0], False, 300.0), (S[-1], True, 340.0)):
            n = np.cross(np.roll(s, -1, 0) - s.mean(0), s - s.mean(0)).sum(0) * -1; M = repere(s.mean(0), n, s[1] - s[0]); q = (np.c_[s, np.ones(m)] @ np.linalg.inv(M).T)[:, :2]; R = R + _tri([[tuple(p) for p in q]], 0, haut, fin, du).T(M)
    return R


def decale(P, d):
    """polyligne ouverte decalee de d vers la droite du sens de marche."""
    P = np.asarray(P, float); e = np.diff(P, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1); m = np.concatenate([n[:1], n[1:] + n[:-1], n[-1:]]); m /= np.linalg.norm(m, axis=1)[:, None]
    m /= np.concatenate([[1], np.maximum((m[1:-1] * n[1:]).sum(1), .4), [1]])[:, None]; return P + d * m


def arc(c, r, a0, a1, n=None):
    """points d'un arc, angles en degres."""
    n = n or max(2, int(abs(a1 - a0) / 18)); t = np.radians(np.linspace(a0, a1, n + 1)); return [(c[0] + r * math.cos(x), c[1] + r * math.sin(x)) for x in t]


def tete(d, h, empreinte="croix", fin=VIS, n=12, prof=None, fond="fond_vis", bombe=.35):
    """Tete de vis fermee, base a z = 0. empreinte : croix, six, fente, rien."""
    r = d / 2; prof = prof or .55 * h
    if empreinte == "croix": l, w = .60 * r, .17 * r; E = [(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)]
    elif empreinte == "six": E = cercle(0, 0, .52 * r, 6)
    elif empreinte == "fente": E = [(.80 * r, -.13 * r), (.80 * r, .13 * r), (-.80 * r, .13 * r), (-.80 * r, -.13 * r)]
    else: E = None
    return dalle(cercle(0, 0, r, n), 0, h, bombe * h, 0, [(E, h - prof, 0, fond)] if E else [], fin)


def ecrou(plat, h, fin=VIS, bout=0.0):
    """ecrou six pans avec bout de vis."""
    p = dalle(cercle(0, 0, plat / math.sqrt(3), 6), 0, h, .12 * plat, 0, [], fin); return p + tige(h - .01, h + bout, .27 * plat, 10, fin, .03) if bout else p


def gauche_droite(f):
    """la meme piece des deux cotes de l'escalier (z = |f|)."""
    return f(1) + f(-1).T(MIR)


L = []


def met(p, nom, os_, libelle, ref="[M] [P]", eclate=(0, 0, 0), M=None, **k):
    """range une piece dessinee deployee : M = place dans H de l'etat deploye, si la piece n'est pas deja dans le repere de son groupe."""
    if os_ in K.FERME: p2 = p.T(K.FERME[os_] @ (M if M is not None else np.eye(4)))
    else: p2 = p.T(M) if M is not None else p
    if hasattr(p, "angle"): p2.angle = p.angle
    L.append(dict(p=p2, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas="D", **k))


# ================================================================== 1. escalier de cabine
E_ = "ESCALIER"; ZI, ZA, ZE = 7.11, 7.40, 8.05                    # bord interieur de la semelle, ame, face exterieure des limons
CHAR_AV, CHAR_AR, R_CH = K.AXE_AV, K.AXE_AR, .46                 # tourillons
_col = lambda C, S, r: coude([(*q, 0) for q in S[:1]] + [(*C, 0)] + [(*S[1], 0)], [r], 15)[:, :2]
BORD_AV = np.concatenate([_col((3.90, .15), [(-.92, 1.17), (4.70, -1.625)], .42), [(5.5, -3.4), (12.4, -10.45), (16.0, -14.71)]])          # face avant de la semelle, limon avant [M]
BORD_AR = np.concatenate([_col((4.17, .40), [(-1.20, 1.17), (4.75, -1.215)], .42), [(5.33, -2.83), (6.83, -5.17), (9.0, -8.42), (10.67, -10.0), (12.17, -11.5), (13.83, -13.33), (15.42, -15.33)]])          # limon arriere [M]
P1, P2, B1, B2 = K.P1, K.P2, K.B1, K.B2


def semelle(bord, e=.17):
    return dalle([tuple(q) for q in bord] + [tuple(q) for q in decale(bord, e)[::-1]], ZI, ZE + .012, .03, .03)


def limon_avant():
    """limon avant : semelle polie en saillie, ame poli-miroir cote marches, face exterieure usinee en poches (960) [M] N960DH, F-HAHF ; dos et pied [M] N2PD."""
    c = decale(BORD_AV, .05); C = [tuple(q) for q in c[1:-1]] + [(15.90, -14.79), (14.80, -15.20), (14.62, -16.0)] + arc(P2, .52, 14, -168) + [(12.38, -16.38), (12.06, -15.12), (11.72, -14.45), (9.60, -11.62), (7.55, -9.30), (6.10, -8.35), (5.52, -7.21), (4.91, -6.22), (4.18, -4.84), (3.36, -3.54), (2.45, -2.20), (1.42, -1.02), (1.05, .02), (.86, .12)] + arc(CHAR_AV, R_CH, -92, -262)
    f = 7.55; A = adouci
    poches = [(A([(8.35, -9.05), (10.45, -8.98), (11.05, -9.68), (9.92, -11.02), (9.62, -11.02)], [.10, .12, .10, .08, .05]), f, .02, None),                              # panneau a deux facettes
              (A([(11.42, -9.98), (12.50, -11.12), (10.40, -11.12)], .09), f - .02, .02, "alu_noir_fond"),                                                           # triangle sombre du haut
              (A([(14.20, -13.10), (15.42, -14.52), (13.02, -14.52)], .09), f - .02, .02, "alu_noir_fond"),                                                          # triangle sombre du bas
              (A([(13.05, -15.05), (14.45, -15.05), (14.20, -16.15), (13.55, -16.45), (12.98, -16.20)], .10), f, .02, "alu_noir_fond")]                              # creux de la patte
    for u, v in ((12.07, -11.64), (11.59, -12.24), (12.21, -12.24), (11.72, -12.84), (12.97, -12.79), (12.50, -13.45), (13.19, -13.45), (12.67, -14.09)): poches.append((cercle(u, v, .125, 10), 7.80, .02, "fond_vis"))      # plaque percee [M]
    p = dalle(C, ZA, ZE - .02, .03, .02, poches) + semelle(BORD_AV)
    d = np.array([1.12, -1.40]); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); q0 = np.array([9.28, -8.98])                                                                    # panneau a deux facettes, dans sa poche
    S = [[(*(q0 + s * d + t * n), z) for t, z in ((-.66 + .18 * k, f - .02), (.70 - .25 * k, f - .02), (.62 - .25 * k, f + .12), (.05, f + .30), (-.58 + .18 * k, f + .12))] for s, k in ((.10, .15), (1.0, .5), (1.95, 1.0))]; p = p + loft(S)
    return p + tube(ZA - .10, ZE + .03, .20, R_CH - .03, 24, POLI, .03).T(tra(*CHAR_AV, 0))


def limon_arriere():
    """limon arriere : plaque pleine en haut, trois poches et nervure en X, pied etroit qui porte le galet blanc [M] N2PD."""
    c = decale(BORD_AR, .05); C = [tuple(q) for q in c[1:-1]] + [(15.34, -15.42), (15.10, -16.08), (14.86, -16.62)] + arc((14.25, -17.05), .42, 30, -170) + [(13.75, -16.62), (13.0, -15.5), (12.67, -14.83), (10.33, -11.5), (8.0, -9.58), (7.08, -9.08), (6.67, -8.67), (5.17, -6.0), (4.0, -3.5), (3.5, -2.5), (2.75, -1.42), (1.35, -.42), (1.05, .04), (.86, .12)] + arc(CHAR_AR, R_CH, -92, -262)
    f = 7.55; A = adouci
    poches = [(A([(8.92, -8.80), (10.38, -10.15), (10.50, -10.92), (10.25, -11.18), (8.14, -9.62)], [.12, .2, .15, .1, .1]), f, .02, None),
              (A([(10.86, -10.86), (14.10, -14.16), (12.82, -14.62), (10.55, -11.78)], [.2, .1, .1, .15]), f, .02, None),
              (A([(14.42, -14.42), (15.02, -15.18), (13.15, -14.80)], [.06, .08, .05]), f, .02, None),
              (A([(13.22, -15.12), (14.52, -15.45), (14.32, -16.22), (14.02, -16.22)], [.10, .10, .08, .08]), f, .02, None)]
    p = dalle(C, ZA, ZE - .02, .03, .02, poches) + semelle(BORD_AR)
    for u, v in ((11.12, -11.45), (12.25, -12.75), (13.20, -13.90)): p = p + dalle(cercle(u, v, .20, 14), f - .02, f + .09, .02, 0, [(cercle(u, v, .115, 12), f - .01, 0, "fond_vis")])      # bossages perces de la longue poche
    return p + tube(ZA - .10, ZE + .03, .20, R_CH - .03, 24, POLI, .03).T(tra(*CHAR_AR, 0))


def galet():
    return revolution([(ZE - .03, 0), (ZE - .03, .24), (ZE + .02, .24), (ZE + .02, .56), (ZE + .08, .63), (ZE + .32, .63), (ZE + .40, .55), (ZE + .40, .16), (ZE + .25, .13), (ZE + .25, 0)], 32, "plastique_blanc", seuil=50, fins=None).T(tra(14.25, -17.05, 0))


def vis_limons():
    """petites vis de la plaque arriere, gros boulons des axes, vis de l'ame."""
    p = Piece(); v = tete(.24, .05, "croix"); q = Piece()
    for u, w in ((3.58, -.08), (6.78, -5.45), (8.72, -8.52), (7.72, -9.36)): q = q + v.T(tra(u, w, ZE - .025))
    boulon = tete(.60, .16, "six", LAITON, 16).T(tra(0, 0, ZE + .07)) + dalle(cercle(0, 0, .43, 20), ZE - .025, ZE + .08, .02, 0, [], "acier_nu")
    q = q + boulon.T(tra(2.30, -.33, 0)) + tete(.34, .10, "six", LAITON, 14).T(tra(14.9, -15.75, ZE - .03)); p = q.T(MIR)
    v2 = v; p = p + v2.T(tra(6.55, -5.35, ZE - .025)) + v2.T(tra(4.05, -1.35, ZE - .025)) + tete(.34, .10, "six", LAITON, 14).T(tra(14.35, -15.55, ZE - .03)); return p


def axes_marches():
    """axes des deux marches : bague de bronze entre l'ame et l'equerre de la marche, rondelle de laiton et ecrou cote marche, tete cote exterieur."""
    R = Piece()
    for (u, v) in (P1, P2):
        q = revolution([(6.10, 0), (6.10, .10), (6.14, .125), (6.20, .125), (6.20, .27), (6.235, .27)], 14, VIS) + tube(6.45, ZA + .02, .15, .27, 20, "bronze", .02) + ecrou(.34, .14, "acier_nu", .09).T(tra(0, 0, 6.235 - .02) @ rot("X", 180)) + dalle(cercle(0, 0, .30, 18), 6.19, 6.23, .01, .01, [], LAITON) + tige(6.18, ZE + .02, .155, 14, "acier_nu", .02)
        q = tube(6.455, ZA + .02, .15, .27, 20, "bronze", .02) + dalle(cercle(0, 0, .30, 18), 6.175, 6.235, .015, 0, [], LAITON) + (ecrou(.36, .15, "acier_nu", .10)).T(tra(0, 0, 6.185) @ rot("X", 180)) + tige(6.18, ZE + .01, .15, 14, "acier_nu", .02) + dalle(cercle(0, 0, .29, 6), ZE - .03, ZE + .12, .04, 0, [], VIS)
        R = R + q.T(tra(u, v, 0))
    return R


def pied_arriere():
    """ferrure gris fonce qui relie le bas du limon arriere a l'axe de la marche basse."""
    C = [(15.05, -15.55), (13.95, -15.72), (13.15, -16.75)] + arc(P2, .44, 170, 320) + [(14.35, -17.35), (15.05, -16.35)]
    return dalle(C, 7.18, ZA + .02, .05, .02, [], "anodise_noir")


PL = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])      # plan horizontal : X = u, Y = w (vers l'arriere), Z = v
PAS = .485                                                       # pas des cotes du tapis [M]


def cotes_tapis(u0, n, w0, w1, v0, h=.095, larg=.375, saute=None):
    """cotes arrondies du tapis de caoutchouc, le long de w ; saute(i) rend la liste des troncons (w0, w1) de la cote i."""
    l = larg / 2; prof = [(-l, -.012), (l, -.012), (l, .55 * h), (.72 * l, .88 * h), (.30 * l, h), (-.30 * l, h), (-.72 * l, .88 * h), (-l, .55 * h)]; R = Piece()
    for i in range(n):
        u = u0 + i * PAS
        for a, b in (saute(i) if saute else [(w0, w1)]):
            R = R + loft([[(u + x * k, v0 + y * k2, -w) for x, y in prof] for w, k, k2 in ((a, .80, .72), (a + .06, 1, 1), (b - .06, 1, 1), (b, .80, .72))], "antiderapant")
    return R


U_PAL0, U_PAL1 = -1.62, 3.62; ENC = (-2.62, .82, .55)            # palier : bords arriere et avant ; echancrure de la gache et du crochet de porte (w0, w1, fond u)


def palier():
    """tole du palier et son cadre."""
    e = ENC; C = [(U_PAL0, -7.04), (U_PAL1, -7.04), (U_PAL1, 7.04), (-.95, 7.04), (-.95, 6.35), (U_PAL0, 5.62), (U_PAL0, e[1]), (e[2], e[1]), (e[2], e[0]), (U_PAL0, e[0])]
    p = dalle(adouci(C, [.12, .05, .05, .06, .12, .12, .08, .2, .2, .08]), .10, .285, .025, .02, [], NOIR).T(PL)
    p = p + dalle(rect(.46, 1.62, .06, -1.24, 1.92), .27, .50, .04, 0, [], NOIR).T(PL)                                                                           # bloc noir a deux vis de laiton, au bord de la gache
    return p


def tapis_palier():
    n = 10; u0 = -1.28
    def tr(i):
        u = u0 + i * PAS; w0, w1 = -6.86, (6.86 if u > -.62 else 5.55 + (u + 1.62) * .75); q = [(w0, w1)]
        if u - .19 < ENC[2]: q = [(w0, ENC[0] - .08), ((2.86 if u < -.8 else ENC[1] + .08), w1)]
        return q
    return cotes_tapis(u0, n, 0, 0, .283, saute=tr)


TAB = [(3.36, .270), (3.62, .315), (3.86, .235), (4.02, .08), (4.10, -.12), (4.20, -.62), (4.23, -.74), (4.33, -.92), (4.60, -2.55), (4.60, -2.88), (4.47, -3.05), (4.28, -3.05), (4.12, -2.88), (3.72, -.50), (3.36, .08)]


def tablier():
    """face avant garnie du palier, avec son arete polie et sa couture."""
    p = loft([[(3.98 + (u - 3.98) * k, v if k == 1 else -.9 + (v + .9) * .985, f) for u, v in TAB] for f, k in ((-6.97, .90), (-6.90, 1), (6.90, 1), (6.97, .90))], GARNI); return lisse(p, 50)


def arete():
    q = loft([[(u, v, f) for u, v in ((3.99, .055), (4.045, .075), (4.125, -.05), (4.155, -.20), (4.105, -.21), (4.02, -.06))] for f in (-7.0, 7.0)]); return q


def couture():
    return loft([[(4.215 + x, -.74 + y, f) for x, y in ((-.03, -.035), (.022, -.018), (.032, 0), (.022, .018), (-.03, .035))] for f in (-6.86, 6.86)], "cuir_noir") + loft([[(4.355 + x, -1.00 + y, f) for x, y in ((-.03, -.03), (.012, -.012), (.018, 0), (.012, .012), (-.03, .03))] for f in (-6.86, 6.86)], "cuir_noir")


# ------------------------------------------------------------------ contremarche
D_CTR = np.array([.857, .515]); O_CTR = np.array([11.87, -15.12]) + .30 * D_CTR
M_CTR = repere((*O_CTR, 0), (*D_CTR, 0), (0, 0, -1))              # X = w, Y = le long de la tole vers le haut, Z = vers l'exterieur


def contremarche():
    """tole noire a trois grands trous a bord tombe [M] N2PD."""
    h = 4.04; trous = [(-4.19, 2.08), (0.0, 2.08), (4.05, 2.08)]; w = 7.37
    p = dalle(rect(2 * w, h, .12, 0, h / 2), -.07, 0, .012, .012, [(cercle(x, y, 1.40, 40), None, 0, None) for x, y in trous] + [(cercle(-2.05, 3.63, .085, 8), None, 0, None), (cercle(1.75, .62, .085, 8), None, 0, None), (cercle(-7.11, .84, .07, 8), None, 0, None), (cercle(6.99, 3.44, .07, 8), None, 0, None)], NOIR)
    bord = revolution([(-.055, 1.41), (-.012, 1.47), (.012, 1.46), (.014, 1.40), (-.03, 1.335), (-.20, 1.325), (-.20, 1.36), (-.06, 1.375)], 40, NOIR, ferme=True, seuil=40)
    for x, y in trous: p = p + bord.T(tra(x, y, 0))
    for y0, y1, z0 in ((.0, .06, -.48), (h - .06, h, -.40)): p = p + dalle([(-w + .05, z0), (w - .05, z0), (w - .05, -.02), (-w + .05, -.02)], y0 + .004, y1 - .004, .015, .015, [], NOIR).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]]).T @ np.eye(4)) if False else p + dalle([(-w + .05, -.02), (w - .05, -.02), (w - .05, z0), (-w + .05, z0)], y0 + .004, y1 - .004, .015, .015, [], NOIR).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    for s in (1, -1): p = p + dalle([(s * (w + .02), 0), (s * (w - .09), 0), (s * (w - .09), -.52), (s * (w + .02), -.52)], .35, h - .35, .02, .02, [], NOIR).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))      # cornieres de fixation contre les ames
    return p


def butees():
    """butees de caoutchouc clair et rivets de la contremarche."""
    q = revolution([(-.02, 0), (-.02, .265), (.10, .265), (.17, .20), (.17, 0)], 18, "teflon", seuil=30); R = q.T(tra(-6.88, .62, 0)) + q.T(tra(6.88, .62, 0)); r = tete(.15, .035, "rien", VIS, 10)
    for x, y in ((-1.70, 1.06), (-6.35, 1.02), (-6.05, 1.10)): R = R + r.T(tra(x, y, -.01))
    return R


# ------------------------------------------------------------------ marches : MI = marche du milieu, BA = marche basse
def marche(nom, u0, u1, v, nez_bas, contour_joue, n, u_tapis, garni, pente=0.0):
    """tole, joues, tapis, nez poli a quatre vis, lisere, dessous garni. nez : face avant de (u1, v) a nez_bas ; garni : epaisseurs du dessous (avant, arriere)."""
    b = np.asarray(nez_bas, float); t = b - (u1, v); h = np.linalg.norm(t); t /= h; g = 6.20; corps = [(u0, v - .125), (u1 - .02, v - .125), (b[0] - .02, b[1] + .06), (b[0] - .22, b[1] + .03), (u0 + .35, v - .56), (u0, v - .46)]
    c = loft([[(p, q, f) for p, q in corps] for f in (-g, g)], NOIR); C = contour_joue; c = c + gauche_droite(lambda s: dalle(C, g + .01, 6.46, .03, .02, [], NOIR))
    met(c, "ESC_%s" % nom, "ESC_" + nom, LIB[nom][0], "[M] [P]", ECL[nom], K.E0 if False else None)
    met(cotes_tapis(u_tapis, n, -6.10, 6.10, v - .100), "ESC_%s_TAPIS" % nom, "ESC_" + nom, LIB[nom][1], "[M] [P]", tuple(np.array(ECL[nom]) * 1.35), densite=1.1)
    # nez : corniere polie, coins arrondis
    k = np.array([t[1], -t[0]]); k = -k if k[0] < 0 else k; e = .06; w = 6.44
    S = [(u1 - .26, v - .135), (u1 - .26, v - .045), (u1 - .03, v - .012), (u1 + .045, v - .055), tuple(b + e * k + (0, .03)), tuple(b + (0, -.01)), tuple(b + (-.10, .02)), (u1 - .05, v - .135)]
    z = loft([[(p - (.06 if j else 0) * (p > u1 - .2), q, f) for p, q in S] for f, j in ((-w, 1), (-w + .05, 0), (w - .05, 0), (w, 1))]); z = z + loft([[(p, q, f) for p, q in ((u0 - .02, v - .20), (u0 + .10, v - .20), (u0 + .10, v - .055), (u0 + .02, v - .035), (u0 - .02, v - .06))] for f in (-g + .02, g - .02)])
    met(z, "ESC_%s_NEZ" % nom, "ESC_" + nom, LIB[nom][2], "[M] [P]", tuple(np.array(ECL[nom]) + (4, 0, 0)))
    m = (np.array([u1, v]) + b) / 2 + e * k + .01 * t; q = Piece(); vs = tete(.36, .05, "croix", VIS, 14)
    for f in (-5.80, -1.93, 1.93, 5.80): q = q + vs.T(repere((*(m - .022 * k), f), (*k, 0), (0, 0, 1)) @ rot("Z", 20 * f))
    met(q, "ESC_%s_VIS" % nom, "ESC_" + nom, LIB[nom][3], "[M] [P]", tuple(np.array(ECL[nom]) + (8, 0, 0)), niv=1, densite=1.4)
    # dessous garni, en coin : il rattrape le biais de l'escalier, si bien que rangee la garniture est parallele a la paroi de la cabine
    ga, gr = garni; f0, f1 = -g - .18, g + .18; P0 = np.array([u0 + .02, v - .44]); P1_ = np.array([b[0] - .06, b[1] + .05]); S = []
    for f, r in ((f1, .10), (f1 - .10, 0), (f0 + .10, 0), (f0, .10)):
        e_ = gr + (ga - gr) * (f - f0) / (f1 - f0); d = (P1_ - P0) / np.linalg.norm(P1_ - P0); n_ = np.array([d[1], -d[0]]); a, z_ = P0 + r * d, P1_ - r * d
        S.append([(*q_, f) for q_ in (z_, a, a + n_ * (e_ - .10 - r * .6), a + d * .10 + n_ * (e_ - r * .8), z_ - d * .14 + n_ * (e_ - r * .8), z_ + n_ * (e_ - .13 - r * .6))])
    met(lisse(loft(S, GARNI), 50), "ESC_%s_DESSOUS" % nom, "ESC_" + nom, LIB[nom][4], "[M] [P]", tuple(np.array(ECL[nom]) + (0, -5, 0)))


LIB = {"MARCHE_MI": ("Marche intermédiaire : tôle noire, ses deux joues et leurs oreilles d'articulation", "Tapis à côtes de la marche intermédiaire", "Nez poli de la marche intermédiaire et baguette du bord arrière", "Quatre vis du nez de la marche intermédiaire", "Dessous garni de la marche intermédiaire, tourné vers la cabine quand l'escalier est relevé"),
       "MARCHE_BAS": ("Marche basse : tôle noire et ses deux bras courbes, articulés au bas des limons", "Tapis à côtes de la marche basse", "Nez poli de la marche basse et baguette du bord arrière", "Quatre vis du nez de la marche basse", "Dessous garni de la marche basse, en coin, tourné vers la cabine quand l'escalier est relevé")}
ECL = {"MARCHE_MI": (-6, 0, 0), "MARCHE_BAS": (-12, 2, 0)}


def marches():
    ear = [(13.18, -9.76), (13.24, -9.02), (11.6, -8.90), (9.6, -8.72), (8.55, -8.42), (8.05, -8.10)] + arc(P1, .60, 62, 200) + [(6.42, -9.20), (6.75, -9.52)]
    marche("MARCHE_MI", 5.95, 13.24, -8.90, (13.28, -9.76), adouci(ear[:6], 0) + ear[6:], 14, 6.55, (.42, .16))
    bra = [(22.62, -19.46), (22.50, -18.93), (20.2, -18.78), (17.2, -18.62), (15.6, -18.35), (14.75, -17.95), (14.25, -17.42)] + arc(P2, .52, 8, 172) + [(13.10, -17.75), (13.42, -18.55), (13.62, -19.15), (14.20, -19.42), (18.2, -19.66)]
    marche("MARCHE_BAS", 13.92, 22.60, -18.80, (22.80, -19.49), bra, 17, 14.45, (1.36, .10))


def tirette():
    """tirette chromee encastree, en haut du panneau releve, coin avant [P] v910."""
    l, h = 2.05, 1.05; q = dalle(rect(l, h, .14), -.10, .05, .03, 0, [(rect(l - .30, h - .30, .08), -.06, .02, "fond_vis")], "chrome"); q = q + dalle(rect(l - .36, .30, .05, 0, -.16), -.03, .035, .025, .0, [], "chrome"); return q


M_TIR = None


def barres():
    """barres polies qui relient les nez des deux marches ; rainures exterieures, un cran aux deux tiers [M] N2PD."""
    d = (B2 - B1) / np.linalg.norm(B2 - B1); l = float(np.linalg.norm(B2 - B1)); M = repere((*B1, 0), (0, 0, 1), (*d, 0)); a, b = .225, .285
    C = arc((l, 0), .30, -72, 72, 8) + [(l - .30, b), (7.62, b), (7.48, a), (.34, a)] + arc((0, 0), .30, 50, 310, 14) + [(.34, -a), (7.48, -a), (7.62, -b), (l - .30, -b)]
    R = lambda x0, x1, y, h: adouci([(x0, y - h), (x1, y - h), (x1, y + h), (x0, y + h)], h * .9)
    po = [(R(.62, 7.16, 0, .105), 6.90, .012, None), (R(7.86, l - .62, .135, .062), 6.92, .010, None), (R(7.86, l - .62, -.135, .062), 6.92, .010, None)]
    return gauche_droite(lambda s: dalle(C, 6.60, 7.06, .025, .025, po).T(M))


def axes_barres():
    q = tete(.40, .07, "six", LAITON, 16); return gauche_droite(lambda s: somme([q.T(tra(*p, 7.045)) + tige(6.44, 6.62, .16, 12, "acier_nu", .02).T(tra(*p, 0)) for p in (B1, B2)]))


# ------------------------------------------------------------------ verrou et poignee du limon avant, charnieres sur le seuil
def verrou():
    """patte de verrouillage polie et goupille noire a capuchon bleu, sur le col du limon avant."""
    u, v = 2.86, .84; z = ZE; p = dalle(adouci([(2.52, .28), (3.24, .12), (3.12, 1.30), (2.70, 1.42)], [.02, .02, .12, .12]), z - .10, z + .01, .03, .03)
    p = p + revolution([(z - .40, 0), (z - .40, .10), (z - .02, .10), (z - .02, .205), (z + .03, .225), (z + .10, .225), (z + .13, .20), (z + .30, .20), (z + .33, .225), (z + .40, .225), (z + .42, .15)], 16, NOIR, seuil=30).T(tra(u, v, 0))
    p = p + revolution([(z + .40, 0), (z + .40, .17), (z + .60, .17), (z + .66, .12), (z + .66, 0)], 16, "silicone_bleu", seuil=40).T(tra(u, v, 0))
    p = p + dalle(adouci([(1.55, .50), (2.05, .40), (1.95, 1.18), (1.70, 1.23)], .06), 7.55, 7.68, .025, .025)                                                 # patte trapezoidale sur laquelle on appuie (figure 7.3.12)
    return p


def cable_verrou():
    return balaye(souple([(2.86, 1.02, 8.36), (2.62, 1.42, 8.30), (1.95, 1.68, 8.12), (1.20, 1.55, 7.92), (.75, 1.20, 7.80), (.62, .92, 7.72)], .35), .038, 7, "gaine_noire")


def poignee():
    """poignee escamotable : volet poli en U, couche sur la semelle du limon avant (figure 7.3.12)."""
    a, b = np.array([4.16, -.42]), np.array([5.42, -3.22]); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); n = n if n[0] > 0 else -n; l = float(np.linalg.norm(b - a))
    U = [(7.035, -.30), (7.09, -.30), (7.09, .022), (8.085, .022), (8.085, -.30), (8.14, -.30), (8.14, .055), (8.11, .085), (7.065, .085), (7.035, .055)]
    S = [[(*(a + s * d + (y + q) * n), z) for z, y in U] for s, q in ((0, .0), (.35, .0), (l - .45, .0), (l - .10, .06), (l, .13))]; return loft(S)


def paliers(s):
    """charniere sur la tole de seuil : plaque a coins arrondis, gousset triangulaire, palier noir a deux vis, bague ; s = +1 avant, -1 arriere. Repere H."""
    A = F.applique(K.AXE_M, (0, 0, s * K.F_AXE)) if hasattr(K, "AXE_M") else (K.AXE[0] if s > 0 else K.AXE[1]); ax = K.AXE[0] - K.AXE[1]; ax[1] = 0; ax /= np.linalg.norm(ax); M = repere(A, ax * s, np.cross((0, 1, 0), ax) * 1.0); h = A[1] + 17.0
    return A, M, h


def charnieres():
    noir, poli = Piece(), Piece()
    for s in (1, -1):
        A, M, h = paliers(s); x = M[:3, 0]; M = np.eye(4); ax = (K.AXE[0] - K.AXE[1]) * (1, 0, 1); ax /= np.linalg.norm(ax); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross((0, 1, 0), ax), (0, 1, 0), ax, A; Z = np.diag([1, 1, s, 1.0])      # X vers l'exterieur, Y haut, Z vers l'avant (s = 1) ou vers l'arriere, a partir du tourillon (|f| = 7,75)
        g = .42; z0, z1 = .40, .56
        noir = noir + (dalle([(-1.05, -h + .08), (.44, -h + .08), (.44, -.05)] + arc((0, 0), g, -7, 128, 9) + [(-.62, .02)], z0, z1, .03, .03, [], NOIR)).T(M @ Z)                                    # gousset
        noir = noir + dalle(rect(1.92, .98, .20, -.42, .62), 0, .10, .03, 0, [], NOIR).T(M @ Z @ tra(0, -h, 0) @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))                                      # plaque de base
        poli = poli + (tube(.34, .92 if s < 0 else .70, .14, .27, 20, "bronze", .02) + tige(-.62, 1.02 if s < 0 else .78, .145, 14, "acier_nu", .02) + (dalle(cercle(0, 0, .52, 28), .93, 1.03, .025, .025, [], "acier_usine") + tube(.57, .74, .27, .44, 22, "caoutchouc_noir", .03) + tube(.75, .92, .26, .38, 20, "caoutchouc_noir", .03) if s < 0 else ecrou(.42, .20, VIS, .10).T(tra(0, 0, .70)))).T(M @ Z)
        if s < 0: poli = poli + (balaye(np.array([(.03, .02, .835), (.05, -.45, .835), (.10, -.72, .82)]), .022, 6, VIS) + balaye(np.array([(-.03, .02, .835), (-.02, -.45, .845), (-.06, -.66, .86)]), .022, 6, VIS)).T(M @ Z)      # goupille fendue
        v = tete(.24, .06, "croix", LAITON)
        for x_, z_ in ((-1.16, .92), (.30, .92), (-1.16, .30), (-.42, .92)): poli = poli + v.T(M @ Z @ tra(x_, -h + .095, z_) @ rot("X", -90))
    return noir, poli


def escalier():
    met(limon_avant(), "ESC_LIMON_AV", E_, "Limon avant en alliage usiné et poli : semelle, âme et poches", "[M] [P]", (0, 0, 9), densite=1.2)
    met(limon_arriere().T(MIR), "ESC_LIMON_AR", E_, "Limon arrière en alliage usiné et poli, avec sa nervure en X", "[M] [P]", (0, 0, -9), densite=1.2)
    met(galet().T(MIR), "ESC_GALET", E_, "Galet blanc du limon arrière, qui guide l'escalier dans l'encadrement", "[M] [P]", (0, 2, -13), densite=1.2)
    met(pied_arriere().T(MIR), "ESC_PIED_AR", E_, "Ferrure du bas du limon arrière, qui porte la marche basse", "[P]", (0, 0, -6))
    met(vis_limons(), "ESC_LIMONS_VIS", E_, "Vis et boulons des limons", "[M] [P]", (0, 0, 0), niv=1, densite=1.2)
    met(gauche_droite(lambda s: axes_marches()), "ESC_AXES", E_, "Axes des deux marches, avec leurs bagues de bronze", "[P]", (0, 0, 0), densite=1.2)
    met(palier(), "ESC_PALIER", E_, "Tôle du palier, échancrée autour de la gâche de la porte", "[M] [P]", (-3, 5, 0)); met(tapis_palier(), "ESC_PALIER_TAPIS", E_, "Tapis à côtes du palier", "[M] [P]", (-4, 8, 0), densite=1.1)
    met(tablier(), "ESC_TABLIER", E_, "Face avant garnie du palier", "[M] [P]", (3, 3, 0)); met(couture(), "ESC_TABLIER_COUTURE", E_, "Couture de la garniture du palier", "[P]", (3.4, 3, 0), niv=1); met(arete(), "ESC_PALIER_ARETE", E_, "Arête polie du palier", "[M] [P]", (5, 4, 0))
    met(contremarche(), "ESC_CONTREMARCHE", E_, "Contremarche en tôle noire à trois trous", "[M] [P]", (-6, -3, 0), M_CTR); met(butees(), "ESC_BUTEES", E_, "Butées de caoutchouc et rivets de la contremarche", "[M] [P]", (-3, -2, 0), M_CTR, densite=1.2)
    marches()
    met(barres(), "ESC_BARRES", "ESC_BARRES", "Barres polies qui relient les deux marches et les font basculer ensemble", "[M] [P]", (-3, 0, 0), densite=1.2); met(axes_barres(), "ESC_BARRES_AXES", "ESC_BARRES", "Axes de laiton à six pans creux des barres", "[M] [P]", (-3, 0, 0), niv=1, densite=1.4)
    met(verrou(), "ESC_VERROU", E_, "Verrou du limon avant : patte sur laquelle on appuie et goupille à capuchon bleu", "[O] [P]", (0, 4, 6), densite=1.3); met(cable_verrou(), "ESC_VERROU_CABLE", E_, "Câble de la goupille de verrouillage", "[P]", (0, 6, 6), niv=1)
    met(poignee(), "ESC_POIGNEE", E_, "Poignée escamotable du limon avant, qui sert à relever l'escalier", "[O] [P]", (-4, 2, 4), densite=1.2)
    n, p = charnieres(); met(n, "ESC_PALIERS", "FUSELAGE", "Paliers de la charnière de l'escalier, vissés sur le seuil", "[O] [P]", (0, -5, 0), densite=1.2); met(p, "ESC_PALIERS_AXES", "FUSELAGE", "Axes, bagues et vis de la charnière de l'escalier", "[P]", (0, -7, 0), densite=1.3)


# ================================================================== assemblage
DECORS, LIGNES, FEUX = [], [], []


def pieces():
    L.clear(); DECORS.clear(); escalier()
    return list(L)
