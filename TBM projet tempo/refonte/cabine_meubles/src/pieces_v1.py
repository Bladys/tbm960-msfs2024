# -*- coding: utf-8 -*-
"""Module `cabine_meubles` : bas des parois, tablettes, accoudoirs et creux a prises, table et sa pochette, meubles bas, ecran de confort, sol, rails, soute et filet (modele CABINE du jeu).
Planche G (TBM960_CABINE_MEUBLES), plus les matieres repetees : X carbone, M moquette, R bandes (sangles, bord surjete), U surpiqures et vis, E etiquettes.
Repere H en pouces : x > 0 a gauche de l'avion, y en haut, a vers le nez. Un point d'une paroi se donne par (a, y) et sa hauteur h au-dessus de la face du cuir, vers la cabine.
Cotes : T/cockpit_d/cabine/faits_cabine.md 1.4 et releves de T/refonte/cabine_meubles/JOURNAL.md (photos calees de F-HAHF et N960MR) ; [M] mesure, [E] estime.
Interfaces gardees de la 0.7.0 : y_tab (dessus des tablettes), mur_d et mur_g (nu du cuir), bord_pc (encadrement de la porte de cabine), A_TABLE (troncon de paroi porte par l'issue), section_soute."""
import math, os
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from geo import *
import formes as X
import surface_fuselage as S
import rubans as RB
import pieces_fus_cabine as CA

G_, D_ = 1, -1
MM = 1 / 25.4
YP = CA.YP                                         # dessus de la moquette
DECORS, LIGNES, FEUX = [], [], []

# finitions
CUIR, MOULE, NOIR, SABLE = "z_cuir_paroi", "z_moule_paroi", "z_doublure", "z_sable"
CARBONE, MOQ = "composite_noir", "moquette"        # X et M : la matiere vient de l'image repetee, pas de la finition

# limites
AV, AR = -150.1, -243.85                           # bouts des parois : joint du poste, marche de la soute
PORTE = -195.24                                    # montant avant de la porte de cabine
T0, T1 = CA._voisin("pieces_fus_vitrage", "A_TABLE", (-172.47, -193.03)); T0, T1 = T0 + .12, T1 - .12          # troncon de paroi porte par l'issue de secours (voisin `vitrage`)
Y_ISS = 5.87                                       # dessus des pieces fixes sous l'issue, qui commence a 5,93
Y_BAS = -12.95                                     # bas du cuir, au-dessus de la plinthe [M] N960MR : -13,1
J = .03                                            # demi-jeu des joints entre panneaux [M] : 1,5 mm
TAB0, TAB1 = -207.0, -195.4                        # panneau de la table [M] F-HAHF

mur = {1: CA.mur_g, -1: CA.mur_d}
ipl = CA.ipl
y_tab = lambda a: float(CA.y_tab(a))
y_haut = lambda a: y_tab(a) - .50                  # haut du cuir, sous la tablette
# couture horizontale des panneaux : a droite [M] F-HAHF ; a gauche elle plonge vers la porte [M] Guide p. 11
y_cd = lambda a: float(ipl(a, [(-246, 3.25), (-232.8, 3.35), (-216.4, 3.66), (-207.0, 3.76)] if a <= -206.9 else [(-206.9, 4.07), (-195.5, 4.04), (-172.4, 4.31), (-150, 4.60)]))
y_cg = lambda a: float(ipl(a, [(-246, 3.5), (-238, 3.7), (-196.2, 2.95), (-194, 3.25), (-191.4, 3.75), (-190.2, 4.0), (-186.9, 4.2), (-172, 4.5), (-150, 5.0)]))


# ================================================================== outils : panneaux garnis, creux moules
def direct(C):
    """contour ferme (n, 2) dans le sens direct"""
    C = np.asarray(C, float); return C if aire(C) > 0 else C[::-1].copy()


