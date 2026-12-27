# -*- coding: utf-8 -*-
"""Module `cabine_meubles` : bas des parois, tablettes, accoudoirs et creux a prises, table et sa pochette, meubles bas, ecran de confort, sol, rails, soute et filet (modele CABINE du jeu).
Planche G (TBM960_CABINE_MEUBLES), plus les matieres repetees : X carbone, M moquette, R bandes (sangles, bord surjete), U surpiqures et vis, E etiquettes (dessins_fus_cabine_meubles.py).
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
from dessins_fus_cabine_meubles import TAILLES

G_, D_ = 1, -1
MM = 1 / 25.4
YP = CA.YP                                         # dessus de la moquette
DECORS, LIGNES, FEUX = [], [], []

# ---- deux choix du joueur, une ligne chacun (une image de chaque choix : T/refonte/cabine_meubles/COMPTE_RENDU.md)
PAROI_BASSE = os.environ.get("TBM_PAROI_BASSE", "claire")          # "claire" : cuir BEIGE GRAY, harmonie LONDON du guide ; "sombre" : BLACK EBONY, comme F-HAHF et N960MR
TABLETTES_EN = os.environ.get("TBM_TABLETTES", "carbone")          # "carbone" (verni), "bois_sombre" (SAPELLI MAT) ou "bois_clair" (KOTO MAT) : tablettes, pochette a documents, table

# finitions de la planche G (finitions.py)
(CUIR, MOULE), NOIR, SABLE, METAL, ALU, PLAST = dict(claire=("z_cuir_paroi", "z_moule_paroi"), sombre=("z_cuir_ebene", "z_moule_ebene"))[PAROI_BASSE], "z_doublure", "z_sable", "z_chrome", "z_alu_rail", "z_plastique"
CARBONE, MAT_TAB = dict(carbone=("composite_noir", "carbone verni"), bois_sombre=("z_bois_sombre", "bois sombre mat"), bois_clair=("z_bois_clair", "bois clair mat"))[TABLETTES_EN]; MOQ = "moquette"          # carbone (planche X) et moquette (M) : la matiere vient de l'image repetee, pas de la finition
PLANCHE_TAB = dict(atlas="X") if TABLETTES_EN == "carbone" else dict(atlas="G", densite=.8)          # le bois est peint dans la planche G, fil dans le sens de l'avion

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
bord_porte = lambda y: float(CA.bord_pc(y)) - .02


# ================================================================== outils : contours, panneaux garnis, creux moules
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


def semis(C, trous, pas, bord=None, pres=.9):
    """points interieurs d'un panneau : un rang a `bord` du contour, puis une grille en quinconce"""
    C = np.asarray(C, float); lo, hi = C.min(0), C.max(0); P = []; R = []
    for c, s in ([(C, 1)] + [(np.asarray(t, float), -1) for t in trous]) if bord else ():
        for p, q in zip(c, np.roll(c, -1, 0)):
            l = np.linalg.norm(q - p)
            if l < .6: continue
            k = max(1, round(l / pas)); n = np.array([-(q - p)[1], (q - p)[0]]) / l * s; P += [p + (q - p) * (i + .5) / k + n * bord for i in range(k)]
    nx, ny = max(1, round((hi[0] - lo[0]) / pas)), max(1, round((hi[1] - lo[1]) / pas)); G = [(lo[0] + (i + .5 * (j % 2) + .25) * (hi[0] - lo[0]) / nx, lo[1] + (j + .5) * (hi[1] - lo[1]) / ny) for j in range(ny) for i in range(nx + 1)]
    for Q, m in ((P, (bord or 0) * .92), (G, max(pres, (bord or 0) * 1.7))):
        if not len(Q): continue
        Q = np.array(Q); k = dans(Q, C) & (ecart(Q, C) > m)
        for t in trous: t = np.asarray(t, float); k &= ~dans(Q, t) & (ecart(Q, t) > m)
        for q in Q[k]:
            if all(np.hypot(*(q - r)) > .45 * pas for r in R): R.append(q)
    return np.array(R).reshape(-1, 2)


def rouleau(r, fond, n=3):
    """profil d'un bord roule, du fond du joint au plat : [(retrait, hauteur)]"""
    return ([(0.0, -fond)] if fond > r + 1e-6 else []) + [(r * (1 - math.cos(t)), -r * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, n + 1)]


def coussin(c, C, profil, g, trous=(), pas=3.4, semer=True, bord=.8, bombe=0.0, large=3.0, base=0.0, fin=CUIR, dos=False):
    """panneau dessine a plat par son contour C et les trous [(contour, profil)], borde du profil [(retrait, hauteur[, 1 si la hauteur est absolue])] donne du dehors vers le plat ; g(a, b, h) porte un point dans H.
    base : hauteur du plat, nombre ou fonction ; dos : ferme l'envers du panneau, au premier rang du profil ; bombe : leger coussin sur `large` pouces. Un seul ilot, deplie a plat sans etirement : le grain et la trame continuent dans l'arrondi. c = -1 : cote droit, UV et faces retournees pour ne rien voir en miroir."""
    C = dense(direct(C), pas); H = [(dense(direct(t), pas), p) for t, p in trous]; V, F, U, B_ = [], [], [], []; b0 = base if callable(base) else (lambda a, b: base)
    for B, s, pr in [(C, 1, profil)] + [(h, -1, p) for h, p in H]:
        D = [q[0] for q in pr]; E = np.array(X.rentre(B, s * D[-1])) if D[-1] else B; W = np.array(X.rentre(B, -s)) - B; m, o = len(B), len(V); R = [[(a, y, q[1] + (0 if len(q) > 2 else b0(a, y))) for a, y in (np.array(X.rentre(B, s * q[0])) if q[0] else B)] for q in pr]; h_ = np.array([[p[2] for p in r] for r in R]); L = np.vstack([np.zeros(m), np.cumsum(np.hypot(np.diff(D)[:, None], np.diff(h_, axis=0)), axis=0)]) if len(pr) > 1 else np.zeros((1, m))          # longueur vraie de la tranche en chaque point : la trame du carbone ne s'etire pas
        for r, l in zip(R, L): V += r; U += [tuple(u) for u in E + W * (L[-1] - l)[:, None]]
        for i in range(len(pr) - 1):
            for j in range(m): k = (j + 1) % m; q = (o + i * m + j, o + i * m + k, o + (i + 1) * m + k, o + (i + 1) * m + j); F.append(q if s > 0 else q[::-1])
        B_.append((E, o + (len(pr) - 1) * m))
    E0, EH = B_[0][0], [e for e, _ in B_[1:]]; P = semis(E0, EH, pas, bord if bombe else None) if semer else np.zeros((0, 2)); o = len(V); d = ecart(P, E0) if len(P) else []
    for e in EH: d = np.minimum(d, ecart(P, e)) if len(P) else d
    for (a, y), x in zip(P, d): t = min(1.0, x / large); V.append((a, y, b0(a, y) + bombe * t * t * (3 - 2 * t))); U.append((a, y))
    I = [b + i for e, b in B_ for i in range(len(e))] + list(range(o, o + len(P))); F += [tuple(I[i] for i in q) for q in maille(E0, EH, P)]
    if dos:                                                                                                 # envers : memes points que le premier rang, faces retournees, ilot a part
        o = len(V); m = len(C); K = [V[i] for i in range(m)]; oh = [m * len(profil)]; T_ = [np.array([k[:2] for k in K])]; tr = []
        for h, p in H: b = oh[-1]; tr.append(np.array([V[b + i][:2] for i in range(len(h))])); K += [V[b + i] for i in range(len(h))]; oh.append(b + len(h) * len(p))
        V += K; U += [(200 - k[0], k[1]) for k in K]; F += [tuple(o + i for i in q[::-1]) for q in maille(T_[0], tr)]
    return _pose(c, V, F, [[U[i] for i in q] for q in F], fin, g)


def _pose(c, V, F, U, fin, g):
    """F, U : faces et UV donnees dans le plan (a, b), sens direct"""
    P = Piece().ajoute([g(*v) for v in V], F if c > 0 else [q[::-1] for q in F], [[(c * x, y) for x, y in (u if c > 0 else u[::-1])] for u in U], fin); P.sens = True; return P


au_nu = lambda c, f=None: (lambda a, y, h: (c * ((f or mur[c])(y, a) - h), y, a))                                           # porte un point (a, y, hauteur) sur la paroi


def panneau(c, C, trous=(), r=.13, fond=.42, bombe=.05, **k):
    """panneau de cuir garni pose sur la paroi c ; trous : contours ou le cuir plonge comme a ses bords"""
    return coussin(c, C, rouleau(r, fond), au_nu(c), [(t, rouleau(r, fond)) for t in trous], bombe=bombe, **k)


def bac(c, H, prof, r=.17, rb=.16, dep=.06, pas=3.4, nb=2, fin=MOULE, g=None, haut=0.0, fin_fond=None):
    """creux moule sous l'ouverture H d'un panneau (memes points) : part du bas du rouleau, paroi en depouille, conge, fond"""
    B = dense(direct(H), pas); m = len(B); R = [(0.0, -r)] + [(dep + rb * (1 - math.cos(t)), -prof + rb * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, nb + 1)]; V, F, U = [], [], []; s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(B, -1, 0) - B, axis=1))]; v = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(R), axis=0).T))]
    for d, h in R: V += [(a, y, haut + h) for a, y in (np.array(X.rentre(B, d)) if d else B)]
    for i in range(len(R) - 1):
        for j in range(m): k = (j + 1) % m; F.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j)); U.append([(600 + s[j], v[i]), (600 + s[j + 1], v[i]), (600 + s[j + 1], v[i + 1]), (600 + s[j], v[i + 1])])
    n = len(F); E = np.array(V)[-m:, :2]; o = (len(R) - 1) * m; T_ = maille(E); F += [tuple(o + i for i in q) for q in T_]; U += [[(V[i][0] + 900, V[i][1]) for i in q] for q in F[n:]]
    return _pose(c, V, F, U, [fin] * n + [fin_fond or fin] * len(T_), g or au_nu(c))


def grille(G, U, fin, vers=None):
    """nappe ouverte sur une grille de points G (m, n, 3), UV U (m, n, 2) ; vers : direction ou regarde l'ensemble (les faces et le sens des UV sont mis d'accord)"""
    G, U = np.asarray(G, float), np.asarray(U, float); m, n, _ = G.shape; F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]; W = U.reshape(-1, 2); return oriente(Piece().ajoute(G.reshape(-1, 3), F, [[tuple(W[i]) for i in q] for q in F], fin), vers)


def oriente(p, vers=None):
    """retourne les faces si l'ensemble ne regarde pas vers `vers`, puis les UV si elles sont en miroir"""
    def aires(): return np.array([sum((np.cross(p.v[f[i]] - p.v[f[0]], p.v[f[i + 1]] - p.v[f[0]]) for i in range(1, len(f) - 1)), np.zeros(3)) for f in p.f])
    if vers is not None and float(aires().sum(0) @ np.asarray(vers, float)) < 0: p.f = [f[::-1] for f in p.f]; p.uv = [u[::-1] for u in p.uv]
    if sum(aire(u) for u in p.uv) < 0: p.uv = [[(-x, y) for x, y in u] for u in p.uv]
    p.sens = True; return p


def fini(p, angle=None, sens=True):
    """derniere retouche d'une somme de morceaux : angle vif au-dela duquel une arete reste nette, sens des coques ouvertes garde"""
    if angle: p = lisse(p, angle)
    p.sens = sens
    if angle: p.angle = float(angle)
    return p


def au_mur(c, P, h=0.0, f=None):
    """points (a, y) portes sur la paroi, et normales vers la cabine"""
    f = f or mur[c]; P = np.asarray(P, float); h = np.broadcast_to(h, len(P)); Q = np.array([(c * (f(y, a) - e), y, a) for (a, y), e in zip(P, h)]); d = .3; N = np.array([np.cross((c * (f(y, a + d) - f(y, a - d)), 0, 2 * d), (c * (f(y + d, a) - f(y - d, a)), 2 * d, 0)) for a, y in P]); N /= np.linalg.norm(N, axis=1)[:, None]; N[N[:, 0] * c > 0] *= -1; return Q, N


def m_mur(c, a, y, h=0.0, tour=0.0, f=None):
    """repere pose sur la paroi : Z vers la cabine, X dans le sens de lecture, Y en haut"""
    Q, N = au_mur(c, [(a, y)], h, f); return X.repere(Q[0], N[0], (0, 0, c)) @ rot("Z", tour)


def suite(f, a0, a1, pas=6.0):
    """points (a, f(a)) de a0 a a1"""
    k = max(1, int(math.ceil(abs(a1 - a0) / pas))); return [(a0 + (a1 - a0) * i / k, f(a0 + (a1 - a0) * i / k)) for i in range(k + 1)]


def contour(*bords, r=.16, pas=30.0, seuil=25.0):
    """contour fait de bords mis bout a bout (listes de points) : les coins de plus de `seuil` degres sont arrondis au rayon r"""
    L = []
    for b in bords:
        for p in b:
            if not L or math.hypot(L[-1][0] - p[0], L[-1][1] - p[1]) > 1e-6: L.append((float(p[0]), float(p[1])))
    if math.hypot(L[-1][0] - L[0][0], L[-1][1] - L[0][1]) < 1e-6: L = L[:-1]
    n = len(L); R = []
    for i in range(n): u, v = np.subtract(L[i], L[i - 1]), np.subtract(L[(i + 1) % n], L[i]); t = abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v))); R.append(r if t > seuil else 0.0)
    return X.adouci(L, R, pas)


def grandit(C, d): return np.array(X.rentre(direct(C), -d))


def etiquette(nom, sur, M, libelle, ref="", **k):
    """marquage de la planche E, dessine par dessins_fus_cabine_meubles.py, pose dans le repere M de la piece `sur`"""
    l, h = TAILLES[nom]; DECORS.append(dict(dict(nom=nom, sur=sur, o=tuple(M[:3, 3]), n=tuple(M[:3, 2]), x=tuple(M[:3, 0]), l=l, h=h, libelle=libelle, ref=ref), **k))


# ================================================================== paroi basse : cuir, creux moules, doublure, plinthe
VIDE_AV = X.adouci([(-191.1, 3.30), (-188.8, -2.32), (-179.7, -2.0), (-178.5, -1.24), (-177.1, 3.50)], [.3, 1.0, .8, .5, .3], 22.5)          # creux sous l'accoudoir intermediaire [M] N960MR, deux photos
LOGE_AR = X.adouci([(-190.40, 3.05), (-188.45, -1.98), (-182.55, -1.78), (-181.15, 3.08)], [.5, .85, .6, .5], 22.5)                      # grande loge, derriere la cloison penchee [M]
LOGE_AV = X.adouci([(-180.45, 3.08), (-181.75, -1.74), (-179.8, -1.68), (-178.85, -1.06), (-177.70, 3.12)], [.3, .4, .5, .35, .3], 22.5)      # petite loge des prises [M]
VIDE_AR = X.adouci([(-233.1, 1.9), (-230.6, -4.4), (-219.2, -1.0), (-217.9, 2.3)], [.3, 1.1, .6, .3], 22.5)                         # plaque moulee sous l'accoudoir arriere droit [M] F-HAHF et N960MR
BAIE_AR = X.adouci([(-228.8, 1.05), (-228.8, -3.30), (-223.2, -1.72), (-223.2, 1.05)], .36, 22.5)                                       # baie des prises et du rangement [M] F-HAHF
NICHE = X.adouci([(-194.72, 4.95), (-189.15, 5.65), (-189.0, 8.95), (-193.35, 8.70), (-193.72, 8.02), (-194.62, 7.92)], [.2, .3, .25, .50, .26, .2], 18)          # logement du porte-gobelet gauche : l'ouverture ne commence qu'apres le nez rond [M] guide London, camera corrigee de 2,3 po d'apres la paroi droite
P_POCHE = -6.85                                    # sous la pochette, le cuir du bas continue


def paroi(c):
    """panneaux de cuir d'un cote, sans le panneau de la table : bords roules, joints de 1,5 mm"""
    P = Piece(); hb = lambda a: Y_BAS; e = .04; q = lambda *b, **k: panneau(c, contour(*b), **k)
    s = y_cd if c < 0 else y_cg; hs, bs = (lambda a: s(a) + J), (lambda a: s(a) - J)
    P += q(suite(hs, T0 + J, AV), suite(y_haut, AV, T0 + J)) + q(suite(hb, T0 + J, AV), suite(bs, AV, T0 + J), pas=4.0)                      # avant, au-dessus et au-dessous de la couture
    if c < 0:
        P += q(suite(hs, TAB1 + J, T0 - J), [(T0 - J, Y_ISS), (T1, Y_ISS), (T1, y_haut(T1)), (TAB1 + J, y_haut(TAB1))], pas=3.0, large=1.2)          # bande sous l'issue et montant fixe derriere elle
        P += q(suite(hs, AR, TAB0 - J), suite(y_haut, TAB0 - J, AR))                                                                 # arriere, au-dessus de la couture
        P += q(suite(hb, AR, T0 - J), suite(bs, T0 - J, TAB1 + J), [(TAB1 + J, P_POCHE), (TAB0 - J, P_POCHE)], suite(bs, TAB0 - J, AR), trous=[grandit(VIDE_AV, e), grandit(VIDE_AR, e)], pas=3.6)          # grand panneau bas, d'un seul tenant sous la pochette [M] F-HAHF
    else:
        P += q(suite(hs, PORTE, T0 - J, 2.0), suite(y_haut, T0 - J, PORTE), trous=[grandit(NICHE, e)], pas=3.0); P += q(suite(hb, PORTE, T0 - J), suite(bs, T0 - J, PORTE, 2.0), trous=[grandit(VIDE_AV, e)], pas=3.6)
        P += q([(AR, hs(AR)), (bord_porte(s(-239.8)), s(-239.8) + J), (bord_porte(7.0), 7.0), (bord_porte(y_haut(-240.2)), y_haut(-240.2)), (AR, y_haut(AR))], pas=3.0)          # derriere la porte
        P += q([(AR, Y_BAS), (bord_porte(Y_BAS), Y_BAS)], [(bord_porte(y), y) for y in (-9.0, -4.0, 0.0)] + [(bord_porte(bs(-239.8)), bs(-239.8)), (AR, bs(AR))], pas=3.0)
    return P


def panneau_table():
    """panneau de cuir qui cache la table repliee : il bascule vers l'allee autour de son bord bas [M] ; cassure cousue a hauteur de la couture des voisins"""
    s = lambda a: float(ipl(a, [(-207.03, 4.07), (-195.4, 4.03)])); y1 = lambda a: y_tab(a) - .74; a0, a1 = TAB0 + J, TAB1 - J
    return panneau(D_, contour(suite(lambda a: s(a) + J * .6, a0, a1), suite(y1, a1, a0))) + panneau(D_, contour([(a0, -7.05), (a1, -7.05)], suite(lambda a: s(a) - J * .6, a1, a0)))


def creux():
    """creux moules sous les accoudoirs, logement du porte-gobelet gauche et son volet a bord creuse"""
    P = Piece(); bo, tr = rouleau(.07, .36, 1), rouleau(.07, .07, 1); k = dict(fin=MOULE, base=-.05, pas=3.4, semer=False)
    for c in (G_, D_):
        P += coussin(c, VIDE_AV, bo, au_nu(c), [(LOGE_AR, tr), (LOGE_AV, tr)], **k) + bac(c, LOGE_AR, 1.25, r=.07, rb=.30, dep=.10, haut=-.05) + bac(c, LOGE_AV, .55, r=.07, rb=.14, dep=.06, haut=-.05, nb=1)
    P += coussin(D_, VIDE_AR, bo, au_nu(D_), [(BAIE_AR, tr)], **k) + bac(D_, BAIE_AR, 1.10, r=.07, rb=.18, dep=.06, haut=-.05)
    P += bac(G_, grandit(NICHE, .04), 2.05, r=.13, rb=.13, dep=.05, nb=2)
    bv = np.array([(-189.14, 8.28), (-189.7, 8.16), (-190.4, 8.00), (-191.1, 7.87), (-191.8, 7.80), (-192.5, 7.79), (-193.2, 7.82), (-193.9, 7.86), (-194.50, 7.82)]); V = X.adouci([(-194.60, 5.05), (-189.27, 5.75)] + [tuple(p) for p in CA.lisse_ligne(bv, 1)], [.18, .22, .12] + [0] * (len(CA.lisse_ligne(bv, 1)) - 2) + [.14], 22.5); P += coussin(G_, V, [(.07, -.30, 1), (0, -.22, 1), (0, -.02), (.02, .035), (.07, .06)], au_nu(G_), fin=MOULE, base=.02, pas=2.0, semer=False, dos=True)          # volet : bord du haut releve point par point [M] London
    return P