def dense(C, pas):
    """contour ferme dont les longs cotes sont recoupes tous les `pas` pouces, sommets gardes"""
    C = np.asarray(C, float); R = []
    for p, q in zip(C, np.roll(C, -1, 0)): k = max(1, int(math.ceil(np.linalg.norm(q - p) / pas - 1e-6))); R += [p + (q - p) * i / k for i in range(k)]
    return np.array(R)


def ecart(P, C):
    """distance de chaque point au contour ferme C"""
    A, d = C, np.roll(C, -1, 0) - C; P = np.asarray(P, float)[:, None]; t = np.clip(((P - A) * d).sum(2) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return np.sqrt(((A + d * t[..., None] - P) ** 2).sum(2)).min(1)


def dans(P, C):
    """points a l'interieur du contour ferme C"""
    P = np.asarray(P, float); x, y = P[:, :1], P[:, 1:]; A, B = C, np.roll(C, -1, 0); d = np.where(np.abs(B[:, 1] - A[:, 1]) < 1e-12, 1e-12, B[:, 1] - A[:, 1]); return (((A[:, 1] > y) != (B[:, 1] > y)) & (x < (B[:, 0] - A[:, 0]) * (y - A[:, 1]) / d + A[:, 0])).sum(1) % 2 == 1


def maille(C, trous=(), pts=()):
    """triangles (sens direct) d'un contour plan perce, passant par des points libres ; indices dans [contour, trous, points]"""
    L = [np.asarray(C, float)] + [np.asarray(t, float) for t in trous]; V, E = [], []
    for c in L: k = len(V); V += [Vector((float(x), float(y))) for x, y in c]; E += [(k + i, k + (i + 1) % len(c)) for i in range(len(c))]
    V += [Vector((float(x), float(y))) for x, y in pts]; v, _, f, ov, _, _ = delaunay_2d_cdt(V, E, [], 0, 1e-7); g = np.array([x[:] for x in v]); id_ = [o[0] if o else -1 for o in ov]; m = g[np.array(f)].mean(1); ok = dans(m, L[0])
    for t in L[1:]: ok &= ~dans(m, t)
    r = [tuple(id_[i] for i in q) for q, k in zip(f, ok) if k]; assert all(i >= 0 for q in r for i in q), "contours qui se croisent"; return r


def semis(C, trous, pas, pres=.9, bord=None):
    """points interieurs d'un panneau : un rang a `bord` du contour, puis une grille en quinconce"""
    C = np.asarray(C, float); lo, hi = C.min(0), C.max(0); P = []
    if bord:
        for c, s in [(C, 1)] + [(np.asarray(t, float), -1) for t in trous]:
            for p, q in zip(c, np.roll(c, -1, 0)):
                l = np.linalg.norm(q - p)
                if l < .6: continue
                k = max(1, round(l / pas)); n = np.array([-(q - p)[1], (q - p)[0]]) / l * s; P += [p + (q - p) * (i + .5) / k + n * bord for i in range(k)]
    nx, ny = max(1, round((hi[0] - lo[0]) / pas)), max(1, round((hi[1] - lo[1]) / pas)); G = [(lo[0] + (i + .5 * (j % 2) + .25) * (hi[0] - lo[0]) / nx, lo[1] + (j + .5) * (hi[1] - lo[1]) / ny) for j in range(ny) for i in range(nx + 1)]; R = []
    for Q, m in ((P, (bord or 0) * .92), (G, max(pres, (bord or 0) * 1.7))):
        if not len(Q): continue
        Q = np.array(Q); k = dans(Q, C) & (ecart(Q, C) > m)
        for t in trous: t = np.asarray(t, float); k &= ~dans(Q, t) & (ecart(Q, t) > m)
        for q in Q[k]:
            if all(np.hypot(*(q - r)) > .45 * pas for r in R): R.append(q)
    return np.array(R).reshape(-1, 2)


def _pose(c, V, F, U, fin, f):
    """(a, y, h) -> H ; UV vues de la cabine, jamais en miroir ; faces tournees vers la cabine"""
    f = f or mur[c]; P = Piece().ajoute([(c * (f(y, a) - h), y, a) for a, y, h in V], F if c > 0 else [q[::-1] for q in F], [[(c * U[i][0], U[i][1]) for i in (q if c > 0 else q[::-1])] for q in F] if len(U) == len(V) else U, fin); P.sens = True; return P


def panneau(c, C, trous=(), r=.17, fond=.42, bombe=.05, large=3.0, pas=3.4, n=3, fin=CUIR, f=None, haut=0.0, fond_trou=None, bord=.8):
    """panneau garni pose sur la paroi c (1 gauche, -1 droite) : contour C [(a, y)] a coins arrondis, bord roule de rayon r qui plonge de `fond` dans le joint, coussin leger de hauteur `bombe` ; trous : contours ou la matiere plonge de meme (de fond_trou).
    Un seul ilot, deplie a plat sans etirement : le grain continue dans l'arrondi."""
    C = dense(direct(C), pas); H = [dense(direct(t), pas) for t in trous]; th = np.linspace(0, math.pi / 2, n + 1); L = r * math.pi / 2; V, F, U, B_ = [], [], [], []
    for B, s, fo in [(C, 1, fond)] + [(h, -1, fond if fond_trou is None else fond_trou) for h in H]:
        pr = ([(0.0, -fo, r - fo)] if fo > r + 1e-6 else []) + [(r * (1 - math.cos(t)), -r * (1 - math.sin(t)), r * t) for t in th]; E = np.array(X.rentre(B, s * r)); W = (B - E) / r; m, o = len(B), len(V)
        for d, h, l in pr: V += [(a, y, haut + h) for a, y in (np.array(X.rentre(B, s * d)) if d else B)]; U += [tuple(q) for q in E + W * (L - l)]
        for i in range(len(pr) - 1):
            for j in range(m): k = (j + 1) % m; q = (o + i * m + j, o + i * m + k, o + (i + 1) * m + k, o + (i + 1) * m + j); F.append(q if s > 0 else q[::-1])
        B_.append((E, o + (len(pr) - 1) * m))
    E0, EH = B_[0][0], [e for e, _ in B_[1:]]; P = semis(E0, EH, pas, bord=bord if bombe else None) if bombe or f is None else np.zeros((0, 2)); o = len(V); d = ecart(P, E0) if len(P) else []
    for e in EH: d = np.minimum(d, ecart(P, e)) if len(P) else d
    for (a, y), x in zip(P, d): t = min(1.0, x / large); V.append((a, y, haut + bombe * t * t * (3 - 2 * t))); U.append((a, y))
    I = [b + i for e, b in B_ for i in range(len(e))] + list(range(o, o + len(P))); F += [tuple(I[i] for i in q) for q in maille(E0, EH, P)]; return _pose(c, V, F, U, fin, f)


def bac(c, H, prof, r=.17, rb=.16, dep=.06, pas=3.4, nb=2, fin=MOULE, f=None, haut=0.0, fin_fond=None, bossu=False):
    """creux moule sous l'ouverture H d'un panneau (memes points) : part du bas du rouleau, paroi en depouille, conge, fond"""
    B = dense(direct(H), pas); m = len(B); R = [(0.0, -r)] + [(dep + rb * (1 - math.cos(t)), -prof + rb * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, nb + 1)]; V, F, U = [], [], []; s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(B, -1, 0) - B, axis=1))]; v = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(R), axis=0).T))]
    for d, h in R: V += [(a, y, haut + h) for a, y in (np.array(X.rentre(B, d)) if d else B)]
    for i in range(len(R) - 1):
        for j in range(m): k = (j + 1) % m; F.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j)); U.append([(600 + s[j], -v[i]), (600 + s[j + 1], -v[i]), (600 + s[j + 1], -v[i + 1]), (600 + s[j], -v[i + 1])])
    n = len(F); E = np.array(V)[-m:, :2]; o = (len(R) - 1) * m; T_ = maille(E); F += [tuple(o + i for i in q) for q in T_]; U += [[(V[i][0] + 900, V[i][1]) for i in q] for q in F[n:]]
    if c < 0: U = [[(-a, y) for a, y in u[::-1]] for u in U]
    return _pose(c, V, F, U, [fin] * n + [fin_fond or fin] * len(T_), f)