def doublure():
    """fond sombre continu derriere les joints : une rainure ne montre jamais la structure ; retours de fermeture contre la porte, le poste et la soute"""
    P = Piece(); h = -.40; e = .06; dd = lambda c, C, trous=(): P_(c, C, trous); g0 = lambda c: au_nu(c)
    def P_(c, C, trous): return coussin(c, C, [(0, h, 1), (.02, h, 1)], au_nu(c), [(t, [(0, h, 1), (.02, h, 1)]) for t in trous], fin=NOIR, base=h, pas=7.0)
    y0, y1 = Y_BAS - .25, lambda a: y_haut(a) + .12; r = lambda C, d: np.array(X.rentre(direct(C), d))
    P += dd(D_, contour([(AR + .05, y0), (AV - .05, y0)], suite(y1, AV - .05, T0 + .02), [(T0 + .02, Y_ISS - .05), (T1 - .02, Y_ISS - .05)], suite(y1, T1 - .02, AR + .05), r=0), [r(VIDE_AV, .10), r(VIDE_AR, .10)])
    P += dd(G_, contour([(PORTE + .05, y0), (AV - .05, y0)], suite(y1, AV - .05, PORTE + .05), r=0), [r(VIDE_AV, .10), r(NICHE, .06)])
    P += dd(G_, contour([(AR + .05, y0), (bord_porte(y0) - .1, y0), (bord_porte(-4) - .1, -4), (bord_porte(4) - .1, 4), (bord_porte(9.0) - .1, y1(-240.2)), (AR + .05, y1(AR))], r=0))
    for c in (G_, D_):                                                                                      # retours : du cuir a la peau de la structure
        for a, s, bas, d in ([(PORTE - .03, -1, YP + .02, -2.2)] if c > 0 else []) + [(AV + .03, 1, YP + .02, -2.55), (AR - .02, -1, YP + 6.9, -2.36)]:
            Y = [bas, max(bas + .5, Y_BAS), -6.0 if bas < -9 else -4.0, -2.0, 4.0, 7.0, y_haut(a) + .05]; G = np.array([[(c * x, y, a) for x in ((lambda u, v: (u, max(u + .25, v)))(mur[c](y, a - s) + .10, CA._peau_x(y, a, c, d)))] for y in Y]); P += grille(G, [[(abs(p[0]), p[1]) for p in L] for L in G], MOULE, (0, 0, s))
        xm = min(CA._peau_x(YP + 6.8, -244, 1, -2.0), CA._peau_x(YP, -244, 1, -1.7)) - .45; G = np.array([[(c * x, y, AR - .02) for x in (min(xm, CA._peau_x(y, AR, c, -1.2) - .3), CA._peau_x(y, AR, c, -1.2))] for y in (YP + .02, -13.4, -11.2, YP + 6.9)]); P += grille(G, [[(abs(p[0]), p[1]) for p in L] for L in G], MOULE, (0, 0, 1))          # joue entre la contremarche de la soute et la paroi
    A = np.linspace(T0, T1, 4); P += grille([[(-(CA._peau_x(6.0, a, -1, -2.55) * (1 - t) + (mur[D_](6, a) + .12) * t), Y_ISS - .02, a) for a in A] for t in (0, 1)], [[(a, t) for a in A] for t in (0, 1)], NOIR, (0, 1, 0))          # dessus du mur bas au droit de l'issue
    A = [TAB0 - .30, TAB1 + .30]; hh = -2.05; Y = [-7.3, 0.0, 4.0, 9.35]                                    # caisson de la table : fond et joues, derriere le panneau
    f = mur[D_]; P += grille([[(-(min(f(y, a) - hh, CA._peau_x(y, a, -1, -.9))), y, a) for a in A] for y in Y], [[(-a, y) for a in A] for y in Y], NOIR, (1, 0, 0))
    for a, s in ((A[0], 1), (A[1], -1)): P += grille([[(-x, y, a) for x in (min(f(y, a) - hh, CA._peau_x(y, a, -1, -.9)), f(y, a) + .30)] for y in Y], [[(x, y) for x in (0, 1.7)] for y in Y], NOIR, (0, 0, s))
    return P


def plinthe():
    """boudin de cuir au pied des parois, en saillie sur les panneaux [M] N960MR ; il porte les sorties d'air chaud du manuel (page 7.10.10)"""
    P = Piece(); Pr = [(-.36, -12.80), (-.05, -12.90), (.20, -12.98), (.36, -13.12), (.45, -13.36), (.47, -13.7), (.47, -15.08), (.42, -15.62)]
    for c, a0, a1 in ((D_, AV, AR), (G_, AV, PORTE), (G_, bord_porte(-14.0), AR)):
        k = max(1, round(abs(a1 - a0) / 7.0)); A = np.linspace(a0, a1, k + 1); G, U = [], []
        for a in A: Q = np.array([(c * min(mur[c](y, a) - h, (bord_sol(a, c) - .12) if y < -15 else 99), y, a) for h, y in Pr]); v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; G.append(Q); U.append([(c * a, -t) for t in v])
        P += grille(G, U, CUIR, (-c, 0, 0))
    return P


# ================================================================== accoudoirs de paroi
#   stations (a, saillie, epaisseur) du bout avant vers l'arriere ; le dessus est au niveau de la couture des panneaux
ACC_AV = [(-174.7, -.10, .12), (-175.0, .44, .52), (-175.5, .94, .88), (-176.2, 1.42, 1.17), (-177.2, 1.82, 1.37), (-178.6, 2.08, 1.48), (-180.4, 2.18, 1.52), (-183.0, 2.18, 1.53), (-185.2, 2.11, 1.52), (-187.2, 1.92, 1.50), (-189.0, 1.61, 1.46), (-190.5, 1.25, 1.36), (-191.7, .86, 1.16), (-192.6, .46, .84), (-193.25, -.10, .42)]          # aile : bout avant rond, long bout arriere effile [M] N960MR 07 agrandie, guide London (bouts arriere des deux cotes), F-HAHF (dessous)
ACC_AR = [(-216.2, -.10, .10), (-216.6, .52, .50), (-217.3, 1.12, .98), (-218.2, 1.68, 1.40), (-219.4, 2.13, 1.70), (-221.0, 2.44, 1.85), (-223.0, 2.59, 1.90), (-225.2, 2.60, 1.90), (-227.4, 2.47, 1.89), (-229.3, 2.12, 1.84), (-230.9, 1.60, 1.72), (-232.2, 1.02, 1.46), (-233.1, .50, 1.02), (-233.7, -.10, .48)]          # arriere droit [M] N960MR 07, F-HAHF


def section_acc(w, t):
    """section d'un accoudoir de saillie w et d'epaisseur t : [(saillie u, hauteur v)], du mur par le dessus un peu creux, le bourrelet et l'arete jusqu'au mur ; le rang 3 porte la surpiqure"""
    k = min(1.0, max(w, .0) / .9); e = lambda x: w - x * k; q = min(1.0, t / 1.2); v = lambda y: -y * q
    return [(-.35, 0.0), (min(e(.95), w * .5), v(.085) * k), (e(.47), v(.060) * k), (e(.24), v(-.012)), (e(.075), v(.11)), (e(.0), v(.31)), (e(.0), v(.31) - (t - .31 * q) * .28), (e(.05), -t * .62), (e(.17), -t * .78), (e(.40), -t * .905), (e(.85), -t * .97), (-.35, -t)]


def accoudoir(c, ST, haut):
    """boudin de cuir galbe : dessus plat, arete roulee, dessous qui rentre vers le mur ; rend la piece et les deux lignes de surpiqure (points, normales)"""
    A = np.array(ST, float); A = CA.lisse_ligne(A, 2); G, U = [], []; s = np.r_[0, np.cumsum(np.hypot(np.diff(A[:, 0]), np.diff(np.maximum(A[:, 1], 0))))]
    for (a, w, t), l in zip(A, s):
        y = haut(a) - .045; Q = np.array([(c * (mur[c](y + v, a) - u), y + v, a) for u, v in section_acc(w, max(t, .06))]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; G.append(Q); U.append([(-c * l, d[5] - q) for q in d])
    p = grille(G, U, CUIR, (-c, 0, 0)); G = np.array(G); L = []
    for t in (.32, .92):                                                                                    # deux rangs, de part et d'autre de l'arete du dessus
        i0, i1 = 2, len(G) - 2; P = np.array([g[3] * (1 - t) + g[4] * t for g in G[i0:i1]]); N = []
        for i in range(i0, i1): u = G[i + 1][3] - G[i - 1][3]; v = G[i][4] - G[i][3]; n = np.cross(u, v); n /= np.linalg.norm(n); N.append(n if n @ np.array([-c, .6, 0]) > 0 else -n)
        L.append((P, np.array(N)))
    return p, L


def accoudoirs():
    P = Piece(); L = []
    for c, ST, h in ((D_, ACC_AV, y_cd), (G_, ACC_AV, y_cg), (D_, ACC_AR, y_cd)): p, l = accoudoir(c, ST, h); P += p; L += [(c, *q) for q in l]
    return P, L


# ================================================================== tablettes en carbone, porte-gobelets
CH_D = [(-193.15, 19.40), (-194.2, 19.72), (-195.6, 20.22), (-197.2, 20.78), (-199.0, 21.22), (-200.8, 21.46), (-202.4, 21.50), (-203.7, 21.36), (-204.8, 20.98), (-205.8, 20.36), (-206.7, 19.76), (-207.6, 19.36), (-208.8, 19.20), (-210.0, 19.20), (-211.2, 19.32), (-212.4, 19.66), (-213.5, 20.20), (-214.6, 20.76), (-215.8, 21.18), (-217.4, 21.44), (-219.4, 21.58), (-221.6, 21.52), (-228.0, 21.12), (-235.0, 20.62), (-243.9, 20.14)]          # bord cote allee : part au ras du troncon de l'issue, renflement du porte-gobelet [M]
GOBELET = (-208.3, 21.05); R_GOB = 1.44             # anneau de 80 mm [M]
EP_TAB = .70


def tablette(c, bord, trou=None, pas=6.0):
    """planche mince vernie : dessus plat, chant arrondi de 18 mm, retour dessous ; glissee de 9 mm sous la garniture haute"""
    B = [(a, x) for a, x in bord]; a0, a1 = B[0][0], B[-1][0]; k = max(1, round(abs(a1 - a0) / 9.0)); F_ = [(a, CA._peau_x(y_tab(a), a, c, -2.2)) for a in np.linspace(a1, a0, k + 1)]
    Pr = [(.26, -EP_TAB), (.17, -EP_TAB), (.045, -EP_TAB + .05), (0, -EP_TAB + .17), (0, -.17), (.045, -.05), (.17, 0)]; g = lambda a, x, h: (c * x, y_tab(a) + h, a)
    return coussin(c, np.array(B + F_), Pr, g, [(trou, [(0, -.45), (0, -.02), (.02, 0)])] if trou is not None else [], fin=CARBONE, pas=pas, semer=False, dos=True)


def tablettes():
    """rebords de carbone au bas des garnitures, coupes au droit de l'issue de secours et de la porte de cabine"""
    droit = lambda L: [(a, x) for a, x in L]; a_, x_ = GOBELET
    P = tablette(D_, droit([(AV, 22.05), (-161.0, 22.0), (T0, 21.35)]), pas=12.0) + tablette(D_, CH_D, trou=[(a_ + R_GOB * math.cos(t), x_ + R_GOB * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)], pas=5.0)
    P += tablette(G_, [(AV, 22.05), (-172.0, 21.95), (-186.0, 21.75), (PORTE, 21.6)], pas=12.0) + tablette(G_, [(-240.42, 20.75), (-243.9, 20.55)], pas=12.0); return P


def porte_gobelets():
    """anneau chrome et coupelle du porte-gobelet droit ; pattes chromees de la tablette amovible ; poussoir du porte-gobelet gauche"""
    a, x = GOBELET; y = y_tab(a); n = (0, 1, .022); M = X.repere((-x, y, a), n, (1, 0, 0)); R = R_GOB
    P = revolution([(-.16, R - .06), (.025, R - .05), (.064, R + .01), (.062, R + .09), (.02, R + .148), (-.05, R + .14)], 36, METAL, seuil=75).T(M)          # anneau
    P += revolution([(-1.02, 0), (-1.02, R - .32), (-.94, R - .15), (-.16, R - .06)], 36, PLAST, seuil=60).T(M)                                           # coupelle
    P += revolution([(-.975, 0), (-.975, R - .42), (-1.01, R - .39)], 24, NOIR, seuil=30).T(M)                                                                        # rond antiderapant du fond
    q = lambda a: float(ipl(-a, [(-p[0], p[1]) for p in CH_D]))
    for a0, a1, h in ((-219.3, -220.55, .60), (-222.35, -223.35, .60)):                                      # pattes chromees de part et d'autre du loquet [M] F-HAHF
        am = (a0 + a1) / 2; P += X.bloc(X.rect(abs(a1 - a0), h, .07, pas=30), -.12, .055, .025, METAL).T(X.repere((-q(am), y_tab(am) - EP_TAB / 2, am), (1, 0, (q(a1) - q(a0)) / (a1 - a0)), (0, 0, -1)))
    P += X.bloc(X.rect(1.72, .40, .16, pas=30), -.12, .085, .04, PLAST).T(X.repere((-q(-221.45), y_tab(-221.45) - EP_TAB / 2, -221.45), (1, 0, 0), (0, 0, -1)))
    b = lambda a, y, l, h, z0, z1, m, e=.05: X.bloc(X.rect(l, h, .07, pas=45), z0, z1, e, m).T(m_mur(G_, a, y, 0)); P += b(-192.45, 7.72, 3.90, 1.70, -2.0, -.62, MOULE, .10) + b(-189.80, 8.62, 1.40, .26, -2.0, -.66, MOULE) + b(-189.84, 7.95, 1.42, 1.10, -2.0, -1.45, PLAST)          # bras replie du porte-gobelet gauche et sa loge sombre [M] London
    return P


# ================================================================== prises, fixations
def prises():
    """platines des accoudoirs : casque et microphone, deux ports USB ; une dans la petite loge avant de chaque cote, une dans la baie arriere droite [M] places, [E] dessin des connecteurs"""
    P = Piece(); vis = []
    for i, (c, a, y, h, tour) in enumerate(((D_, -179.62, .30, -.60, 8.0), (G_, -179.62, .30, -.60, -8.0), (D_, -227.35, -.62, -1.15, 0.0))):
        M = m_mur(c, a, y, h, tour); P += X.bloc(X.rect(1.12, 2.50, .16, pas=45), -.04, .085, .03, PLAST).T(M)
        for dy in (.80, .22): P += revolution([(.08, .235), (.145, .235), (.16, .21), (.16, .13), (.02, .125), (.02, 0)], 14, METAL, seuil=50).T(M @ tra(0, dy, 0))              # jacks casque et micro
        for dy in (-.36, -.74): P += X.bloc(X.rect(.60, .29, .04, pas=90), .07, .115, .02, NOIR).T(M @ tra(0, dy, 0)) + extrusion([(-.21, -.0425), (.21, -.0425), (.21, .0425), (-.21, .0425)], .10, .124, fin=METAL).T(M @ tra(0, dy + .03, 0))      # ports USB
        for x, dy in ((-.43, 1.10), (.43, 1.10), (-.43, -1.10), (.43, -1.10)): Q = M @ tra(x, dy, .085); vis.append((Q[:3, 3], Q[:3, 2]))
        etiquette("meu_prises_%d" % (i + 1), "CABINE_PRISES", M, "Repères des prises casque, micro et USB", "[M] place, [E] dessin", plat="mediane")
    return P, vis


# ================================================================== pochette de carbone
P0, P1 = -194.60, -206.47                          # filets chromes [M] F-HAHF
h_po = lambda y: .46 + .78 * min(1.0, max(0.0, (y + 7.05) / 5.95)) + .10 * math.sin(math.pi * min(1.0, max(0.0, (y + 7.05) / 5.95)))      # face exterieure de la pochette au-dessus du cuir : elle s'ouvre vers le haut
Y_PO = -1.14


def _coque(c, A, dh=0.0, ep=.15, fin=CARBONE, y1=Y_PO, dos=True):
    """tole pliee : face exterieure h_po, levre roulee, face interieure, tendue entre les stations A ; bouts fermes"""
    Y = np.r_[np.linspace(-7.02, y1 - .30, 6), y1 - .12]; O = [(h_po(y) + dh, y) for y in Y]; e = h_po(y1) + dh; I = [(h_po(y) - ep, y) for y in Y[::-1]]; S_ = O + [(e - .012, y1 - .035), (e - .055, y1), (e - ep + .055 - dh, y1), (e - ep + .012 - dh, y1 - .035)] + I
    m, n = len(A), len(S_); f = mur[c]; G = np.array([[(c * (f(y, a) - h), y, a) for h, y in S_] for a in A]); d = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip(S_[:-1], S_[1:])])]; U = np.array([[(c * a, -7.02 + v) for v in d] for a in A]); P = grille(G, U, fin, None)
    P = oriente(P); k = len(O)                                                                              # oriente : la face exterieure doit regarder l'allee
    n0 = np.cross(G[0][1] - G[0][0], G[1][0] - G[0][0]); s = 1 if (P.f[0] == (0, 1, n + 1, n)) else -1; n0 = n0 * s
    if n0[0] * -c < 0: P.f = [q[::-1] for q in P.f]; P.uv = [u[::-1] for u in P.uv]
    if sum(aire(u) for u in P.uv) < 0: P.uv = [[(-x, y) for x, y in u] for u in P.uv]
    for i, s in ((0, 1), (m - 1, -1)):                                                                      # tranches des bouts
        F, W = [], []
        for j in range(n // 2 - 1 if n % 2 == 0 else n // 2): q = (j, j + 1, n - 2 - j, n - 1 - j); F.append(q); W.append([(S_[t][0] * 1.0, S_[t][1]) for t in q])
        T_ = Piece().ajoute(G[i], F, W, fin); P += oriente(T_, (0, 0, s if A[0] > A[-1] else -s))
    return P


def pochette():
    """pochette a documents : partie du milieu ouverte vers le haut, bouts fixes fermes, l'arriere en quart de rond [M] F-HAHF, N960MR ; filets, jonc et loquet chromes ; carte HomeSafe"""
    c = D_; P = _coque(c, [P0 - .06, -198.0, -202.0, P1 + .06]); g = au_nu(c); R = [(0, -.05, 1), (0, -.13), (.035, -.045), (.12, 0)]
    se = lambda x0, y0, ax, ay, n, T_: [(x0 + ax * abs(math.sin(t)) ** (2 / n), y0 + ay * abs(math.cos(t)) ** (2 / n)) for t in np.radians(T_)]          # quart de rond un peu carre
    CR = X.adouci([(P1 - .06, -7.05), (P1 - .06, -1.12)] + se(-207.6, -7.05, -4.5, 5.93, 2.3, np.linspace(0, 90, 13)), [.14, .14] + [0] * 12 + [.16], 22.5); br = lambda a, y: h_po(y) * float(ipl(a, [(-212.2, .52), (-209.6, .86), (-207.0, 1.0)])); P += coussin(c, CR, R, g, base=br, fin=CARBONE, pas=2.6)
    CV = X.adouci([(P0 + .06, -7.05), (-190.2, -7.05)] + se(-192.3, -3.6, 2.68, 2.48, 2.2, np.linspace(90, 0, 9)) + [(P0 + .06, -1.12)], [.14, .5] + [0] * 9 + [.14], 22.5); P += coussin(c, CV, R, g, base=lambda a, y: h_po(y) * float(ipl(a, [(-192.6, 1.0), (-190.2, .74), (-189.4, .60)])), fin=CARBONE, pas=2.6)
    Q = _coque(c, [P0 + .055, P0 - .055], .022, .19, METAL, Y_PO + .018) + _coque(c, [P1 + .055, P1 - .055], .022, .19, METAL, Y_PO + .018)          # filets chromes
    E = np.array(X.rentre(dense(direct(CR), 2.6), .035)); E = E[(E[:, 0] < -208.0) & (E[:, 0] > -211.75) & (E[:, 1] > -4.4)]; E = E[np.argsort(-E[:, 0])]; V = np.array([g(a, y, br(a, y) - (.19 if i in (0, len(E) - 1) else .035)) for i, (a, y) in enumerate(E)])
    for _ in range(3): V[1:-1] = .25 * V[:-2] + .5 * V[1:-1] + .25 * V[2:]          # courbe sans ondulation
    Q += X.balaye(V, .088, 10, METAL)                                                                          # jonc chrome du quart de rond, incruste dans l'arete ; ses bouts plongent dans le carbone [M] F-HAHF
    M = m_mur(c, -200.5, -6.50, h_po(-6.5) + .01); Q += X.bloc(X.rect(.58, .92, .12, cy=-.10, pas=30), -.04, .06, .02, METAL).T(M) + X.bloc(X.rect(.40, .22, .06, cy=-.42, pas=45), .05, .13, .025, METAL).T(M)          # languette du bas
    return P, Q


CARTE = (-203.2, -.55)                             # centre de la carte de consignes [M] a -200,4 a -206


def carte():
    """carte plastifiee des consignes, glissee dans la pochette, appuyee contre le cuir [M] F-HAHF"""
    a, y = CARTE; M = m_mur(D_, a, y, .20) @ rot("X", -4.0); return X.bloc(X.rect(148 * MM, 105 * MM, .20, pas=30), -.012, .012, .004, "z_carte").T(M), M @ tra(0, 2.0 - TAILLES["meu_carte"][1] / 2, 0)          # l'etiquette ne couvre que le haut, au-dessus de la pochette


# ================================================================== table a deux battants
#   repere de la table : X vers le nez a partir du pli, Y du mur vers l'allee, Z vers le haut ; origine au pli, cote mur, au ras du dessus
L_AV, L_AR, PROF, EP_T = 9.12, 9.20, 13.78, .46     # 232 et 233 mm le long de la cabine, 350 mm en travers [M] ; epaisseur 11,7 mm [E]
PLI = -205.1                                       # place du pli [M]


def battant(C, R):
    """panneau de carbone verni a coins ronds et aretes roulees"""
    return coussin(1, X.adouci(C, R, 18), [(.10, -EP_T, 1), (.02, -EP_T + .05, 1), (0, -EP_T + .14, 1), (0, -.10), (.03, -.03), (.10, 0)], lambda x, y, h: (x, y, h), fin=CARBONE, pas=6.0, semer=False, dos=True)


def table():
    """battant avant, battant arriere (dessine ouvert, echancre autour du porte-gobelet), charnieres et glissieres"""
    A = battant([(0, 0), (L_AV, 0), (L_AV, PROF), (0, PROF)], [.12, .35, .95, .12]); l = -L_AR
    B = battant([(0, PROF), (l, PROF), (l, .70), (-8.3, 1.10), (-7.1, 1.46), (-3.1, 1.50), (-2.1, 1.30), (-1.0, .62), (0, .12)], [.12, .95, .35, .8, 1.2, 1.2, 1.0, 1.2, .12]); Fa, Fb = Piece(), Piece()
    for y in (2.3, PROF - 2.5): Fa += X.bloc(X.rect(.95, 1.5, .10, cx=.50, pas=45), -.03, .010, .006, METAL).T(tra(0, y, 0)); Fb += X.bloc(X.rect(.95, 1.5, .10, cx=-.50, pas=45), -.03, .010, .006, METAL).T(tra(0, y, 0)); Fa += tige(-.74, .74, .075, 10, METAL, .02).T(tra(0, y, -.02) @ rot("X", 90))          # charnieres noyees, axe au ras du dessus : les dessus se touchent une fois plies
    for x in (1.15, L_AV - 1.15): Fa += X.bloc(X.rect(.62, 11.0, .10, cy=6.3, pas=45), -EP_T - .20, -EP_T + .04, .04, ALU).T(tra(x, 0, 0))                                                                       # glissieres
    Fa += X.bloc(X.rect(1.9, .55, .10, cx=L_AV / 2, cy=PROF - .75, pas=45), -EP_T - .14, -EP_T + .02, .03, PLAST)                                                                                          # verrou
    return A, B, Fa, Fb


def pose_table(ouverte):
    """matrices des deux battants dans H : repliee derriere le panneau (dessus contre le mur, battant arriere rabattu sur l'avant), ou posee sur le panneau bascule, au ras de la tablette"""
    if ouverte: M = X.repere((-20.45, 9.20, PLI), (0, 1, 0), (0, 0, 1)); return M, M
    f = mur[D_]; h = -1.18; y0 = -4.95; y1 = y0 + PROF; p, q = [np.array([-(f(y, PLI) - h), y, PLI]) for y in (y0, y1)]; t = (q - p) / np.linalg.norm(q - p); M = np.eye(4); M[:3, 0] = (0, 0, 1); M[:3, 1] = t; M[:3, 2] = np.cross((0, 0, 1.0), t); M[:3, 3] = p; return M, M @ tra(0, 0, .02) @ rot("Y", 180)


# ================================================================== meubles bas derriere les sieges avant
L_ME, P_ME = 10.6, 12.1                            # largeur le long de la cabine, profondeur en travers
M_ME = {c: X.repere((c * 14.45, YP + .02, -160.4), (-c, 0, 0), (0, 0, c)) for c in (G_, D_)}      # X le long de la facade, Y en haut, Z vers l'allee, origine au centre du pied


def meuble():
    """rangement a deux etages : tiroir en bas, coffre a pans coupes et porte en haut, boutons-poussoirs, platine de fixation [P] brochure des options, page 36"""
    l, p = L_ME, P_ME; z = p / 2; P = Piece(); Q = X.bloc(X.rect(l + 1.5, p, .45, pas=30), 0, .16, .04, PLAST).T(X.repere((0, 0, 0), (0, 1, 0), (1, 0, 0))); V = []; k = dict(pas=30.0, semer=False, fin=CUIR); W = l / 2
    for x in (-W - .38, W + .38):
        for q in (-z + 1.0, z - 1.0): V.append((x, .165, q))
    C0 = X.rect(l, 7.42, .16, cy=3.89, pas=45); C1 = X.adouci([(-W, 7.68), (W, 7.68), (W, 12.35), (W - 2.55, 16.52), (-W + 2.55, 16.52), (-W, 12.35)], [.16, .16, 1.1, 1.3, 1.3, 1.1], 22.5)
    for C in (C0, C1): P += X.bloc(C, -z, z - .16, .10, CUIR, bas=.10)                                        # caisses
    ro = [(0, -.20, 1), (0, -.085), (.025, -.025), (.085, 0)]
    for C in (C0, C1): P += coussin(1, np.array(X.rentre(C, .06)), ro, lambda x, y, h: (x, y, z + h), bombe=.03, large=2.0, **dict(k, semer=True, pas=4.0))          # facades : tiroir et porte
    for y in (6.55, 14.2): Q += revolution([(-.02, .56), (.045, .56), (.055, .45), (.03, .42), (.075, .39), (.09, .31), (.09, 0)], 20, METAL, seuil=40).T(tra(0, y, z + .02))          # boutons-poussoirs
    return P, Q, V


def soufflage(c):
    """sortie d'air au plancher, entre le meuble et le siege [D] manuel, page 7.10.10"""
    M = X.repere((c * 10.1, YP, -168.6), (0, 1, 0), (c, 0, 0)); P = X.bloc(X.rect(7.0, 1.9, .18, pas=45), -.02, .09, .03, ALU, trous=[X.rect(6.4, 1.3, .10, pas=45)[::-1]]).T(M) + extrusion(X.rect(6.42, 1.32), -.03, .012, fin=NOIR).T(M)
    for i in range(11):                                                                                    # lames penchees : une face visible chacune
        u, v = .11 * math.cos(math.radians(32)), .11 * math.sin(math.radians(32)); a = -2.75 + i * .55; q = Piece().ajoute([(a - u, -.66, .055 + v * .6), (a + u, -.66, .055 - v * .6), (a + u, .66, .055 - v * .6), (a - u, .66, .055 + v * .6)], [(0, 1, 2, 3)], [[(0, 300), (.22, 300), (.22, 301.32), (0, 301.32)]], ALU); q.sens = True; P += q.T(M)
    return P


# ================================================================== ecran de confort
M_EC = CA.m_paroi(15.25, -197.02, -1)               # 138 x 94 mm [M]


def ecran():
    """ecran tactile des passagers : une dalle de verre noir d'un bord a l'autre, coins de 5 mm, en saillie de 5 mm [M] N960MR 09, Daher 15 ; l'image allumee est l'etiquette meu_ecran"""
    return X.bloc(X.rect(138 * MM, 94 * MM, .20, pas=22.5), -.45, .20, .04, "z_verre_noir").T(M_EC)


# ================================================================== sol : moquette, bords, rails
XR = (-15.15, -5.05, 5.05, 15.15); A_RAIL = -152.4  # axes des rails, joint avec le poste detaille (z -3,87)
AR_RAIL = {-15.15: -221.5, 15.15: -215.0, -5.05: -243.6, 5.05: -243.6}          # a gauche, le rail exterieur s'arrete avant l'echancrure de la porte


def bord_sol(a, c):
    """bord du plancher : 0,5 po derriere le nu du cuir, ou la structure si elle est plus pres"""
    return min(float(mur[c](-10, a)) + .5, CA._peau_x(YP - .3, a, c, -1.7))


def _bord_sol():
    """contour du plancher de la 0.7.0 : (x, a) du cote droit et du cote gauche, echancre au droit de la porte"""
    yb = YP - .3; px = CA._peau_x; g = lambda a: bord_sol(a, 1); d = lambda a: -bord_sol(a, -1)
    D = [(d(a), a) for a in (-150.05, A_RAIL, -170, -189.5, -205, -220, -230, -237, -243.95)]; G = [(g(-243.95), -243.95), (g(-241.5), -241.5), (g(-239.47), -239.47), (13.8, -239.47), (14.6, -233.0), (16.55, -215.0), (18.0, -206.0), (18.0, -195.6), (g(-195.2), -195.5), (g(-190), -190.0), (g(-185), -185.0), (g(A_RAIL), A_RAIL), (g(-150.1), -150.05)]
    P_ = [(px(yb, -149.9, 1, -2.0), -149.9), (px(yb, -130, 1, -2.0), -130.0), (px(yb, -111, 1, -2.0), -95.3), (-px(yb, -111, -1, -2.0), -95.3), (-px(yb, -130, -1, -2.0), -130.0), (-px(yb, -149.9, -1, -2.0), -149.9)]; return D, G, P_


def _tapis(C, y, pas, seme=True, marge=1.2):
    """nappe de moquette a plat : contour [(x, a)], mailles de `pas` pouces pour l'ombre des sommets"""
    C = dense(direct(np.array([(x, -a) for x, a in C])), pas); P = semis(C, (), pas, pres=marge) if seme else np.zeros((0, 2)); V = np.concatenate([C, P]); F = maille(C, (), P); p = Piece().ajoute([(x, y, -b) for x, b in V], F, [[tuple(V[i]) for i in q] for q in F], MOQ); p.sens = True; return p


FIL_SOL = "couture_sombre"          # fil des coutures de la moquette : ton sur ton, a peine visible [M] N960MR 06, guide Oslo
RAILS_VISIBLES = False                             # False : moquette d'un bord a l'autre, les rails sont dessous, comme sur les vrais 960 (photos 04, 06, 22, 23, contre-examen 2) ; True : rails apparents, trous au pas de 25,4 mm
LE, A_TR = 3.66, -226.7                            # les de 93 mm cousus en long, a x = +-1,83 +-5,49 +-9,15 +-12,81 +-16,47 [M] N960MR, deux photos calees ; couture en travers sous le bord des sieges arriere [M] guide Daher
X_LE = [XR[1], XR[2]]; D_LE, P_LE = .024, .012          # sol uni : deux joints fins seulement, au droit des rails du milieu ; demi-largeur et creux du joint (0,6 et 0,3 mm)


def _sol_les(D, G):
    """moquette en les : une nappe reguliere, un sillon par couture ; les colonnes qui passent la limite du plancher s'arretent sur elle"""
    L = [(x, a) for x, a in G if a <= A_RAIL + 1e-6]; dr = lambda a: float(ipl(a, sorted((q, x) for x, q in D))); S_ = [(a, x) for x, a in L]          # (a, limite gauche), de l'arriere vers l'avant
    for (x0, a0), (x1, a1) in zip(L[:-1], L[1:]):
        c = [e for q in X_LE for e in (q - D_LE, q, q + D_LE) if min(x0, x1) + 1e-3 < e < max(x0, x1) - 1e-3] if abs(a1 - a0) > .3 else []; S_ += [(a0 + (e - x0) / (x1 - x0) * (a1 - a0), e) for e in c]
        n = max(1, round(abs(a1 - a0) / 8.5)); S_ += [(a0 + (a1 - a0) * i / n, x0 + (x1 - x0) * i / n) for i in range(1, n)]
    g = lambda a: float(ipl(a, [(q, x) for x, q in L if q > -239.4])) if a > -239.4 else None; S_ += [(A_TR + e, g(A_TR + e)) for e in (-D_LE, 0, D_LE)]; R = sorted(range(len(S_)), key=lambda i: (round(S_[i][0], 4), i)); S_ = [S_[i] for i in R]
    C = [(None, 0)] + [(q + e, int(e == 0)) for q in X_LE for e in (-D_LE, 0, D_LE)] + [(99, 0)]; V, B = [], []
    for a, xg in S_:
        xd = dr(a)
        for c, k in C: x = xd if c is None else min(max(c, xd), xg); V.append((x, YP - (P_LE if k else 0), a))
    n, F, U = len(C), [], []
    for i in range(len(S_) - 1):
        for j in range(n - 1):
            q = [i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]; p = [V[t] for t in q]; ok = [t for t in range(4) if math.dist(p[t], p[t - 1]) > 1e-4]
            if len(ok) < 3 or abs(aire([(p[t][0], p[t][2]) for t in ok])) < 1e-4: continue
            le = 1.9 * sum(e < sum(w[0] for w in p) / 4 for e in X_LE); F.append(tuple(q[t] for t in ok)); U.append([(p[t][0] + le, -p[t][2]) for t in ok])          # chaque le est decale : la trame ne se repete pas d'un bord a l'autre
    P = oriente(Piece().ajoute(V, F, U, MOQ), (0, 1, 0)); return P


def sol():
    """plancher de la cabine, meme moquette et meme hauteur que le poste, puis marche et plancher sureleve de la soute"""
    D, G, P_ = _bord_sol(); i, j = 1, len(G) - 2; L_ = .70; fente = lambda a1, s: [p for x in (XR[::-1] if s > 0 else XR) for p in ((x + s * L_, A_RAIL), (x + s * L_, a1(x)), (x - s * L_, a1(x)), (x - s * L_, A_RAIL))]
    cab = _tapis(D[i:] + G[:j + 1] + fente(lambda x: AR_RAIL[x], 1), YP, 5.0) if RAILS_VISIBLES else _sol_les(D[i:], G[:j + 1]); poste = _tapis([D[1], D[0]] + P_[::-1] + [G[-1], G[-2]] + fente(lambda x: -119.0, 1), YP, 9.0, marge=3.0)          # fentes des rails
    q = [(x, a) for x, a in G[2:9]]; k = len(q); V = [(x, YP, a) for x, a in q] + [(x, YP - .24, a) for x, a in q]; cab += oriente(Piece().ajoute(V, [(n, n + 1, k + n + 1, k + n) for n in range(k - 1)], [[(float(V[m][2]), float(V[m][1])) for m in (n, n + 1, k + n + 1, k + n)] for n in range(k - 1)], MOQ), (1, 0, 0))          # tranche au droit de la porte
    w = lambda a: CA._peau_x(YP + 5.8, a, 1, -1.65); A = [-243.80, -250.0, -256.0, -262.0, -268.0, -273.2]; so = _tapis([(w(a), a) for a in A] + [(-w(a), a) for a in A[::-1]], Y_SO, 5.0)
    w = min(w(-244), CA._peau_x(YP, -244, 1, -1.7)) - .3; X_ = np.linspace(-w, w, 10); so += grille([[(x, y, -243.95) for x in X_] for y in (YP, YP + 3.2, Y_SO - .42)], [[(x, y) for x in X_] for y in (0, 3.2, 6.3)], MOQ, (0, 0, 1)); return cab, poste, so, w


Y_SO = YP + 6.8                                    # dessus du plancher de la soute, marche de 175 mm [M]


def nez(w):
    """cornieres : nez de marche de la soute et barre de seuil de la porte de cabine"""
    P = Piece(); S_ = [(-.02, -.62), (.055, -.62), (.075, -.58), (.075, .03), (.05, .075), (0, .09), (-1.30, .09), (-1.36, .06), (-1.36, -.02)]; Q = np.array([[(x, Y_SO + v, -243.95 + u) for u, v in S_] for x in (-w, 0, w)]); d = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(S_[:-1], S_[1:])])]; P += grille(Q, [[(x, v) for v in d] for x in (-w, 0, w)], ALU, (0, .5, 1)); return P