def au_mur(c, P, h=0.0, f=None):
    """points (a, y) portes sur la paroi, et normales vers la cabine"""
    f = f or mur[c]; P = np.asarray(P, float); h = np.broadcast_to(h, len(P)); Q = np.array([(c * (f(y, a) - e), y, a) for (a, y), e in zip(P, h)]); d = .3; N = np.array([np.cross((c * (f(y, a + d) - f(y, a - d)), 0, 2 * d), (c * (f(y + d, a) - f(y - d, a)), 2 * d, 0)) for a, y in P]); N /= np.linalg.norm(N, axis=1)[:, None]; N[N[:, 0] * c > 0] *= -1; return Q, N


def m_mur(c, a, y, h=0.0, tour=0.0, f=None):
    """repere pose sur la paroi : Z vers la cabine, X dans le sens de lecture, Y en haut"""
    Q, N = au_mur(c, [(a, y)], h, f); return X.repere(Q[0], N[0], (0, 0, c)) @ rot("Z", tour)


def suite(f, a0, a1, pas=6.0):
    """points (a, f(a)) de a0 a a1"""
    k = max(1, int(math.ceil(abs(a1 - a0) / pas))); return [(a0 + (a1 - a0) * i / k, f(a0 + (a1 - a0) * i / k)) for i in range(k + 1)]