def rails():
    """rails de siege : deux levres, gorge, trous au pas de 25,4 mm (peints d'apres la position, patine_fus.py) ; troncons de 20 pouces aux UV identiques, une seule place sur la planche. Sous la moquette de la cabine il ne reste que les quatre embouts qui ferment les rails du poste"""
    S_ = [(-.685, -.02), (-.685, .055), (-.625, .11), (-.215, .11), (-.215, -.30), (.215, -.30), (.215, .11), (.625, .11), (.685, .055), (.685, -.02)]; d = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(S_[:-1], S_[1:])])]; R = []
    for a0, bout in ((-119.0, lambda x: A_RAIL), (A_RAIL, lambda x: AR_RAIL[x] if RAILS_VISIBLES else A_RAIL)):
        P = Piece()
        for x in XR:
            a, e = a0, bout(x)
            while a > e + .01: b = max(a - 20.0, e); P += grille([[(x + u, YP + v, q) for u, v in S_] for q in (a, b)], [[(v, q - a) for v in d] for q in (a, b)], ALU, (0, 1, 0)); a = b
            if a0 == A_RAIL: P += X.bloc([(-.72, -.06), (.72, -.06), (.72, .60), (.54, .78), (-.54, .78), (-.72, .60)], -.02, .15, .04, PLAST).T(X.repere((x, YP, e), (0, 1, 0), (-1, 0, 0)))          # embout
        R.append(P)
    return R