def coins(L, R, pas=30.0):
    """contour dont seuls les coins donnes {indice: rayon} sont arrondis ; les autres points sont gardes"""
    return X.adouci([tuple(p) for p in L], [R.get(i, 0.0) for i in range(len(L))], pas)


def contour(*bords, r=.24):
    """contour fait de bords bout a bout (listes de points) : chaque raccord entre deux bords est arrondi au rayon r"""
    L, K = [], {}
    for b in bords:
        b = [tuple(p) for p in b]
        if L and np.hypot(L[-1][0] - b[0][0], L[-1][1] - b[0][1]) < 1e-6: b = b[1:]
        K[max(0, len(L) - 1) if L and len(bords) > 1 else 0] = r; L += b
    if np.hypot(L[-1][0] - L[0][0], L[-1][1] - L[0][1]) < 1e-6: L = L[:-1]
    n = len(L); R = {}
    for i in range(n):                                                          # un coin est un point ou la direction tourne de plus de 25 degres
        u, v = np.subtract(L[i], L[i - 1]), np.subtract(L[(i + 1) % n], L[i]); t = abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v)))
        if t > 25: R[i] = r
    return coins(L, R)


# ================================================================== paroi basse : cuir, creux moules, doublure, plinthe
VIDE_AV = X.adouci([(-191.0, 3.0), (-188.8, -2.32), (-179.7, -2.0), (-178.5, -1.24), (-177.2, 3.2)], [.3, 1.0, .8, .5, .3], 22.5)          # creux sous l'accoudoir intermediaire [M] N960MR, deux photos
VIDE_AR = X.adouci([(-233.1, 1.9), (-230.6, -4.4), (-219.2, -1.0), (-217.9, 2.3)], [.3, 1.1, .6, .3], 22.5)                         # plaque moulee sous l'accoudoir arriere droit [M] F-HAHF et N960MR
BAIE_AR = X.adouci([(-228.8, 1.05), (-228.8, -3.30), (-223.2, -1.72), (-223.2, 1.05)], .36, 22.5)                                       # baie des prises et du rangement [M] F-HAHF
NICHE = X.adouci([(-194.85, 5.02), (-189.15, 5.02), (-189.15, 8.62), (-194.85, 8.62)], .42, 22.5)                                   # logement du porte-gobelet gauche, 142 x 90 mm


def grandit(C, d): return np.array(X.rentre(direct(C), -d))


def paroi(c):
    """panneaux de cuir d'un cote, sans le panneau de la table : bords roules, joints de 1,5 mm"""
    P = Piece(); hb = lambda a: Y_BAS; e = .04
    if c < 0:
        s = y_cd; hs, bs = (lambda a: s(a) + J), (lambda a: s(a) - J)
        P += panneau(c, contour(suite(hs, T0 + J, AV), suite(y_haut, AV, T0 + J)))                                                       # avant, au-dessus de la couture
        P += panneau(c, contour(suite(hb, T0 + J, AV), suite(bs, AV, T0 + J)), pas=4.0)                                                   # avant, au-dessous
        P += panneau(c, contour(suite(hs, TAB1 + J, T0 - J), [(T0 - J, Y_ISS), (T1, Y_ISS), (T1, y_haut(T1)), (TAB1 + J, y_haut(TAB1))]), pas=3.0, large=1.2)          # bande sous l'issue et montant fixe derriere elle
        P += panneau(c, contour(suite(hs, AR, TAB0 - J), suite(y_haut, TAB0 - J, AR)))                                                   # arriere, au-dessus de la couture
        P += panneau(c, contour(suite(hb, AR, T0 - J), suite(bs, T0 - J, TAB1 + J), [(TAB1 + J, -6.85), (TAB0 - J, -6.85)], suite(bs, TAB0 - J, AR)), trous=[grandit(VIDE_AV, e), grandit(VIDE_AR, e)], pas=3.6)          # grand panneau bas, d'un seul tenant sous la pochette [M] F-HAHF
    else:
        s = y_cg; hs, bs = (lambda a: s(a) + J), (lambda a: s(a) - J); bp = lambda y: float(CA.bord_pc(y)) - .02
        P += panneau(c, contour(suite(hs, T0 + J, AV), suite(y_haut, AV, T0 + J))); P += panneau(c, contour(suite(hb, T0 + J, AV), suite(bs, AV, T0 + J)), pas=4.0)
        P += panneau(c, contour(suite(hs, PORTE, T0 - J, 2.0), suite(y_haut, T0 - J, PORTE)), trous=[grandit(NICHE, e)], pas=3.0)
        P += panneau(c, contour(suite(hb, PORTE, T0 - J), suite(bs, T0 - J, PORTE, 2.0)), trous=[grandit(VIDE_AV, e)], pas=3.6)
        P += panneau(c, contour([(AR, hs(AR)), (bp(s(-239.8)), s(-239.8) + J)], [(bp(7.0), 7.0), (bp(y_haut(-240.2)), y_haut(-240.2)), (AR, y_haut(AR))]), pas=3.0)          # derriere la porte
        P += panneau(c, contour([(AR, Y_BAS), (bp(Y_BAS), Y_BAS)], [(bp(y), y) for y in (-9.0, -4.0, 0.0)] + [(bp(bs(-239.8)), bs(-239.8)), (AR, bs(AR))]), pas=3.0)
    P.sens = True; return P


def creux():
    """creux moules sous les accoudoirs, baie arriere, logement du porte-gobelet"""
    P = Piece(); k = dict(fin=MOULE, bombe=0.0, r=.07, fond=.36, n=2, pas=3.4)
    for c in (G_, D_):
        cadre = np.array(X.rentre(direct(VIDE_AV), .20)); P += panneau(c, VIDE_AV, trous=[cadre], haut=-.05, fond_trou=.07, f=mur[c], **k) + bac(c, cadre, 1.15, r=.07, rb=.28, dep=.10, haut=-.05)
    P += panneau(D_, VIDE_AR, trous=[BAIE_AR], haut=-.05, fond_trou=.07, f=mur[D_], **k) + bac(D_, BAIE_AR, 1.05, r=.07, rb=.20, dep=.08, haut=-.05)
    P.sens = True; return P