def bords():
    """bord surjete de la moquette : au joint du poste, au seuil de la porte, le long des rails apparents ; rend aussi celui du poste et les deux rangs de points de chaque couture (repere de la bande)"""
    P, Q, K = Piece(), Piece(), Piece(); n = (0, 1, 0); D, G, _ = _bord_sol()
    for x in XR:
        for s in (-1, 1):
            u = x + s * .86; Q += RB.ruban(np.array([(u, YP, -119.0), (u, YP, A_RAIL)]), n, "bord_moquette", leve=.012)
            if RAILS_VISIBLES: P += RB.ruban(np.array([(u, YP, A_RAIL), (u, YP, (A_RAIL + AR_RAIL[x]) / 2), (u, YP, AR_RAIL[x])]), n, "bord_moquette", leve=.012)
    L = [(x - .20, YP, a) for x, a in G[2:9]][1:7]; P += RB.ruban(np.array(L), n, "bord_moquette", leve=.012)
    if RAILS_VISIBLES: return P, Q, K
    P += RB.ruban(np.array([(D[1][0] + .5, YP, A_RAIL - .16), (0, YP, A_RAIL - .16), (G[-2][0] - .5, YP, A_RAIL - .16)]), n, "bord_moquette", leve=.012); h = 0.0
    for q in X_LE:
        b = -243.7 if q < 13.8 else next(a0 + (q + .12 - x0) / (x1 - x0) * (a1 - a0) for (x0, a0), (x1, a1) in zip(G[4:7], G[5:8]) if x0 <= q + .12 <= x1)          # la couture s'arrete au bord du passage de porte
        K += RB.ruban(np.array([(q, YP, A_RAIL - .42), (q, YP, b)]), n, FIL_SOL, largeur=.10, leve=.004, u0=.37 * q)
    return P, Q, K


# ================================================================== soute arriere : parois, cloison, filet
def soute():
    """parois garnies et cloison etanche penchee en haut (manuel, figure 7.3.7) : joints en creux, bord avant glisse derriere l'arche"""
    n = len(CA.T_SOUTE); G, U = [], []; J_ = {-257.6: 1}; A = [-241.1, -245.0, -249.4, -253.5, -257.50, -257.56, -257.64, -257.70, -263.0, -268.5, -273.6]
    for a in A:
        P = CA.section_soute(a)[0].copy(); P[:, 0] *= .9995
        if a in (-257.56, -257.64): c = np.array([0, 8.0]); r = P[:, :2] - c; P[:, :2] += r / np.linalg.norm(r, axis=1)[:, None] * .13
        G.append(P)
    G = np.array(G); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[2], axis=0), axis=1))]; m = d[-1] / 2; P = grille(G, [[(v - m, -(a + 257.6)) for v in d] for a in A], SABLE, (0, 0, 1)); P = oriente_dedans(P)
    f = G[0]; e = f.copy(); r = f[:, :2] - (0, 8.0); e[:, :2] += r / np.linalg.norm(r, axis=1)[:, None] * .80; P = P + grille([e, f], [[(v - m, u) for v in d] for u in (-18.0, -17.2)], SABLE, (0, 0, 1))          # retour du bord avant : les cordes de la paroi et celles de l'arche ne se suivent pas, l'appret se voyait dans le croissant
    B = G[-1][:n // 2 + 1]; o = np.argsort(B[:, 1]); xs, ys = np.abs(B[o, 0]) + .15, B[o, 1]; T_ = np.linspace(-1, 1, 9); ac = lambda y: float(CA.ac_soute(y)) + .30; C = grille([[(x * t, y, ac(y)) for t in T_] for x, y in zip(xs, ys)], [[(x * t, y) for t in T_] for x, y in zip(xs, ys)], SABLE, (0, 0, 1))
    pl = lambda x, y, h: (x, y, ac(y) + h * .97); C += coussin(1, X.rect(23.0, 15.4, 1.4, cy=3.1, pas=30), [(0, -.02), (0, .06), (.03, .12), (.10, .15)], pl, base=.0, fin=SABLE, pas=6.0, bombe=0)          # trappe de visite centrale
    for x in (-19.2, 19.2): C += grille([[(x + u, y, ac(y) + h) for u, h in ((-.11, .012), (-.05, .05), (.05, .05), (.11, .012))] for y in (-7.8, 2.0, 10.5)], [[(100 + u, y) for u in (0, .1, .2, .3)] for y in (-7.8, 2.0, 10.5)], SABLE, (0, 0, 1))          # joncs verticaux
    V = [((x, y, ac(y) + .155), (0, 0, 1)) for x in (-10.6, 0, 10.6) for y in (-3.7, 9.9)] + [((x, 3.1, ac(3.1) + .155), (0, 0, 1)) for x in (-10.6, 10.6)]; return P, C, V


def oriente_dedans(p, c=(0.0, 6.0, -258.0)):
    """retourne chaque face pour qu'elle regarde le centre d'une coque"""
    c = np.asarray(c, float)
    for i, f in enumerate(p.f):
        q = p.v[list(f)]; n = np.cross(q[1] - q[0], q[2] - q[0]) + np.cross(q[2] - q[0], q[-1] - q[0])
        if n @ (c - q.mean(0)) < 0: p.f[i] = f[::-1]; p.uv[i] = p.uv[i][::-1]
    if sum(aire(u) for u in p.uv) < 0: p.uv = [[(-x, y) for x, y in u] for u in p.uv]
    p.sens = True; return p


A_FI = -245.8                                      # pied du filet, cadre C14 [M] -246,3
X_FI = (-13.1, -7.4, 0.0, 7.4, 13.1); Y_FI = (17.1, 10.1, 3.1, -3.9)          # sangles : cinq verticales, quatre horizontales
RING, COUPE, R_AN = (13.2, 25.45, -243.2), (13.45, 26.50, -240.35), .58        # anneaux du haut et coupelles de l'arche (module cabine_parois : x 13,5 y 26,6 a -239,4) ; diametres [M] photo Daher 11, echelle : 26,4 po entre anneaux
a_fi = lambda y: float(ipl(y, [(Y_SO, A_FI), (RING[1], RING[2])]))              # le filet penche : il passe derriere les dossiers
haut_fi = lambda x: float(ipl(abs(x), [(0, 23.45), (7.4, 23.75), (RING[0], 25.35)]))          # sangle haute, cassee a chaque verticale [M]
SAN = [(.43, -.035), (-.43, -.035), (-.43, .035), (.43, .035), (.43, -.035)]          # sangle de 22 mm [M], epaisse de 1,8 mm
OEIL = [(.385, -.08), (-.385, -.08), (-.385, .08), (.385, .08), (.385, -.08)]          # sangle repliee autour d'un anneau (la bande couvre 48 mm)


def filet():
    """filet a bagages : sangle haute tendue entre deux anneaux accroches a l'arche, verticales cousues dessus, horizontales ; quatre ancrages au plancher, six sur les cotes [M] photos Daher 11 et 18, [D] manuel"""
    P, Q = Piece(), Piece(); N = (0, 0, 1.0); s = lambda L, S_=SAN, n=N: RB.ruban(np.array(L, float), n, "sangle_sombre", section=S_); demi = lambda y: abs(float(np.asarray(S.flanc(np.array([y]), np.array([A_FI]), 1, float(CA.d_soute(y, A_FI)))).ravel()[0])) - .10; xr, yr, ar = RING; b = xr - R_AN - .10
    P += s([(x, haut_fi(x), a_fi(haut_fi(x)) - .05) for x in (-b, -10.3, -7.4, 0, 7.4, 10.3, b)])
    for x in X_FI:
        c = abs(x) > 10; y1 = yr - R_AN - .10 if c else haut_fi(x) + .47; Y = [y1, 17.1, 6.5, -2.5, Y_SO + 1.15] if x else [y1, 17.1, 6.5, -4.35]; P += s([((x + .1 * math.copysign(1, x) if c and i == 0 else x) + (.05 * (-1) ** i if x else 0), y, a_fi(y) + .07) for i, y in enumerate(Y)])
    for y in Y_FI: l = demi(y) - .55 if y in (10.1, -3.9) else 13.1 + .43; P += s([(x, y + .42 * (abs(x) / l) ** 2, a_fi(y) - .01 + .03 * math.cos(math.pi * x / 6.55)) for x in np.linspace(-l, l, 7)])
    for c in (-1, 1):                                                                                       # anneaux du haut, mousquetons, sangles repliees dessus
        O_ = np.array([c * xr, yr, ar]); Q += tore(0, R_AN, .078, 16, 5, METAL).T(X.repere(O_, (0, 0, 1), (1, 0, 0)))
        P += s([(c * (b - .55), haut_fi(b) - .10, ar - .04), (c * (b + .22), haut_fi(b) + .02, ar)], OEIL) + s([(c * (xr + .1), yr - R_AN + .13, ar), (c * (xr + .06), yr - R_AN - .62, ar + .02)], OEIL)
        E = np.array([c * COUPE[0], *COUPE[1:]]); u = E - O_; u /= np.linalg.norm(u); w = np.cross(u, (0, 0, 1)); w /= np.linalg.norm(w); n = np.linalg.norm(E - O_); M = X.repere(O_, u, w); Q += revolution([(R_AN + .30, 0), (R_AN + .30, .13), (R_AN + .42, .175), (R_AN + .78, .175), (R_AN + .88, .10), (n - .12, .10), (n - .10, .21), (n + .06, .21), (n + .10, 0)], 10, METAL, seuil=50).T(M)          # corps tournant et tige
        Q += X.balaye(np.array([M[:3, 3] + M[:3, :3] @ np.array([.16 * math.sin(t), 0, R_AN + .13 - .24 * math.cos(t)]) for t in np.linspace(-.35, 2 * math.pi - 1.1, 8)]), .055, 5, METAL)          # crochet passe dans l'anneau
        for y in (10.1, -3.9): l = demi(y); _ancrage(Q, X.repere((c * (l + .06), y + .42, a_fi(y)), (-c, 0 if y > 0 else .35, 0), (0, 0, 1)))
    for x in (-13.1, -7.4, 7.4, 13.1): _ancrage(Q, X.repere((x, Y_SO, a_fi(Y_SO) + .07), (0, 1, 0), (1, 0, 0))); Q += X.bloc(X.rect(1.12, .92, .12, pas=90), -.10, .13, .04, PLAST).T(X.repere((x, -6.35, a_fi(-6.35) + .09), (0, 0, 1), (1, 0, 0)))          # ancrages du plancher et boucles de reglage
    return P, Q


def _ancrage(Q, M):
    """ferrure d'ancrage : semelle, oeil et anneau ; ajoutee sur place a la piece Q"""
    r = X.bloc(X.rect(1.15, .72, .14, pas=90), 0, .13, .03, METAL).T(M) + X.bloc(X.rect(.34, .24, .05, pas=90), .10, .46, .03, METAL).T(M) + tore(0, .40, .085, 9, 4, METAL).T(M @ tra(0, 0, .78) @ rot("X", 90)); n = len(Q.v); Q.v = np.vstack([Q.v, r.v]); Q.f += [tuple(i + n for i in f) for f in r.f]; Q.uv += r.uv; Q.m += r.m


# ================================================================== assemblage
def pieces_avant6():
    DECORS.clear(); L = []

    def aj(p, nom, libelle, ref="[M]", ec=(0, 0, 0), atlas="G", angle=None, sens=True, **k): L.append(dict(p=fini(p, angle, sens), nom="CABINE_" + nom, os_="FUSELAGE", libelle=libelle, ref=ref, eclate=ec, atlas=atlas, **k))

    def bande(p, nom, quoi, libelle, ref="[M]", ec=(0, 0, 0), **k): p.sens = True; L.append(RB.dict_ruban("CABINE_" + nom, "FUSELAGE", p, quoi, libelle, ref, eclate=ec, **k))
    cuir, mou = dict(detail="CUIR", densite=1.0), dict(detail="PEINTURE", densite=.9)
    # parois basses
    aj(paroi(G_), "MUR_BAS_G", "Paroi basse gauche : panneaux de cuir à bords roulés", ec=(8, 0, 0), angle=40, **cuir); aj(paroi(D_), "MUR_BAS_D", "Paroi basse droite : panneaux de cuir à bords roulés", ec=(-8, 0, 0), angle=40, **cuir)
    aj(creux(), "CREUX", "Creux moulés sous les accoudoirs, logement du porte-gobelet gauche et son volet", "[M] places, [E] profondeur", (0, 4, 0), angle=40, **mou); aj(plinthe(), "PLINTHE", "Boudin de cuir au pied des parois", ec=(0, -3, 0), angle=50, **cuir)
    aj(doublure(), "DOUBLURE", "Fond sombre des joints et retours de fermeture contre la structure", "[E]", (0, 0, 0), angle=30, detail="GARNITURE", densite=.5)
    p, F_ = accoudoirs(); aj(p, "ACCOUDOIRS_PAROIS", "Accoudoirs de paroi galbés, en cuir surpiqué", ec=(0, 6, 0), angle=50, **cuir)
    q = Piece()
    for c, P_, N in F_: q += RB.ruban(P_, N, "couture_claire", largeur=.20, leve=.004)
    bande(q, "COUTURES", "couture_claire", "Double surpiqûre des accoudoirs de paroi", ec=(0, 6, 0))
    # tablettes, porte-gobelets, prises, pochette
    aj(tablettes(), "TABLETTES", "Tablettes en %s au bas des garnitures" % MAT_TAB, ec=(0, 5, 0), angle=40, **PLANCHE_TAB); aj(porte_gobelets(), "PORTE_GOBELETS", "Anneau et coupelle du porte-gobelet, pattes chromées de la tablette", ec=(0, 8, 0), angle=40, densite=1.5)
    p, V = prises(); aj(p, "PRISES", "Prises casque, micro et USB des passagers", "[M] places, [E] connecteurs", (0, 4, 0), angle=30, densite=2.0)
    p, q = pochette(); aj(p, "POCHETTE", "Pochette à documents en %s" % MAT_TAB, ec=(4, 0, 0), angle=40, **PLANCHE_TAB); aj(q, "POCHETTE_CHROMES", "Filets, jonc et loquet chromés de la pochette", ec=(4, 0, 0), angle=40, densite=1.5)
    p, M = carte(); aj(p, "CARTE", "Carte de consignes HomeSafe, glissée dans la pochette", "[M] F-HAHF", (6, 3, 0), angle=30, densite=.8); etiquette("meu_carte", "CABINE_CARTE", M, "Consignes HomeSafe pour les passagers", "[M] place, [E] dessin", rug=.24)
    etiquette("meu_filet", "CABINE_MUR_BAS_D", m_mur(D_, -239.6, .6), "Limites de charge du petit filet à bagages", "[D] manuel 2.9 : panneau bas droit ; [E] place, derrière le siège arrière")
    # table
    aj(panneau_table(), "TABLE_PANNEAU", "Panneau de cuir qui cache la table ; il bascule vers l'allée", ec=(3, 0, 0), angle=40, **cuir); etiquette("meu_push", "CABINE_TABLE_PANNEAU", m_mur(D_, -206.0, 7.6), "Pastille PUSH : ouvre le panneau de la table", forme="disque", rug=.30)
    A, B, Fa, Fb = table(); Ma, Mb = pose_table(0); aj(A.T(Ma), "TABLE", "Table : battant avant en %s, rangé derrière son panneau" % MAT_TAB, "[M] cotes, [E] épaisseur", (12, 0, 0), angle=40, **PLANCHE_TAB); aj(B.T(Mb), "TABLE_BATTANT", "Table : battant arrière, rabattu sur le battant avant", "[M] cotes, [E] épaisseur", (15, 0, 0), angle=40, **PLANCHE_TAB)
    aj(Fa.T(Ma), "TABLE_FERRURES", "Charnières, glissières et verrou de la table", "[E]", (12, 0, 0), angle=40, densite=.7); aj(Fb.T(Mb), "TABLE_CHARNIERES", "Charnières du battant arrière", "[E]", (15, 0, 0), angle=40, densite=.7)
    # meubles bas
    C_, F_, vm = meuble(); aj(C_.T(M_ME[D_]), "ARMOIRES", "Rangement bas à tiroir et porte, derrière le siège avant droit", "[P] brochure des options, page 36 ; [E] cotes", (0, 9, 0), angle=40, **cuir)
    aj(C_.T(M_ME[G_]), "ARMOIRES_G", "Rangement bas à tiroir et porte, derrière le siège avant gauche", "[P] brochure des options, page 36 ; [E] cotes", (0, 9, 0), angle=40, jumeau="CABINE_ARMOIRES", **cuir)
    q = F_.T(M_ME[D_]) + F_.T(M_ME[G_]); V += [(M_ME[c] @ np.array([*p, 1]), M_ME[c][:3, 1]) for c in (D_, G_) for p in vm]
    for c in (D_, G_): q += soufflage(c)
    aj(q, "ARMOIRES_FERRURES", "Boutons-poussoirs et platines des rangements, sorties d'air du plancher", "[P] ; [D] manuel 7.10.10", (0, 9, 0), angle=35, densite=.9)
    # ecran de confort
    aj(ecran(), "ECRAN_CONFORT", "Écran tactile de confort des passagers", "[M]", (5, 0, 0), angle=30, densite=1.2); etiquette("meu_ecran", "CABINE_ECRAN_CONFORT", M_EC, "Page de confort : ventilation, température, éclairage", "[D] manuel 7.10.9 à 7.10.11 ; [P] kodiak", plat="mediane", rug=.08)
    # sol
    a, b, c, w = sol(); aj(a, "PLANCHER", "Plancher moquetté de la cabine", ec=(0, -8, 0), atlas="M", angle=30); aj(b, "PLANCHER_POSTE", "Plancher moquetté du poste, à retirer avec le poste détaillé", ec=(0, -8, 0), atlas="M", angle=30); aj(c, "PLANCHER_SOUTE", "Marche et plancher surélevé de la soute arrière", ec=(0, -8, -6), atlas="M", angle=30)
    p, q = rails(); aj(p, "RAILS_POSTE", "Rails des sièges pilotes, à retirer avec le poste détaillé", "[M] [P]", (0, -6, 0), angle=25, densite=.9); aj(q, "RAILS", "Quatre rails de fixation des sièges, trous au pas de 25,4 mm" if RAILS_VISIBLES else "Embouts des rails de sièges, au bord de la moquette", "[M] [P]", (0, -6, 0), angle=25, densite=.9)
    p, q, t = bords(); bande(p, "MOQUETTE_BORDS", "bord_moquette", "Bord surjeté de la moquette, au seuil de la porte et au joint du poste", ec=(0, -8, 0)); bande(q, "MOQUETTE_BORDS_POSTE", "bord_moquette", "Bord surjeté de la moquette du poste, à retirer avec le poste détaillé", ec=(0, -8, 0))
    if len(t.f): bande(t, "MOQUETTE_COUTURES", FIL_SOL, "Deux joints fins de moquette, au droit des rails du milieu", "[M] N960MR, guide Daher", (0, -8, 0))
    aj(nez(w), "NEZ_SOUTE", "Cornière du nez de marche de la soute", "[P] [E]", (0, -4, -6), angle=30, densite=.9)
    # soute
    p, q, vs = soute(); so = dict(detail="GARNITURE", densite=.5); aj(p, "SOUTE_PAROI", "Parois garnies de la soute arrière", ec=(0, 0, -10), angle=35, **so); aj(q, "SOUTE_CLOISON", "Cloison étanche de la soute et sa trappe de visite", "[D] figure 7.3.7, [E] trappe", (0, 0, -14), angle=35, **so)
    etiquette("meu_cent_kg", "CABINE_SOUTE_CLOISON", X.repere((0, 8.6, -272.9), (0, 0, 1), (1, 0, 0)), "Charge maximale de la soute : plaquette n° 2", "[D] manuel 2.9.1, [E] place")
    p, q = filet(); bande(p, "FILET", "sangle_sombre", "Filet à bagages : sangles tissées", "[M] [D]", (0, 0, -5)); aj(q, "FILET_FERRURES", "Ancrages, anneaux et boucles du filet", "[D] nombre et places, [E] dessin", (0, 0, -5), angle=40, densite=1.0)
    V += vs; bande(RB.pastille([(np.asarray(p, float)[:3], n) for p, n in V], "vis_inox", cote=5.4), "VIS_MEUBLES", "vis_inox", "Vis des platines, des rangements et de la trappe de visite", "[P] [E]"); return L


def pieces():
    """avec l'interieur du 26/12 (branche6.py)"""
    import sys, branche6 as B6
    if not B6.ACTIF: return pieces_avant6()
    return B6.meubles(sys.modules[__name__], pieces_avant6)
