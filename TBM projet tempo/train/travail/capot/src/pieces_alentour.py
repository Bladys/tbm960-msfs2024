# -*- coding: utf-8 -*-
"""Entourage du moteur du TBM 960, d'apres la video de visite avant vol (cote gauche) et le PIM.
Les positions viennent de la video : elles sont approchees a 1 ou 2 pouces. Les pieces du cote droit, que la video ne montre pas, sont estimees."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_moteur as K
import cotes_train as KT                             # volumes du train avant : pattes de la jambe, ouverture de la cloison

BLANC = "peinture_blanche"
S_ARCEAU = 35.66                                   # arceau du bati, au droit de l'anneau de fixation du moteur
R_ARCEAU = 12.2
AXE_DEM = (4.4, .85)                               # demarreur-generateur
AXE_ALT = (11.85, 2.75)                            # alternateur de secours
AXE_CLIM = (7.0, 10.3)                             # compresseur de climatisation
S_COURROIE = 62.6


def V(x, y, s):
    return np.array(ps(x, y, s))


def droite(a, b, pas=9.0):
    a, b = np.array(a, float), np.array(b, float); n = max(1, math.ceil(np.linalg.norm(b - a) / pas))
    return np.array([a + (b - a) * i / n for i in range(n + 1)])


def rivet(d=.10, fin="visserie"):
    return revolution([(0, d), (.35 * d, .85 * d), (.6 * d, 0)], 7, fin, seuil=70)


def loft(sections, fin, bouts=(False, False), lg=9.5):
    """Surface reliant des contours 3D de meme nombre de points ; ilots UV decoupes tous les lg pouces."""
    S = [np.asarray(q, float) for q in sections]; n = len(S[0]); P = np.vstack(S); F, UV = [], []; per = [np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))] for q in S]
    larg = max(p[-1] for p in per); nb = max(1, math.ceil(larg / 14.0)); v0, bl = 0.0, 0
    for i in range(len(S) - 1):
        h = float(np.linalg.norm(S[i + 1] - S[i], axis=1).mean())
        if v0 + h > lg and v0:
            v0 = 0.0; bl += 1
        for j in range(n):
            k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); c = min(nb - 1, j * nb // n); o = 40.0 * c + 700.0 * bl
            UV.append([(per[i][j] + o, v0), (per[i][j + 1] + o, v0), (per[i + 1][j + 1] + o, v0 + h), (per[i + 1][j] + o, v0 + h)])
        v0 += h
    p = Piece().ajoute(P, F, UV, fin)
    for q, i, sens in ((bouts[0], 0, -1), (bouts[1], len(S) - 1, 1)):
        if q:
            idx = [i * n + j for j in range(n)]; idx = idx if sens > 0 else idx[::-1]; p.f.append(tuple(idx)); c = S[i].mean(0); a = norme(S[i][1] - S[i][0]); b = norme(np.cross(np.cross(a, S[i][n // 3] - S[i][0]), a))
            p.uv.append([(float((P[t] - c) @ a) + 9000 + 60 * sens, float((P[t] - c) @ b)) for t in idx]); p.m.append(fin if q is True else q)
    return p


# ================================================================== bati moteur
def _struts(c):
    a = polaire(R_ARCEAU, 38); b = polaire(R_ARCEAU, -36)
    return dict(haut=(V(c * a[0], a[1], S_ARCEAU), V(c * 17.25, 6.72, 63.6)), bas=(V(c * b[0], b[1], S_ARCEAU), V(c * 18.2, 5.95, 67.6)), sol=(V(c * b[0], b[1], S_ARCEAU), V(c * 9.5, -12.6, 70.2)), noeud=(V(c * 17.0, 6.74, 62.6), V(c * 18.8, 6.60, 69.7)))


def bati_moteur():
    """Berceau en tubes d'acier peints en blanc : arceau, six bras, deux gros noeuds arriere, silentblocs."""
    p = tore(A_S - S_ARCEAU, R_ARCEAU, .70, 72, 12, BLANC); s_ = Piece()
    for c in (1, -1):
        T = _struts(c)
        p = p + balaye(droite(*T["haut"]), .775, 16, BLANC, bouts=False) + balaye(droite(*T["bas"]), .775, 16, BLANC, bouts=False) + balaye(droite(*T["sol"]), .65, 14, BLANC, bouts=False)
        a, b = T["noeud"]; L = float(np.linalg.norm(b - a))
        p = p + revolution([(-.15, .74), (.35, 1.12), (.62, 1.25), (L - .10, 1.25), (L, 1.16), (L, 0)], 28, BLANC, seuil=50).T(repere(a, b - a))
        for q in (T["haut"][0], T["bas"][0]):                                                                              # manchons soudes sur l'arceau
            n_ = norme((q[0], q[1], 0)); p = p + revolution([(-1.15, .72), (-1.05, .86), (1.05, .86), (1.15, .72)], 16, BLANC).T(repere(q, np.cross(n_, (0, 0, 1))))
        d0 = 11.6; q, t = au_long(np.array(T["haut"]), d0)                                                                # double collerette blanche du bras superieur
        for k in (0, .62):
            p = p + revolution([(k, .76), (k, 1.02), (k + .06, 1.10), (k + .30, 1.10), (k + .36, 1.02), (k + .36, .76)], 24, BLANC).T(repere(q, t))
        # ferrures arriere boulonnees sur la cloison
        for q, r in ((T["noeud"][1], 1.3), (T["sol"][1], .9)):
            s_ = s_ + bloc(rect(r * 3.1, r * 3.1, .5), 0, .38, .06, "acier_usine").T(repere((q[0], q[1], A_S - 70.95), (0, 0, 1))) + revolution([(.3, r * 1.12), (.8, r * 1.02), (1.6, r * .98)], 24, "acier_usine").T(repere((q[0], q[1], A_S - 70.95), (0, 0, 1)))
            s_ = s_ + aux(ecrou(.31, tige_=.18), [(x, y) for x in (-r * 1.18, r * 1.18) for y in (-r * 1.18, r * 1.18)], .38).T(repere((q[0], q[1], A_S - 70.95), (0, 0, 1)))
    for th in (-2, 178, 58, 122):                                                                                          # silentblocs
        M = radial(S_ARCEAU + .19, th)
        s_ = s_ + bloc(rect(2.35, 2.35, .35), 9.63, 9.76, .03, "acier_usine").T(M) + revolution([(9.74, 1.02), (10.02, 1.02), (10.08, .96), (10.08, .7)], 26, "acier_usine").T(M)
        s_ = s_ + revolution([(10.06, .90), (10.12, 1.20), (10.75, 1.20), (10.81, .90)], 26, "gaine_noire", seuil=70).T(M) + revolution([(10.79, .7), (10.79, 1.0), (11.05, 1.0), (11.12, .9), (11.75, .86)], 26, "acier_usine").T(M)
        s_ = s_ + (ecrou(.38, tige_=.15) + revolution([(-.16, .62), (0, .62)], 16, "acier_usine")).T(radial(S_ARCEAU + .19, th, R_ARCEAU + .72))
    return p, s_


def rubans_bati():
    """Rubans PTFE bruns, colliers bleus et colliers coussines noirs poses sur les bras."""
    p = Piece()
    for c in (1, -1):
        T = _struts(c); H = droite(*T["haut"], pas=1); B = droite(*T["bas"], pas=1)
        for d, l in ((4.2, .8), (8.3, .9), (10.4, .9), (13.0, .9), (17.2, 1.1), (22.0, 1.2), (26.6, 1.3)):
            p = p + manchon(H, d, d + l, .795, "ruban_brun", 16, .01); a, t = au_long(H, d + l * .35); p = p + ligature(a, t, .80, (0, 1, 0) if d < 20 else (c, .2, 0))
        for d, l in ((7.4, 1.4), (12.0, .9)):
            p = p + manchon(B, d, d + l, .795, "ruban_brun", 16, .01)
        for d in (21.0, 25.3):                                                                                            # colliers noirs portant la ligne inox
            a, t = au_long(B, d); p = p + collier(a, t, .775, (-c * .35, .95, .1), fin="gaine_noire", acier="inox", l=1.0, lp=.7, ep=.17)
        a, _ = au_long(B, 21.0); b, _ = au_long(B, 25.3); o = np.array([-c * .55, 1.55, .15])
        p = p + tuyau([a + np.array([-c * 1.25, -1.35, 2.1]), a + o + np.array([-c * .15, -.45, .95]), a + o + (b - a) * .08, b + o, b + o + (b - a) * .5 + np.array([-c * .9, .75, 0]), b + o + (b - a) * 1.6 + np.array([-c * 2.4, .6, 0])], .19, 1.2, 10, "inox")
    return p


# ================================================================== plenum d'entree d'air
R_PLENUM = 11.6


def rayon_plenum(s):
    return float(np.interp(s, [40.0, 47.3, 52.9], [9.80, R_PLENUM, R_PLENUM]))


def _en_u(ext, inte, s0):
    """Anneau (contours exterieur et interieur) ampute de sa partie s < s0 : contour ferme en U."""
    def arc(C):
        C = [tuple(q) for q in C]; C = C if aire(C) > 0 else C[::-1]; n = len(C); i = next(i for i in range(n) if C[i - 1][1] <= s0 < C[i][1]); R = [C[(i + k) % n] for k in range(n) if C[(i + k) % n][1] > s0]; return [(R[0][0], s0)] + R + [(R[-1][0], s0)]
    return arc(ext) + arc(inte)[::-1]


def plenum():
    """Caisson d'air du moteur : cone avant, virole, paroi arriere, raccordement inferieur au conduit d'admission."""
    f = "plenum_beige"; KW = dict(souder=0)
    ext = [(40.0, 9.70), (40.15, 9.84), (47.0, 11.50), (47.4, 11.6), (52.8, 11.6), (53.12, 11.50), (53.30, 11.25), (53.36, 10.95), (53.36, 9.10)]
    inn = [(53.28, 9.10), (53.28, 10.90), (53.22, 11.18), (53.06, 11.41), (52.78, 11.50), (47.42, 11.50), (47.05, 11.41), (40.2, 9.72)]
    o = objet(rev_s(ext + inn, 96, f, ferme=True, seuil=22), "PLENUM", **KW)
    b = objet(extrusion(rect(14.4, 10.6, .8, 0, 47.1), -14.0, -7.4, fin=f).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])), "bas", **KW)
    r = objet(tige(9.0, 13.0, 2.62, 40, f, 0).T(radial(44.5, 180)), "droite", **KW); booleen(o, [b, r]); jette(b, r); nettoie(o, .4)
    # raccord inferieur (tole), jonctions, rivets
    p = Piece(); Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]]); g = rect(14.5, 10.7, .85, 0, 47.1); h = rect(14.32, 10.52, .78, 0, 47.1)
    p = p + extrusion(_en_u(g, h, 42.0), -13.9, -8.2, fin=f).T(Q) + extrusion(_en_u(rect(15.20, 11.40, 1.0, 0, 47.1), rect(14.44, 10.64, .80, 0, 47.1), 42.42), -13.47, -13.34, fin=f).T(Q)
    p = p + somme([rivet(.11).T(repere(ps(x, -13.34, 47.1 + y), (0, 1, 0))) for x, y in [(sx * 7.42, y) for sx in (-1, 1) for y in np.linspace(-4.1, 4.7, 8)] + [(x, 5.52) for x in np.linspace(-6.4, 6.4, 8)]])
    p = p + rev_s([(46.75, 11.42), (46.78, 11.56), (47.35, 11.68), (47.95, 11.68), (47.98, 11.58)], 96, f, seuil=30) + rev_s([(52.15, 11.58), (52.18, 11.66), (52.70, 11.66), (52.73, 11.58)], 96, f)
    for s, n in ((40.7, 28), (47.65, 30), (52.44, 30)):
        R = rayon_plenum(s) + (.08 if s > 45 else .02)
        for i in range(n):
            t = 360 * (i + .5) / n
            if not (228 < t < 312) or s < 41:
                p = p + rivet(.12).T(radial(s + .19, t, R))
    for t in (20, 82, 150):                                                                                              # fixations en omega du dessus
        p = p + bloc(rect(1.2, 1.5, .12), 11.55, 11.70, .03, f).T(radial(52.2, t)) + bloc(rect(.22, 1.5, .05, .6, 0), 11.6, 12.5, .03, f).T(radial(52.2, t)) + aux(ecrou(.19), [(-.25, -.45), (-.25, .45)], 11.70).T(radial(52.2, t))
    # sortie de la vanne de decharge du compresseur, cote droit
    M = radial(44.5, 180)
    p = p + revolution([(9.05, 2.40), (12.2, 2.40), (12.2, 2.52), (9.05, 2.52)], 40, f, ferme=True).T(M) + revolution([(11.05, 2.5), (11.08, 3.05), (11.20, 3.05), (11.24, 2.5)], 40, f).T(M) + revolution([(12.0, 2.5), (12.0, 2.66), (12.24, 2.66), (12.24, 2.36)], 40, "gaine_noire").T(M)
    p = p + somme([boite((-2.38, 2.38), (y - .04, y + .04), (11.7, 12.15), f).T(M) for y in (-1.4, -.7, 0, .7, 1.4)])
    # bride a joint rouge du tube de prelevement
    M = bride_prelevement(); c = enveloppe([(0, 0, 1.55), (1.75, -.55, .30), (-.9, 1.7, .30), (-1.0, -1.65, .30)], 28)
    p = p + revolution([(-2.9, 2.05), (-.34, 1.80), (-.30, 1.70), (-.30, 0)], 32, f, seuil=40).T(M) + bloc(c, -.30, .10, .04, "silicone_rouge").T(M) + bloc(rentre(c, .16), .08, .20, .03, "inox").T(M) + aux(vis12(.19), [(1.72, -.54), (-.88, 1.66), (-.98, -1.6)], .20).T(M)
    return o, p


def bride_prelevement():
    return repere(pol(rayon_plenum(45.4) + .62, 50, 45.59), (.80, .20, .56), (.2, -.95, .1))


# ================================================================== circuit de prelevement d'air (cote gauche)
D1 = norme((.06, -.75, .66)); C1 = V(15.7, 4.0, 36.5)                                                                   # vanne carree
C2 = V(16.5, -1.6, 42.0)                                                                                               # vanne horizontale


def tubes_prelevement():
    f = "inox"; M = bride_prelevement(); o = M[:3, 3]; z = M[:3, 2]; h1 = C1 - D1 * 2.45; b1 = C1 + D1 * 2.2
    p = tuyau([o - z * .2, o + z * 1.3, V(14.0, 9.75, 40.9), h1 - D1 * 1.9, h1], .90, 2.1, 20, f, lg=10.0)
    # coude en U sous la vanne carree, puis tube vers la vanne horizontale
    u = b1 + D1 * 1.55
    p = p + tuyau([u, u + D1 * 1.9, V(16.45, -4.05, 34.1), C2 + np.array([-.05, -.1, 2.7])], .88, 1.75, 20, f, lg=10.0)
    # venturi, puis gros tube vers l'arriere
    p = p + revolution([(1.65, 1.36), (2.1, 1.46), (2.9, 1.42), (3.9, 1.18), (4.9, .96), (6.0, .90), (6.9, .98), (7.7, 1.22), (8.3, 1.30), (8.4, 1.42), (8.6, 1.42)], 28, f, seuil=60).T(repere(C2, (0, .02, -1)))
    v = C2 + np.array([.05, .17, -8.75]); g = V(16.3, -1.0, 59.4)
    p = p + revolution([(0, 1.42), (.18, 1.42), (.30, 1.24)], 28, f).T(repere(v, (0, .02, -1))) + balaye(droite(v + np.array([0, 0, -.25]), g), 1.22, 22, f, bouts=False)
    p = p + revolution([(-.9, 1.22), (-.8, 1.62), (-.62, 1.74), (.35, 1.92), (.75, 2.05), (1.25, 2.05), (1.40, 1.95), (1.40, 1.55), (1.75, 1.50), (1.8, 1.24)], 32, f, seuil=40).T(repere(g, (-.25, -.02, -1)))
    p = p + tuyau([g + np.array([-.4, 0, -1.6]), g + np.array([-1.0, -.2, -4.0]), V(12.6, -2.6, 64.6), V(12.4, -3.4, 70.9)], 1.22, 2.2, 20, f, lg=10.0)
    # derivation verticale et ligne basse
    t = C2 + np.array([0, -1.2, -.6])
    p = p + tuyau([t, t + np.array([0, -1.5, 0])], .80, 1, 18, f) + tuyau([t + np.array([0, -3.4, 0]), t + np.array([0, -7.2, 0]), V(16.45, -11.9, 42.0), V(16.6, -13.3, 41.2)], .78, 2.2, 16, f, lg=10.0)
    p = p + tuyau([V(9.0, 2.2, 28.6), V(12.0, 3.2, 28.6), V(15.2, 3.0, 29.0), V(16.4, .2, 29.9), V(16.4, -3.8, 31.0), V(16.2, -6.3, 33.4), V(16.4, -7.6, 36.0)], .70, 1.9, 16, f, lg=10.0) + tuyau([V(16.9, -11.4, 38.7), V(16.95, -13.1, 40.4), V(15.9, -14.4, 44.5), V(15.35, -14.6, 48.9)], .78, 1.8, 16, f, lg=10.0)
    p = p + revolution([(-.05, 1.25), (.14, 1.25), (.16, .92), (.7, .86), (.7, .6)], 24, f).T(repere(V(9.05, 2.2, 28.6), norme((1, .16, 0)))) + aux(ecrou(.17), [polaire(1.07, 60 * i) for i in range(6)], .14).T(repere(V(9.05, 2.2, 28.6), norme((1, .16, 0))))
    return p


def colliers_prelevement():
    """Colliers en V a goupille rouge, joints a rotule, clapets."""
    h1 = C1 - D1 * 2.45; b1 = C1 + D1 * 2.2; t = C2 + np.array([0, -1.2, -.6])
    p = collier_v(h1 - D1 * .15, D1, .86, tete=(0, .3, -1)) + rotule(b1 + D1 * .85, D1, .86, 1.7) + revolution([(0, .90), (.45, .98), (.5, .90)], 24, "inox").T(repere(b1, D1))
    p = p + rotule(C2 + np.array([-.02, -.05, 2.35]), (0, .02, -1), .92, 1.35) + collier_v(C2 + np.array([.05, .17, -8.70]), (0, .02, -1), 1.30, .75, tete=(.35, 1, .15))
    p = p + collier_v(t + np.array([0, -1.55, 0]), (0, 1, 0), .82, tete=(.3, 0, 1)) + rotule(t + np.array([0, -2.75, 0]), (0, 1, 0), .82, 1.5, "acier_sombre")
    # clapets de la ligne basse
    a, b = V(16.4, -7.6, 36.0), V(16.9, -11.4, 38.7); d = norme(b - a); L = float(np.linalg.norm(b - a))
    p = p + revolution([(-.2, .74), (.1, .95), (.4, 1.10), (1.1, 1.26), (1.9, 1.32), (2.5, 1.10), (2.8, .86), (3.1, .98), (3.7, 1.12), (4.3, 1.02), (L + .2, .80)], 26, "inox", seuil=40).T(repere(a, d)) + collier_v(a + d * .15, d, .86, tete=(.7, .5, .4)) + collier_v(a + d * 2.85, d, .90, tete=(.7, .5, .4)) + collier_v(b, d, .82, tete=(.7, .5, .4))
    return p


def vannes_prelevement():
    """Vanne carree de regulation, vanne horizontale et son actionneur electrique."""
    f = "boitier_beige"; M = repere(C1, (1, 0, 0), D1)
    p = bloc(rect(3.55, 4.5, .18), -1.35, 1.05, .07, f, bas=.07).T(M) + revolution([(1.03, 1.66), (1.12, 1.66), (1.12, 1.5)], 32, "silicone_rouge").T(M) + revolution([(1.05, 1.52), (1.18, 1.52), (1.18, 1.22), (2.35, 1.16), (2.52, 1.02), (2.58, .8), (2.58, 0)], 32, f, seuil=30).T(M)
    p = p + aux(chc(.17), [(-1.5, -1.95), (1.5, -1.95), (-1.5, 1.95), (1.5, 1.95)], 1.05).T(M) + aux(ecrou(.19, tige_=.2), [(-1.5, -2.0), (-1.5, 2.0)], 0).T(repere(C1 - D1 * 1.8, -D1, (1, 0, 0)))
    for k in (-1.77, 1.75):
        p = p + revolution([(0, .92), (.35, .92), (.35, 1.02), (.62, 1.02), (.62, .88)], 24, "inox").T(repere(C1 + D1 * k, D1 * (1 if k > 0 else -1)))
    p = p + connecteur(.36, 1.0, "acier_usine", "gaine_noire", 14, .7).T(repere(C1 + D1 * 1.1 + np.array([1.0, 0, -1.6]), (.25, .15, -1))) + revolution([(0, 0), (0, .86), (2.5, .86), (2.6, .78), (2.6, 0)], 26, "or_anodise").T(repere(C1 + np.array([-.45, -1.05, -1.9]), (0, -.06, -1)))
    # vanne horizontale : corps, deux brides carrees, bossages
    Q = repere(C2, (0, .02, -1), (0, 1, 0)); g = "alu_coule"
    p = p + revolution([(-2.0, .95), (-1.9, 1.08), (-1.55, 1.10)], 26, "inox").T(Q) + revolution([(-1.5, 1.18), (-1.2, 1.32), (0, 1.36), (1.2, 1.32), (1.5, 1.22)], 26, g, seuil=50).T(Q)
    for z in (-1.55, 1.38):
        p = p + bloc(rect(3.05, 3.05, .45), z, z + .20, .03, g).T(Q) + aux(ecrou(.24, tige_=.1), [(x, y) for x in (-1.2, 1.2) for y in (-1.2, 1.2)], z + .20).T(Q)
    p = p + revolution([(.8, 1.02), (2.35, .95), (2.42, .88), (2.42, 0)], 24, g).T(repere(C2, (0, 1, 0))) + revolution([(.8, .98), (1.5, .92), (1.62, .84)], 24, g).T(repere(C2 + np.array([0, 0, -.6]), (0, -1, 0))) + six_pans(1.3, .22, fin="or_anodise").T(repere(C2 + np.array([0, 2.42, 0]), (0, 1, 0)))
    # console en tole, embase de l'actionneur, boitier
    o = C2 + np.array([0, 3.0, 0]); X = repere(o, (1, 0, 0), (0, 0, -1))                                                       # x local = arriere, y local = haut
    p = p + bloc(adouci([(-1.9, -.1), (1.9, -.1), (1.9, 2.35), (-1.9, 2.35)], [1.1, 1.1, .1, .1]), -1.0, .95, .05, f).T(X) + bloc(rect(4.7, 2.7, .12, .1, .1), 0, .10, .02, f).T(repere(o + np.array([0, 2.36, 0]), (0, 1, 0), (0, 0, -1)))
    c = adouci([(-3.3, 0), (2.7, 0), (2.7, 2.35), (-1.4, 2.35), (-3.3, 1.55)], [.12, .12, .28, .45, .28]); p = p + bloc(c, -1.45, 1.45, .10, f, bas=.10).T(X @ tra(0, 2.46, 0))
    p = p + revolution([(.94, 1.12), (1.02, 1.12), (1.02, .60), (1.32, .58), (1.36, .52), (1.36, 0)], 28, "acier_usine").T(X @ tra(.55, 1.05, 0)) + aux(bombee(.12, "or_anodise"), [polaire(.92, a) for a in (90, 210, 330)], 1.02).T(X @ tra(.55, 1.05, 0))
    p = p + aux(chc(.17), [(-2.9, .5), (-2.0, 1.3), (2.3, .4), (.9, .45)], 1.45).T(X @ tra(0, 2.46, 0)) + aux(chc(.17), [(-2.0, -.95), (2.1, -.95), (-2.0, 1.1), (2.1, 1.1)], .10).T(repere(o + np.array([0, 2.36, 0]), (0, 1, 0), (0, 0, -1)))
    for a in (-1.6, 1.6):                                                                                                       # pieds
        for b in (-.75, .7):
            p = p + tige(-2.3, .2, .20, 10, "alu_brut").T(repere(o + np.array([b, 0, -a]), (0, 1, 0)))
    # biellette : manivelle et tige verticale
    q = X @ np.array([.55, 1.05, 1.70, 1]); q = q[:3]; bas = C2 + np.array([1.05, 2.55, -.5])
    p = p + tige(-.35, .35, .24, 14, "acier_usine").T(repere(q, (1, 0, 0))) + tige(0, float(np.linalg.norm(bas - q)), .15, 10, "acier_usine").T(repere(q, bas - q)) + tige(-.2, .2, .23, 12, "acier_usine").T(repere(q, bas - q)) + boite((-.55, .75), (-.12, .12), (-.3, .3), "alu_coule", .05).T(repere(bas + np.array([-.3, 0, 0]), (0, 0, 1), (1, 0, 0)))
    p = p + revolution([(0, .66), (.1, .66), (.1, .5), (.35, .5)], 20, "acier_usine").T(X @ tra(1.6, 3.55, 1.45)) + connecteur(.50, 1.35, "acier_usine", "gaine_noire", 18, 1.1).T(repere((X @ np.array([1.7, 3.55, 1.7, 1]))[:3], (.62, -.1, -.78)))
    # tole support et tringle doree
    p = p + bloc(rect(4.6, 1.9, .1), 0, .08, .02, "primaire_vert").T(repere(C2 + np.array([-.45, 1.62, .2]), (0, 1, 0), (0, 0, -1))) + balaye([C2 + np.array([.3, -3.0, .3]), C2 + np.array([.2, -3.7, 6.4])], .11, 8, "or_anodise") + six_pans(.42, .55, fin="nickel").T(repere(C2 + np.array([.22, -3.55, 5.2]), (0, -.1, 1)))
    return p


def ferrures_vertes():
    """Ferrures en alliage leger, primaire vert, qui portent la ligne de prelevement et le bras inferieur."""
    f = "primaire_vert"; X = lambda x, y, s: repere(ps(x, y, s), (1, 0, 0), (0, 0, -1))
    p = bloc(adouci([(-2.0, -2.6), (1.6, -2.6), (3.0, -.8), (3.0, .6), (1.7, .9), (.9, 2.1), (-.6, 2.4), (-2.0, 1.6)], .35), 0, .16, .03, f).T(X(14.7, -1.9, 47.0)) + bloc(adouci([(-.9, -1.3), (.9, -1.3), (.9, 1.2), (-.4, 1.5), (-.9, .8)], .25), 0, .55, .05, f).T(X(14.45, -1.8, 50.0))
    p = p + bloc(rect(3.0, .16, .02, 0, -1.7), 0, 1.6, .02, f).T(X(14.7, -1.9, 47.0)) + aux(ecrou(.21, fin="primaire_vert"), [(1.8, -.4), (1.8, -1.4), (-.8, 1.4)], .16).T(X(14.7, -1.9, 47.0))
    p = p + bloc(adouci([(-1.2, -9.5), (.6, -9.5), (1.0, -1.0), (-.6, -1.0)], .2), 0, .12, .02, f).T(X(14.4, -1.9, 45.4))
    p = p + bloc(adouci([(-2.4, -3.4), (2.2, -3.4), (2.2, 2.0), (.4, 3.4), (-2.4, 3.4)], .4), 0, .14, .03, f, trous=[cercle(-.4, 1.2, .8, 20)[::-1]]).T(X(14.0, -7.2, 34.7)) + aux(rivet(.12), [(-2.0, y) for y in (-3, -1.5, 0, 1.5, 3)] + [(1.8, y) for y in (-3, -1.5, 0, 1.5)], .14).T(X(14.0, -7.2, 34.7))
    return p


# ================================================================== caisson isole
def _corps_caisson():
    """Matelas isolant du caisson ; son arete interieure basse est evidee en biais vers l'arriere : la patte arriere gauche de la jambe de train y passe, a 0,45 in."""
    Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]]); f = "treillis"; c = adouci([(13.3, -3.9), (22.3, -4.3), (21.2, -16.4), (12.9, -16.4)], [.8, .9, 1.0, .8])
    A = np.array(KT.PATTE_B["depart"], float); B = np.array(KT.PATTE_B["bout"], float); o = objet(bloc(c, 49.0, 64.9, .45, f, bas=.45).T(Q), "caisson"); S = []
    for s, e in ((56.0, 1.02), (60.0, 1.02), (64.4, 1.02), (64.95, 1.55), (66.2, 1.55)):                                       # evidement : suit l'axe de la patte, s'evase a la face arriere
        q = A + (B - A) * ((A_S - s) - A[2]) / (B[2] - A[2]); x, y = q[0] + e, q[1] + e; S.append([(u, v, A_S - s) for u, v in adouci([(x, -21.0), (x, y), (6.0, y), (6.0, -21.0)], [.02, .55, .02, .02], 15)])
    t = objet(loft(S, f, bouts=(True, True)), "evidement", souder=0); booleen(o, [t]); jette(t); nettoie(o, .4); return de_objet(o)


def caisson():
    """Caisson habille d'un matelas isolant en treillis inox, bas arriere gauche."""
    p = _corps_caisson()
    for x, y, r_ in ((14.9, -12.7, 1.30), (15.35, -14.6, .82)):                                                            # arrivees sur la face avant
        p = p + revolution([(-.05, r_ + .42), (.10, r_ + .42), (.12, r_ + .10), (.55, r_ + .06), (.55, r_ - .1)], 26, "inox").T(repere(ps(x, y, 49.0), (0, 0, 1))) + aux(chc(.14), [polaire(r_ + .27, 60 * i + 30) for i in range(6)], .10).T(repere(ps(x, y, 49.0), (0, 0, 1)))
    n_ = norme((12.1, -1.1, 0)); M = repere(ps(22.0, -8.4, 51.9), n_, (0, 0, -1))
    p = p + revolution([(-.4, 1.62), (.02, 1.62), (.05, 1.55), (.05, 1.18), (.95, 1.18), (.95, 1.04), (-.3, 1.04)], 32, "inox").T(M) + tige(-.35, -.25, 1.05, 24, "interieur_noir", 0).T(M)
    # lisieres agrafees, pattes d'accrochage et fil de retenue
    for x0, y0, x1, y1, s0, s1 in ((22.42, -4.9, 22.42, -4.9, 49.6, 64.4),):
        p = p + balaye(droite(ps(x0, y0, s0), ps(x1, y1, s1)), .13, 8, "treillis")
    p = p + balaye(coude([ps(13.9, -3.95, 48.96), ps(21.9, -4.28, 48.96), ps(20.9, -16.2, 48.96)], .9), .12, 8, "treillis")
    for s in (50.5, 57.0, 63.3):
        p = p + bloc(rect(.8, 1.1, .08), 0, .07, .02, "inox").T(repere(ps(18.0, -4.02, s), (.04, 1, 0), (0, 0, 1))) + bombee(.16, "inox").T(repere(ps(18.0, -3.95, s), (.04, 1, 0)))
    p = p + bloc(rect(.7, .9, .08), 0, .08, .02, "inox").T(repere(ps(21.6, -4.2, 49.5), (.1, 1, 0), (0, 0, 1)))
    return p + balaye(souple([ps(21.6, -4.05, 49.4), ps(20.4, -3.6, 47.5), ps(19.0, -4.4, 45.4), ps(18.4, -7.0, 44.0), ps(18.0, -10.0, 43.4)], .7), .045, 6, "inox")


# ================================================================== alternateur de secours, compresseur, demarreur
def _axe(c, s):
    return repere(ps(c[0], c[1], s), (0, 0, -1), (0, 1, 0))                                                               # z vers l'arriere, x vers le haut, y vers la gauche de l'avion


def alternateur_secours():
    M = _axe(AXE_ALT, 0) @ np.diag([.9, .9, 1, 1]); f = "alu_coule"
    p = revolution([(54.75, 0), (54.75, 1.55), (54.95, 1.72), (55.25, 1.78), (55.25, 2.15), (55.45, 2.25)], 32, "gaine_noire").T(M) + revolution([(55.40, 1.6), (55.40, 2.62), (55.55, 2.80), (55.85, 2.88), (56.7, 2.90), (56.75, 2.96), (57.75, 2.96), (57.78, 2.70)], 48, f, seuil=30).T(M)
    p = p + revolution([(57.76, 2.72), (59.42, 2.72)], 48, "noir_satin").T(M) + revolution([(59.40, 2.70), (59.42, 2.96), (60.7, 2.94), (61.05, 2.70), (61.25, 2.1), (61.3, 1.55), (61.85, 1.45), (61.85, .9)], 48, f, seuil=30).T(M)
    p = p + somme([boite((2.70, 2.75), (-.05, .05), (57.8, 59.4), "acier_sombre").T(M @ rot("Z", 30 * i + 8)) for i in range(12)])
    for i in range(10):                                                                                                       # ouies de ventilation avant et arriere
        p = p + bloc(rect(1.05, .42, .2, 2.05, 0), 55.30, 55.44, .02, "interieur_noir").T(M @ rot("Z", 36 * i)) + bloc(rect(.42, 1.2, .2, 2.87, 0), 60.0, 60.6, .02, "interieur_noir").T(M @ rot("Z", 36 * i + 18))
    for a in (62, 152, 242, 332):                                                                                             # tirants
        q = polaire(3.02, a); p = p + tige(55.9, 57.6, .30, 12, f).T(M @ tra(*q)) + tige(59.5, 60.6, .30, 12, f).T(M @ tra(*q)) + tige(57.5, 59.6, .12, 8, "visserie").T(M @ tra(*q)) + chc(.2).T(M @ tra(*q, 55.9) @ rot("X", 180)) + goupille((M @ np.array([*q, 55.72, 1]))[:3], (M[:3, :3] @ np.array([.6, .8, 0])), .35)
    # pattes de fixation et bras tendeur vert
    p = p + bloc(adouci([(2.2, -.8), (4.3, -.55), (4.3, .55), (2.2, .8)], .35), 60.0, 60.6, .05, f, trous=[cercle(3.75, 0, .22, 12)]).T(M @ rot("Z", 20)) + bloc(adouci([(2.2, -1.2), (4.0, -.6), (4.0, .6), (2.2, 1.2)], .4), 59.7, 60.7, .06, f).T(M @ rot("Z", 200))
    # poulie et bague
    p = p + revolution([(61.85, 0), (61.85, 1.0), (62.10, 1.0), (62.12, 1.52), (62.26, 1.56), (62.32, 1.40), (62.88, 1.40), (62.94, 1.56), (63.08, 1.52), (63.10, .75), (63.3, .72), (63.35, .4), (63.35, 0)], 32, "acier_sombre").T(M)
    # bornes avant : goujons, capuchons noirs, cosse
    for a, r, h in ((35, 1.55, .9), (78, 1.75, .8), (118, 1.62, .9)):
        q = polaire(r, a); N = M @ tra(*q, 55.0) @ rot("X", 180); p = p + tige(-.3, .55, .13, 8, "visserie").T(N) + ecrou(.24, tige_=0).T(N @ tra(0, 0, .02)) + revolution([(.25, .30), (.45, .42), (h, .40), (h + .25, .28), (h + .3, 0)], 14, "gaine_noire", seuil=60).T(N) + tuyau([(N @ np.array([0, 0, .55, 1]))[:3], (N @ np.array([0, 0, h + .55, 1]))[:3], (N @ np.array([.9, -.6, h + 1.1, 1]))[:3]], .20, .3, 10, "gaine_noire")
    q = polaire(2.35, 98); N = M @ tra(*q, 55.38) @ rot("X", 180); c = (N @ np.array([0, 0, .35, 1]))[:3]
    p = p + tige(0, .75, .12, 8, "visserie").T(N) + ecrou(.22, tige_=0, fin="rouge_vif").T(N @ tra(0, 0, .42)) + ecrou(.22, tige_=0).T(N) + balaye([c, c + np.array([.35, .9, .05])], [.16, .13], 8, "inox")
    p = p + balaye(coude([c + np.array([.35, .9, .05]), c + np.array([.5, 1.6, .1]), c + np.array([.1, 4.0, .3])], .6), .24, 10, "cable_blanc") + balaye(souple([c, c + np.array([.2, -.9, .15]), c + np.array([-.5, -2.2, .3]), c + np.array([-1.5, -4.0, .2]), c + np.array([-3.0, -5.6, -.6])], .5), .19, 10, "gaine_noire")
    return p


def compresseur_clim():
    """Compresseur de climatisation, son support dore et sa borne coiffee de rouge."""
    M = _axe(AXE_CLIM, 0); f = "alu_coule"
    p = revolution([(55.4, 0), (55.4, 1.7), (55.6, 1.95), (56.4, 2.02), (56.45, 2.25), (56.85, 2.28), (56.9, 2.05), (59.5, 2.05), (59.55, 2.32), (60.05, 2.32), (60.1, 2.05), (61.2, 1.85), (61.75, 1.55), (61.8, 1.0)], 40, f, seuil=30).T(M)
    for a in (10, 55, 100, 145, 190, 235, 280, 325):
        q = polaire(2.12, a); p = p + tige(56.0, 60.2, .24, 10, f).T(M @ tra(*q)) + chc(.19).T(M @ tra(*q, 60.2)) + (chc(.19).T(rot("X", 180)).T(tra(0, 0, 56.0))).T(M @ tra(*q))
    for s in (57.6, 58.4, 59.1):
        p = p + revolution([(s, 2.0), (s + .02, 2.16), (s + .16, 2.16), (s + .18, 2.0)], 40, f).T(M)
    # culasse avant et deux raccords
    for x, y in ((.9, -.75), (.9, .75)):
        p = p + bloc(rect(1.2, 1.1, .25, x + .9, y), 55.6, 56.6, .08, f).T(M) + revolution([(0, .62), (.5, .60), (.55, .5), (.9, .5)], 20, "alu_brut").T(repere((M @ np.array([2.3, y, 56.1, 1]))[:3], (0, 1, .15)))
    # embrayage et poulie
    p = p + revolution([(61.75, .8), (61.75, 2.30), (61.85, 2.42), (62.05, 2.42), (62.1, 2.26), (62.35, 2.26), (62.40, 2.42), (62.85, 2.42), (62.9, 2.26), (63.1, 2.26), (63.15, 2.42), (63.4, 2.42), (63.5, 2.32), (63.5, 1.95)], 48, "noir_brillant").T(M)
    p = p + revolution([(63.5, 1.98), (63.62, 1.9), (63.66, 1.5), (63.66, .55), (63.9, .5), (63.95, .3), (63.95, 0)], 36, "noir_satin").T(M) + aux(ecrou(.2, tige_=0), [polaire(1.25, 60 * i) for i in range(6)], 63.66).T(M) + aux(revolution([(63.60, .28), (63.75, .24), (63.78, 0)], 12, "noir_satin"), [polaire(1.6, 60 * i + 30) for i in range(6)]).T(M)
    # support dore a trois nervures
    g = "or_anodise"; o = ps(AXE_CLIM[0] + 2.7, AXE_CLIM[1] + .75, 58.0); X = repere(o, (0, 1, 0), (0, 0, -1))              # x local = arriere, y local = droite de l'avion
    p = p + bloc(adouci([(-2.4, -.7), (-1.2, -1.15), (2.2, -1.15), (2.2, .9), (-2.4, .55)], .28), 0, .16, .03, g).T(X)
    for x in (-1.0, .1, 1.2):
        p = p + bloc(adouci([(-1.45, -1.1), (.2, -1.1), (.65, .05), (-1.0, .05)], [.45, .3, .05, .05]), -.09, .09, .02, g).T(repere(o + np.array([.15, 0, -x]), (0, 0, -1), (1, 0, 0)))
    p = p + (tige(-1.35, 1.6, .17, 10, "visserie") + ecrou(.34, fin="or_anodise").T(tra(0, 0, 1.55)) + six_pans(.55, .25, fin="or_anodise").T(tra(0, 0, -1.55))).T(repere(o + np.array([.75, -.75, -.1]), (0, 0, -1)))
    for x, y in ((-1.9, .15), (1.75, .45)):
        p = p + (ecrou(.36, tige_=0) + tige(-2.0, 0, .34, 12, f)).T(X @ tra(x, y, .16))
    # borne isolee et connecteur vertical
    b = o + np.array([.15, .16, 2.75])
    p = p + bloc(rect(1.5, 1.0, .1), -.02, .10, .02, "or_anodise").T(repere(b, (0, 1, 0), (0, 0, 1))) + bloc(rect(1.1, .9, .06), .10, .26, .02, "jaune_vif").T(repere(b + np.array([0, 0, .2]), (0, 1, 0), (0, 0, 1)))
    p = p + (tige(.2, 1.6, .24, 12, "rouge_vif", .1) + revolution([(-.05, 0), (-.05, .40), (.35, .38), (.45, .25)], 14, "rouge_vif", seuil=50)).T(repere(b + np.array([0, .38, .55]), (-.25, .10, -1)))
    p = p + connecteur(.34, 1.3, "acier_usine", "gaine_noire", 16, .9).T(repere(b + np.array([0, -.05, .1]), (0, -1, 0))) + tube(-.42, -.28, .30, .37, 14, "nylon_bleu").T(repere(b, (0, 1, 0)))
    return p + balaye(souple([b + np.array([-.38, .55, -1.0]), b + np.array([-1.0, .95, -2.4]), b + np.array([-2.0, 1.25, -3.8]), b + np.array([-3.0, .7, -5.2]), b + np.array([-3.6, -.2, -5.6])], .5), .13, 8, "gaine_noire")


def bras_tendeur():
    """Bras vert entre le support du compresseur et l'alternateur de secours, et sa bielle de reglage."""
    a = V(AXE_CLIM[0] + 3.4, AXE_CLIM[1] + .15, 58.1); b = V(AXE_ALT[0] + 1.15, AXE_ALT[1] + 3.17, 60.3); f = "primaire_vert"
    m = (a + b) / 2 + np.array([1.15, .5, 0]); p = Piece()
    for u, v in ((a, m), (m, b)):
        d = v - u; L = float(np.linalg.norm(d)); p = p + bloc(rect(L + 1.1, 1.05, .5, L / 2, 0), -.24, .24, .06, f, bas=.06).T(repere(u, (0, .1, 1), d))
    for q in (a, b):
        p = p + (ecrou(.32) + revolution([(-.62, 0), (-.62, .32), (-.5, .36), (-.48, .3)], 6, "or_anodise")).T(repere(q + np.array([0, 0, .28]), (0, 0, 1)))
    return p


def demarreur_generateur():
    """Demarreur-generateur principal sur la semelle gauche du boitier d'accessoires, avec la poulie d'entrainement."""
    M = repere(pe(*AXE_DEM, 0), (0, 0, -1), (0, 1, 0)); s = .19
    p = revolution([(61.12, 2.5), (61.4, 2.5), (61.45, 2.05), (62.0, 2.0), (62.05, 2.55), (62.22 + s, 2.62), (62.28 + s, 2.42), (62.52 + s, 2.42), (62.58 + s, 2.62), (62.92 + s, 2.62), (62.98 + s, 2.42), (63.22 + s, 2.42), (63.28 + s, 2.62), (63.48, 2.55), (63.55, 2.1)], 48, "acier_sombre", seuil=30).T(M)
    p = p + collier_v((M @ np.array([0, 0, 63.95, 1]))[:3], (0, 0, -1), 2.55, .5, tete=(.2, 1, 0), fin="inox")
    p = p + revolution([(63.6, 2.0), (63.75, 2.62), (64.2, 2.72), (64.25, 2.95), (64.5, 3.02), (68.4, 3.02), (68.5, 2.94)], 48, "peinture_noire", seuil=25).T(M) + revolution([(68.48, 2.95), (68.6, 3.05), (69.3, 3.05), (69.4, 2.95), (69.45, 2.5), (69.9, 2.2), (70.35, 1.6), (70.45, 1.2), (70.45, 0)], 48, "alu_brut", seuil=30).T(M)
    for i in range(12):
        p = p + bloc(rect(.42, .60, .12), 3.0, 3.07, .01, "interieur_noir").T(repere((M @ np.array([0, 0, 68.95, 1]))[:3], (M[:3, :3] @ np.array([*polaire(1, 30 * i + 15), 0])), (0, 0, 1)))
    for i in range(8):
        p = p + chc(.17).T(M @ tra(*polaire(2.78, 45 * i + 10), 64.2) @ rot("X", 180)) + chc(.17).T(M @ tra(*polaire(2.7, 45 * i), 69.42))
    # bornier lateral
    N = repere((M @ np.array([0, 0, 66.6, 1]))[:3], (.80, .60, 0), (0, 0, -1)); p = p + bloc(rect(3.1, 2.0, .2), 2.6, 3.35, .06, "noir_satin").T(N)
    for i, x in enumerate((-1.1, -.37, .37, 1.1)):
        p = p + (tige(3.3, 4.05, .13, 8, "cuivre") + ecrou(.24, tige_=0).T(tra(0, 0, 3.38))).T(N @ tra(x, .35)) + balaye(coude([(N @ np.array([x, .35, 3.62, 1]))[:3], (N @ np.array([x, 1.1, 3.75, 1]))[:3], (N @ np.array([x + .2, 1.9, 2.6, 1]))[:3], (N @ np.array([x + 1.6, 2.6, .8, 1]))[:3]], .4), .17 if i % 3 else .22, 8, "gaine_noire")
    return p + bloc(rect(1.9, 1.2, .1), 3.0, 3.05, .015, "plaque_grise").T(repere((M @ np.array([0, 0, 66.4, 1]))[:3], (.98, -.2, 0), (0, 0, -1)))


def courroies():
    p = Piece()
    for c, r, s in ((AXE_CLIM, 2.28, 62.40), (AXE_ALT, 1.28, 63.10)):
        a = [(*AXE_DEM, 2.44), (*c, r)]; ext = enveloppe([(x, y, q + .17) for x, y, q in a], 48); inn = enveloppe([(x, y, q) for x, y, q in a], 48)
        s = 62.40 if c is AXE_CLIM else 62.60
        p = p + extrusion(ext, A_S - s - .13, A_S - s + .13, [inn], "gaine_noire")
    return p


# ================================================================== durites et harnais du compartiment
def _embase(q, d, r_, f="inox"):
    """Collerette vissee qui recoit une gaine, axe d."""
    M = repere(q, d); return revolution([(-.03, r_ + .52), (.10, r_ + .52), (.12, r_ + .08), (.62, r_ + .04), (.62, r_ - .10)], 28, f).T(M) + aux(chc(.15), [polaire(r_ + .33, 60 * i + 30) for i in range(6)], .10).T(M)


def durites():
    """Gaines anti-feu, gaines annelees, faisceaux tresses et leurs colliers, d'apres la video."""
    r_ = Piece(); n_ = Piece(); h = Piece(); f = "manchon_rouge"

    def dur(pts, r, fin=f, pas=.7):
        P = allege(souple(pts, pas), 6.0); return balaye(P, r, 14, fin, lg=10.5), P
    # grande gaine rouge : condenseur (droite), dessous du moteur, flanc gauche derriere le bras blanc, compresseur
    q, P = dur([V(-13.05, -9.3, 54.4), V(-11.95, -9.4, 53.9), V(-11.5, -9.9, 51.0), V(-11.5, -10.9, 46.0), V(-11.6, -11.7, 41.6), V(-11.2, -12.1, 37.6), V(-9.5, -12.0, 34.9), V(-6.4, -11.66, 33.66), V(0, -11.60, 33.62), V(6.4, -11.66, 33.66), V(9.7, -11.7, 34.8), V(11.9, -10.7, 36.7), V(13.1, -8.9, 38.3), V(13.6, -6.6, 39.2), V(12.7, -2.8, 40.5), V(11.5, .4, 41.9),
                V(11.35, 3.2, 44.2), V(11.25, 5.6, 47.0), V(11.2, 7.4, 49.8), V(10.8, 9.2, 53.0), V(10.2, 10.1, 55.2), V(9.6, 10.35, 56.2)], .80); r_ = r_ + q; L = longueur(P)[-1]
    r_ = r_ + manchon(P, L - 1.9, L - .6, .83, "jaune_vif", 16, .01) + manchon(P, L - 4.4, L - 3.6, .84, "inox_poli", 16, .01) + manchon(P, L - 8.4, L - 7.4, .92, "gaine_noire", 16, .06) + manchon(P, L - 21.4, L - 20.2, .92, "gaine_noire", 16, .06)
    a, t = au_long(P, L - 7.9); r_ = r_ + collier(a, t, .80, (.5, -.8, 0), "gaine_noire", l=.7, lp=.6, ep=.12); r_ = r_ + _embase(V(-13.15, -9.3, 54.4), (1, 0, 0), .80)
    for d in (12.0, 24.0, 33.0):
        a, t = au_long(P, d); n_ = n_ + ligature(a, t, .82, (0, 1, 0))
    for x in (-6.2, 6.2):                                                                                                  # colliers coussines : la gaine est tenue a l'arceau du bati
        i = int(np.argmin(np.linalg.norm(P - V(x, -11.66, 33.66), axis=1))); d = longueur(P)[i]; a, t = au_long(P, d + .01); n_ = n_ + collier(a, t, .80, (0, .62, -1), "gaine_noire", l=.7, lp=.62, ep=.12)
    # deux gaines du montant arriere : sortent de la cloison, coudent, passent derriere le noeud blanc puis descendent ; harnais noir entre les deux
    A = [V(12.0, 12.5, 70.9), V(12.2, 12.6, 68.6), V(12.9, 12.3, 66.6), V(14.3, 10.9, 65.95), V(15.35, 8.7, 66.0), V(15.7, 6.2, 66.0), V(16.4, 3.9, 66.0), V(18.2, .7, 66.05), V(19.7, -3.8, 66.1), V(19.9, -9.0, 66.5), V(19.2, -14.6, 67.5), V(17.6, -17.9, 69.3), V(17.0, -18.9, 70.9)]
    B = [V(14.9, 10.7, 70.9), V(14.95, 10.8, 69.4), V(15.3, 10.0, 68.0), V(15.7, 8.2, 67.55), V(15.9, 6.2, 67.55), V(16.6, 3.9, 67.55), V(18.4, .7, 67.6), V(19.9, -3.8, 67.65), V(20.1, -9.0, 68.0), V(19.4, -13.6, 69.0), V(18.0, -16.0, 70.2), V(17.4, -16.6, 70.9)]
    q, P = dur(A, .74); r_ = r_ + q; q, P2 = dur(B, .70); r_ = r_ + q; r_ = r_ + manchon(P2, .1, 3.4, .80, "gaine_noire", 16, .05)
    for d in (3.2, 5.6):
        a, t = au_long(P, d); n_ = n_ + ligature(a, t, .76, (.4, 1, 0))
    h = h + balaye(allege(souple([V(14.6, 5.4, 70.9), V(14.9, 5.2, 69.6), V(16.6, 4.2, 69.1), V(18.6, 1.7, 68.9), V(20.05, -1.0, 67.7), V(20.78, -3.9, 66.87), V(20.98, -9.0, 67.2), V(20.2, -14.4, 68.4), V(18.7, -17.4, 70.0), V(18.6, -17.9, 70.9)], .7), 6), .40, 10, "gaine_noire")
    for d, w, fin in ((14.2, .16, "nylon_bleu"), (20.4, .55, "gaine_noire")):
        a, t = au_long(P, d); b, _ = au_long(P2, d - 3.2); a = (a + b) / 2 + np.array([.12, 0, 0]); k = [(0, .80, .80), (0, -.80, .76), (.56, 0, .48)]; c = lambda e: enveloppe([(x, y, q + e) for x, y, q in k], 14)
        M = repere(a, t, (1, 0, 0)); n_ = n_ + extrusion(c(.06), -w, w, [c(0)], fin).T(M)
        if fin == "gaine_noire":
            n_ = n_ + extrusion(c(.10), -.2, .2, [c(.05)], "inox").T(M)
    # cables de puissance du demarreur, sous gaine
    q, P = dur([V(9.4, 13.4, 70.9), V(9.5, 13.4, 68.9), V(9.1, 12.6, 67.1), V(8.4, 10.4, 66.4), V(8.1, 7.6, 66.4), V(8.3, 5.4, 66.5), V(7.7, 3.7, 66.6)], .56); r_ = r_ + q
    for d in (2.4, 6.6):
        a, t = au_long(P, d); n_ = n_ + ligature(a, t, .58, (.4, 1, 0))
    # durites roses du circuit de climatisation, sur le dessus, sous la poutre
    for pts in ([V(6.25, 13.0, 56.0), V(5.9, 13.55, 56.1), V(3.6, 13.55, 57.2), V(.4, 13.6, 59.0), V(-2.9, 13.4, 61.0), V(-3.8, 13.0, 64.0), V(-3.9, 12.7, 70.9)], [V(7.75, 13.0, 56.0), V(7.6, 13.6, 56.8), V(6.0, 13.7, 58.8), V(3.6, 13.6, 60.8), V(2.4, 13.5, 63.6), V(2.3, 13.3, 70.9)]):
        q, P = dur(pts, .60, "manchon_rose"); r_ = r_ + q
        for d in (1.6, 4.2, 7.5, 11.5):
            a, t = au_long(P, d); r_ = r_ + tube(-.22, .22, .58, .645, 16, "cable_blanc" if d > 2 else "inox", .01).T(repere(a, t))
    # carburant : cloison vers rechauffeur, et huile vers le radiateur
    q, _ = dur([V(-6.2, -8.6, 70.9), V(-6.0, -8.6, 66.5), V(-4.4, -7.9, 63.8), V(-4.0, -7.75, 62.4)], .46); r_ = r_ + q
    (u1, _), (u2, _) = raccords_radiateur()                                                                                  # les deux tuyaux d'huile passent au-dessus des pattes de la jambe de train
    q, P1 = dur([np.array(pe(4.58, -8.8, 64.25)), V(4.45, -10.5, 63.9), V(5.3, -12.2, 62.6), V(7.4, -13.3, 60.6), V(9.7, -14.0, 58.0), V(11.2, -15.3, 55.6), V(12.35, -16.95, 53.7), u1], .52); r_ = r_ + q
    q, P2_ = dur([V(-.6, -8.6, 59.6), V(.6, -10.0, 60.8), V(2.1, -11.4, 60.4), V(3.8, -12.4, 59.6), V(6.6, -13.4, 57.7), V(9.2, -14.1, 55.6), V(11.1, -15.3, 53.5), V(12.35, -16.95, 52.0), u2], .52); r_ = r_ + q
    for X_ in (6.4, 9.6):                                                                                                   # colliers doubles entre les deux tuyaux
        (a, t1), (b, t2) = (au_long(X, float(np.interp(X_, np.maximum.accumulate(X[:, 0]), longueur(X)))) for X in (P1, P2_)); e_ = float(np.linalg.norm(b - a)) / 2 - .58
        n_ = n_ + collier(a, t1, .52, b - a, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + collier(b, t2, .52, a - b, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + ecrou(.19, tige_=.12).T(repere((a + b) / 2, np.cross(t1, b - a)))
    # gaine annelee noire : air de refroidissement de l'alternateur, pris au flanc du capot avant ; elle passe derriere les vannes
    K_ = [V(16.0, -4.7, 26.3), V(14.2, -4.45, 27.2), V(13.5, -3.0, 30.4), V(13.5, -1.7, 32.9), V(14.55, -1.0, 35.7), V(14.0, .4, 38.3), V(13.6, 1.0, 41.6), V(13.35, 1.7, 46.0), V(13.1, 2.3, 50.4), V(13.05, 2.6, 52.6), V(12.5, 2.75, 54.2), V(12.05, 2.75, 55.0)]
    g = annelee(K_, 1.42, .42, .13, 18, "tuyau_annele", .6) + _embase(V(16.35, -4.75, 26.2), (-.93, .1, -.35), 1.42, "alu_brut") + tube(-.7, .5, 1.30, 1.50, 22, "gaine_noire").T(repere(V(12.05, 2.73, 54.3), (-.2, .05, -1)))
    # gaine annelee basse : ventilation du caisson
    g = g + annelee([V(16.55, -13.05, 27.35), V(15.2, -13.45, 29.2), V(14.0, -13.85, 33.0), V(13.6, -14.0, 38.0), V(13.6, -13.9, 43.0), V(14.2, -13.2, 46.6), V(14.9, -12.7, 48.95)], 1.10, .42, .12, 16, "tuyau_annele", .6) + _embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), 1.10, "alu_brut")
    # faisceaux tresses verts le long du bras superieur
    T = _struts(1)["haut"]; H = droite(*T, pas=1); u = lambda d, dx, dy: au_long(H, d)[0] + np.array([dx, dy, 0]); C = C2 + np.array([1.45, 6.6, -1.9]) + np.array([1.35, -.25, -1.85])
    h = h + balaye(allege(souple([C, C + np.array([.6, -.1, -1.3]), V(18.6, 5.3, 49.2), V(16.6, 7.5, 51.4), u(19.6, .55, 1.12), u(24.0, -.1, 1.25), u(27.0, -.6, 1.5), V(14.5, 9.0, 64.0), V(13.1, 9.0, 66.0), V(12.9, 8.9, 70.9)], .6), 6), .27, 10, "gaine_verte")
    h = h + balaye(allege(souple([u(4.6, .2, 1.1), u(8.0, -.3, 1.25), u(12.0, -.5, 1.25), u(17.0, -.45, 1.22), u(23.0, -.55, 1.2), u(26.4, -1.1, 1.3), V(13.6, 8.6, 64.2), V(12.0, 8.6, 66.0), V(11.8, 8.6, 70.9)], .7), 6), .30, 10, "gaine_verte")
    h = h + balaye(allege(souple([u(14.0, .3, 1.1), u(14.6, 1.08, .35), V(15.2, 5.2, 50.3), V(15.05, 2.0, 50.6), V(14.4, .15, 50.8), V(12.9, -.3, 51.2), V(12.5, -3.6, 52.0), V(12.3, -7.2, 55.0), V(12.25, -8.0, 60.0), V(12.3, -8.0, 70.9)], .6), 6), .25, 10, "gaine_verte")
    B = V(AXE_CLIM[0] + 2.85, AXE_CLIM[1] + .86 - 2.15, 55.2); h = h + balaye(allege(souple([B, B + np.array([.1, -.9, 0]), B + np.array([1.2, -1.1, -.4]), u(19.6, -.75, .75)], .5), 6), .15, 8, "gaine_verte")
    # cable de la vanne carree : il file sous le boitier de l'actionneur jusqu'au bras blanc
    q = C1 + D1 * 1.1 + np.array([1.0, 0, -1.6]) + norme((.25, .15, -1)) * 1.6; h = h + balaye(allege(souple([q, q + np.array([.1, -.15, -.25]), V(16.3, 2.15, 39.9), V(15.0, 1.98, 39.95), V(13.9, 3.2, 40.4), V(12.75, 5.6, 41.4), V(12.75, 7.2, 42.0), u(7.7, .55, .86)], .4), 6), .12, 8, "gaine_noire")
    return r_, g, h, n_


def faisceaux_cloison():
    """Deux gros faisceaux entre les connecteurs arriere du moteur et la cloison pare-feu, vers le calculateur."""
    c, q = Piece(), Piece(); n_ = Piece()
    for th, R0, e, x, y in ((238.2, 12.45, 58.8, -7.6, -11.2), (231.2, 12.8, 57.8, -9.8, -10.6)):
        a = np.array(pol(R0, th, e)) + np.array([0, 0, -3.0]); S = allege(souple([a, a + np.array([-.1, -.1, -1.4]), V(x + .2, y, 65.5), V(x, y, 69.4)], .6), 5.5); c = c + balaye(S, .33, 12, "cable_blanc")
        for f in (.22, .62):
            b, t = au_long(S, f * longueur(S)[-1]); n_ = n_ + collier(b, t, .33, (0, -1, 0), l=.42, lp=.42)
        q = q + connecteur(.62, 1.5, "acier_usine", "gaine_noire", 20, .7).T(repere(V(x, y, 71.0), (0, 0, 1)))
    return c + n_ + q


def boitiers_divers():
    """Boitier electronique dore, petit miroir de lecture du niveau d'huile, porte-fusible."""
    p = bloc(rect(4.6, 3.0, .12), 0, 2.4, .06, "or_anodise").T(repere(ps(-.6, 11.2, 64.4), (0, 1, .10), (0, 0, -1))) + aux(chc(.15), [(-1.9, -1.2), (1.9, -1.2), (-1.9, 1.2), (1.9, 1.2)], 2.4).T(repere(ps(-.6, 11.2, 64.4), (0, 1, .10), (0, 0, -1)))
    p = p + somme([boite((x - .22, x + .22), (11.25, 11.45), (A_S - 70.95, A_S - 66.4), "primaire_vert", .04) for x in (-1.6, .4)])
    M = repere(ps(4.6, 12.2, 65.0), (.75, -.25, .6), (0, 1, 0)); c = adouci([(-1.55, -.95), (1.0, -.95), (2.0, -.5), (2.0, .5), (1.0, .95), (-1.55, .95)], .35)
    p = p + bloc(c, 0, .10, .02, "primaire_vert").T(M) + bloc(rect(1.75, 1.25, .2, -.45, 0), .09, .13, .01, "acier_poli").T(M) + aux(rivet(.09), [(1.5, -.25), (1.5, .25)], .10).T(M)
    return p + bloc(rect(.9, 2.4, .1), -.02, .10, .02, "primaire_vert").T(repere(ps(4.4, 14.4, 65.2), (.75, -.25, .6), (1, 0, 0)))


# ================================================================== radiateur d'huile, climatisation
# Radiateur d'huile, a gauche hors du puits du train : faisceau parallele au flanc, sous le caisson isole et a l'exterieur de la patte arriere de la jambe.
RAD = dict(c=(16.7, -19.23), s=56.6, incline=22.0, l=10.4, h=4.4, e=2.9)


def _repere_radiateur():
    """x vers l'arriere, y vers le haut du faisceau, z vers l'exterieur ; origine au centre du faisceau."""
    b = math.radians(RAD["incline"]); return repere(V(*RAD["c"], RAD["s"]), (math.cos(b), -math.sin(b), 0), (0, 0, -1))


def raccords_radiateur():
    """Les deux raccords d'huile du bloc thermostatique, du cote interieur : (point, direction)."""
    M = _repere_radiateur(); P = lambda x, z: (M @ np.array([x, .20, z, 1.0]))[:3]; return [(P(x, -3.30), norme(P(x, -3.5) - P(x, -3.3))) for x in (-3.28, -4.72)]


def radiateur_huile():
    """Radiateur d'huile, son bloc thermostatique, sa boite a air alimentee par l'entree NACA gauche et ses deux bras de reprise vers la cloison (emplacement gauche selon le PIM, position estimee)."""
    from pieces_capot import NACA, pt, abscisse
    f = "gris_radiateur"; M = _repere_radiateur(); l, h, e = RAD["l"], RAD["h"], RAD["e"]; W = lambda x, y, z: (M @ np.array([x, y, z, 1.0]))[:3]
    p = bloc(rect(l, h, .10), -e / 2, e / 2, .06, f, bas=.06).T(M)
    for i in range(10):
        y = -1.90 + i * .42; p = p + boite((-l / 2 + 1.1, l / 2 - 1.1), (y - .07, y + .07), (-e / 2 - .13, -e / 2 + .02), f).T(M)
    for i in range(24):                                                                                                     # ailettes entre les tubes, face visible
        x = -l / 2 + 1.25 + i * (l - 2.5) / 23; p = p + boite((x - .015, x + .015), (-1.95, 1.95), (-e / 2 - .07, -e / 2 + .02), f).T(M)
    for x in (-l / 2 + .45, l / 2 - .45):                                                                                   # boites a huile
        p = p + bloc(rect(1.10, h + .40, .28, x, 0), -e / 2 - .16, e / 2 - .02, .14, "alu_brut", bas=.14).T(M)
    for y in (-h / 2 - .08, h / 2 + .08):                                                                                   # joues
        p = p + boite((-l / 2 + .9, l / 2 - .9), (y - .07, y + .07), (-e / 2 - .10, e / 2 - .05), "alu_brut", .02).T(M)
    # bloc thermostatique, bouchons et raccords
    B = repere(W(-4.0, .20, -e / 2 - .10), W(0, 0, -1) - W(0, 0, 0), (0, 0, -1)); p = p + bloc(rect(2.9, 1.55, .28), 0, 1.28, .10, "alu_brut").T(B)
    p = p + (six_pans(1.05, .30, fin="nickel") + revolution([(.30, .36), (.62, .36), (.66, .30), (.66, 0)], 18, "nickel")).T(repere(W(-5.42, .20, -e / 2 - .74), (0, 0, 1)))
    for q, d in raccords_radiateur():
        p = p + (six_pans(1.05, .34, fin="nickel") + tige(-.6, .1, .5, 14, "alu_brut")).T(repere(q - d * .36, d))
    p = p + aux(chc(.15), [(x, y) for x in (-1.22, 1.22) for y in (-.56, .56)], 1.28).T(B)
    # boite a air : de la bouche NACA a toute la face exterieure du faisceau ; elle se resserre vers l'arriere
    s0 = NACA[0] + NACA[2]; l0 = abscisse(s0, y=NACA[1]); G = []

    def anneau(P, r=.22, m=6):
        """Rectangle a coins arrondis passant par quatre points (interieur bas, exterieur bas, exterieur haut, interieur haut)."""
        P = [np.asarray(q, float) for q in P]; R = []
        for i in range(4):
            a, b, c = P[i - 1], P[i], P[(i + 1) % 4]; ra = min(r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b)); u, v = b + norme(a - b) * ra, b + norme(c - b) * ra
            R += [(1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * v for t in np.linspace(0, 1, m)]
        return R

    def bouche(s, k=0.0):
        g = NACA[3] / 2 + k; q = lambda m_, d: np.array(pt(s, l0 + m_, 1, d)); return [q(g, 1.27 + k), q(g, .22), q(-g, .22), q(-g, 1.27 + k)]
    z0 = e / 2 - .06; face = lambda x, dh, db: [W(x, -h / 2 + .04, z0), W(x, -h / 2 + .04, e / 2 + db), W(x, h / 2 - .04, e / 2 + dh), W(x, h / 2 - .04, z0)]
    a = bouche(s0 + .16); b = face(-l / 2 + 1.02, 1.62, .26); m_ = [u + (v - u) * .45 for u, v in zip(a, b)]; G = [anneau(a), anneau(bouche(s0 + .75)), anneau(m_), anneau(b, .16), anneau(face(-1.4, 1.30, .26), .16), anneau(face(1.8, .90, .24), .16), anneau(face(l / 2 - 1.02, .48, .22), .16)]
    p = p + loft(G, "composite_noir", bouts=(True, True)) + loft([anneau(bouche(s0 + s, k)) for s, k in ((.30, .02), (.32, .09), (.42, .12), (.52, .09), (.62, .12), (.70, .09), (.72, .02))], "caoutchouc_noir")
    p = p + aux(rivet(.08), [(x, -h / 2 + .20) for x in np.linspace(-3.6, 3.7, 9)], 0).T(M @ tra(0, 0, e / 2 + .24) @ rot("Y", .4))
    # bras de reprise vers la cloison, embouts boulonnes
    for y, z, xf, yf in ((1.75, -1.15, 14.9, -17.0), (-1.75, -1.15, 14.55, -21.2)):
        a, b = W(l / 2 + .10, y, z), V(xf, yf, 70.92); d = norme(b - a); f_ = "primaire_vert"
        p = p + balaye(droite(a - d * .1, b), .26, 12, f_) + revolution([(-.05, .27), (-.05, .40), (.70, .40), (.78, .27)], 14, f_).T(repere(a, d)) + bloc(rect(1.5, 1.5, .25), 0, .10, .03, f_).T(repere(b + np.array([0, 0, .02]), (0, 0, 1))) + revolution([(.08, .44), (.62, .38), (.70, .27)], 16, f_).T(repere(b, -d))
        p = p + aux(ecrou(.17), [(sx * .53, sy * .53) for sx in (-1, 1) for sy in (-1, 1)], .10).T(repere(b + np.array([0, 0, .02]), (0, 0, 1)))
    return p


def grille_condenseur():
    """Pavillon et grille devant le condenseur : l'air vient du compartiment (aucune entree NACA a droite sur les photos)."""
    c = adouci([(-20.6, -17.6), (-13.2, -17.6), (-13.2, -7.4), (-21.6, -7.4)], .3); f = "composite_noir"; p = Piece()
    p = p + loft([[(x, y, A_S - s) for x, y in rentre(c, -k)] for s, k in ((53.04, .10), (52.70, .12), (52.42, .24), (52.24, .46), (52.18, .50), (52.16, .44), (52.34, .20), (52.62, .03), (52.98, -.04))], f)
    for y in np.arange(-17.2, -7.5, .48):
        x0 = -20.6 - (y + 17.6) / 10.2; p = p + tige(x0 - .02, -13.18, .035, 6, "inox").T(repere(ps(0, y, 52.66), (1, 0, 0)))
    for x in (-19.4, -17.2, -15.0):
        p = p + tige(-17.62, -7.38, .045, 6, "inox").T(repere(ps(x, 0, 52.73), (0, 1, 0)))
    return p + aux(chc(.12), [(x, y) for x, y in ((-20.3, -17.95), (-17.0, -17.95), (-13.6, -17.95), (-12.85, -14.2), (-12.85, -10.8), (-13.6, -7.05), (-17.2, -7.05), (-21.0, -7.05))], 0).T(repere(ps(0, 0, 52.30), (0, 0, 1), (1, 0, 0)))


def climatisation_droite():
    """Condenseur de climatisation, sa grille et sa soufflante (implantation estimee)."""
    Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S - 1.0], [0, 0, 0, 1.0]]) @ tra(0, -2.0, 0); f = "gris_radiateur"
    p = bloc(adouci([(-20.6, -15.6), (-13.2, -15.6), (-13.2, -5.4), (-21.6, -5.4)], .3), 52.0, 54.6, .08, f, bas=.08).T(Q)
    for i in range(20):
        y = -15.1 + i * .49; p = p + boite((-20.4, -13.6), (y - .06, y + .06), (51.86, 52.02), f).T(Q)
    p = p + bloc(adouci([(-20.9, -15.9), (-12.9, -15.9), (-12.9, -5.1), (-21.9, -5.1)], .3), 54.6, 56.2, .12, "composite_noir").T(Q)
    M = Q @ tra(-17.2, -10.5, 56.2); p = p + revolution([(-.2, 3.9), (.4, 3.75), (2.8, 3.75), (2.9, 3.65), (2.9, 3.35), (.6, 3.35)], 44, "noir_satin").T(M) + revolution([(.4, 0), (.4, 1.3), (3.2, 1.25), (3.4, 1.1), (3.4, 0)], 28, "alu_brut").T(M)
    for i in range(7):
        p = p + bloc(rect(2.2, .16, .05, 2.3, 0), 1.2, 2.3, .02, "gaine_noire").T(M @ rot("Z", 360 / 7 * i))
    for i in range(3):
        p = p + boite((1.1, 3.5), (-.12, .12), (2.7, 2.9), "noir_satin").T(M @ rot("Z", 120 * i + 20))
    p = p + grille_condenseur()
    for x, y in ((-14.0, -16.6), (-19.6, -16.6)):
        p = p + boite((x - .3, x + .3), (y - .1, y + .1), (57.0, 70.95), "primaire_vert", .05).T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]]))
    p = p + tuyau([ps(-20.0, -7.2, 54.4), ps(-20.0, -4.6, 54.4), ps(-18.0, -1.0, 60.0), ps(-14.5, 4.4, 66.0), ps(-13.5, 6.0, 70.9)], .32, 1.6, 12, "alu_brut", lg=10.0) + tuyau([ps(-14.4, -7.2, 54.4), ps(-14.4, -3.6, 54.6), ps(-14.0, 1.4, 60.0), ps(-10.5, 6.4, 66.0), ps(-9.6, 7.2, 70.9)], .42, 1.6, 12, "alu_brut", lg=10.0)
    return p + _embase(ps(-20.0, -7.15, 54.4), (0, 1, 0), .32) + _embase(ps(-14.4, -7.15, 54.4), (0, 1, 0), .42)


# ================================================================== conduit d'admission et separateur inertiel
def _rect_sup(cx, cy, a, b, s, n=60, ex=.42, sourire=0.0):
    """Contour superelliptique ; sourire : creux du milieu, comme la bouche de la prise d'air."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); x = cx + a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** ex
    return np.stack([x, cy + b * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** ex - sourire * np.maximum(0, 1 - (x / 9.5) ** 2), np.full(n, A_S - s)], 1)


def _regulier(P, n=60):
    """Reechantillonne un contour ferme par quarts (droite, haut, gauche, bas), pour que les coupes se correspondent point a point."""
    P = np.asarray(P, float); i = int(np.argmax(P[:, 0])); P = np.roll(P, -i, 0); Q = np.vstack([P, P[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; g = int(np.argmin(Q[:, 0])); z = lambda a, b: float(np.interp(0, *(np.array(t)[np.argsort(Q[a:b, 0], kind="stable")] for t in (Q[a:b, 0], L[a:b]))))
    c = [0.0, z(0, g + 1), L[g], z(g, len(Q)), L[-1]]; u = np.concatenate([np.linspace(c[k], c[k + 1], n // 4, endpoint=False) for k in range(4)]); return np.stack([np.interp(u, L, Q[:, k]) for k in (0, 1)], 1)


def _coupe_prise(p, s, d=0.0, n=60):
    return np.c_[_regulier(K.contour_prise(p, 720, d), n), np.full(n, A_S - s)]


# Conduit derriere la couronne : station, hauteur du centre, demi-largeur, demi-hauteur ; paroi interieure, d'apres l'ecorche du PIM. Au-dela de s = 23, _forme_conduit().
CONDUIT = [(16.0, -17.35, 8.6, 3.05), (23.0, -17.55, 8.0, 3.55)]
S_BAC = (42.35, 52.62)                             # bac inferieur du plenum : bord avant du toit coupe, paroi arriere
Q_PLAN = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])      # contour (x, s) -> repere commun, extrusion suivant y
Q_COUPE = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]])     # contour (x, y) -> repere commun, extrusion suivant s


def plancher(s):
    """Plancher interieur du conduit. Il remonte devant le puits du train avant : pour a < -44, rien sous y = -15,2 (tete de jambe, came et leviers de direction) ; sous le plenum il gagne encore 0,4 in, car les galets de direction montent a y -15,03 vers a -53 au braquage de 28 deg."""
    if s > 43.2:
        return -15.03 + .41 * min(1, (s - 43.2) / 5.0)
    s0, y0, p, l1, y3, l2 = 30.0, -21.13, .80, 2.6, -15.03, 3.6; s1, y1, y2 = s0 + l1, y0 + p * l1 / 2, y3 - p * l2 / 2; s2 = s1 + (y2 - y1) / p; s3 = s2 + l2
    return y0 if s <= s0 else y0 + p * (s - s0) ** 2 / (2 * l1) if s < s1 else y1 + p * (s - s1) if s <= s2 else y3 - p * (s3 - s) ** 2 / (2 * l2) if s < s3 else y3


def _doux(s, S, Y):
    """Interpolation cubique monotone (Fritsch et Carlson) : passe par les memes points que la ligne brisee, sans aretes."""
    S, Y = np.asarray(S, float), np.asarray(Y, float)
    if s <= S[0] or s >= S[-1]:
        return float(Y[0] if s <= S[0] else Y[-1])
    h = np.diff(S); m = np.diff(Y) / h; d = np.zeros(len(S)); q = m[:-1] * m[1:] > 0; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    d[1:-1][q] = ((w1 + w2)[q]) / (w1[q] / m[:-1][q] + w2[q] / m[1:][q]); d[0], d[-1] = m[0], m[-1]
    i = int(np.searchsorted(S, s) - 1); t = (s - S[i]) / h[i]; return float(Y[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * d[i] * t * (1 - t) ** 2 + Y[i + 1] * t * t * (3 - 2 * t) + h[i] * d[i + 1] * t * t * (t - 1))


def _forme_conduit(s):
    """Demi-largeur, plancher, rayon du toit autour de l'axe du moteur, hauteur minimale du toit sous l'axe, rayons des coins bas et haut."""
    f = lambda S, Y: _doux(s, S, Y)                                                                          # toit : a plat devant l'arceau (la gaine rouge passe dessus), puis en selle sous l'arceau du bati et sous le cone du plenum
    T = [28.0, 31.0, 32.6, 34.5, 35.1, 35.66, 36.15, 36.6, 37.5, 38.6, 40.0, 42.4]
    return f([28, 32, 35.66, 38.6, 40], [7.78, 7.64, 7.62, 7.45, 7.30]), plancher(s), f(T, [13.76, 13.40, 12.74, 12.72, 13.10, 13.12, 12.95, 12.40, 11.40, 10.74, 10.56, 10.58]), f(T, [13.76, 13.40, 12.74, 12.72, 12.10, 10.95, 10.50, 10.0, 9.30, 8.64, 8.42, 8.42]), f([28, 32, 37, 40], [1.7, 1.1, .9, .75]), f([28, 32.6, 38], [1.5, .8, .5])


def toit(x, s, d=0.0):
    _, _, R, m, _, _ = _forme_conduit(s); a, b = math.sqrt(max((R - d) ** 2 - x * x, 0)), m - d; return -(a + b + math.hypot(a - b, .30)) / 2      # plus grand des deux, pli arrondi


def _anneau_conduit(s, d=0.0):
    """Coupe du conduit en 64 points appaires d'une station a l'autre : 4 quarts (milieu du flanc, coin, milieu du toit ou du plancher)."""
    w, yb, R, m, rb, rt = _forme_conduit(s); w, yb, rb, rt = w + d, yb - d, rb + d, rt + d; ym = (yb + toit(w, s, d)) / 2
    bez = lambda a, b, c: [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (0, .22, .5, .78, 1)]
    h = toit(w, s, d); q1 = [(w, ym + (h - rt - ym) * k) for k in (0, .4, .8)] + bez((w, h - rt), (w, h), (w - rt, toit(w - rt, s, d))) + [((w - rt) * k, toit((w - rt) * k, s, d)) for k in (.90, .78, .64, .50, .36, .23, .11, 0)]
    q4 = [((w - rb) * k, yb) for k in (0, .11, .23, .36, .50, .64, .78, .90)] + bez((w - rb, yb), (w, yb), (w, yb + rb)) + [(w, ym + (yb + rb - ym) * k) for k in (.8, .4)]
    haut = q1 + [(-x, y) for x, y in q1[:-1][::-1]]; bas = [(-x, y) for x, y in q4[::-1]][:-1] + q4
    return np.array(haut + bas)


def _comme(P, Z):
    """Reechantillonne le contour dense P aux memes fractions de quart que l'anneau Z (64 points)."""
    P = np.asarray(P, float); P = np.roll(P, -int(np.argmax(P[:, 0])), 0); X = np.vstack([P, P[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; g = int(np.argmin(X[:, 0]))
    z = lambda a, b: float(np.interp(0, *(np.array(t)[np.argsort(X[a:b, 0], kind="stable")] for t in (X[a:b, 0], L[a:b])))); c = [0.0, z(0, g + 1), L[g], z(g, len(X)), L[-1]]; n = len(Z) // 4; W = np.vstack([Z, Z[:1]]); u = []
    for k in range(4):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W[k * n:(k + 1) * n + 1], axis=0), axis=1))]; u.append(c[k] + (c[k + 1] - c[k]) * l[:-1] / l[-1])
    u = np.concatenate(u); return np.stack([np.interp(u, L, X[:, k]) for k in (0, 1)], 1)


S_CONDUIT = (28.0, 29.9, 30.8, 31.65, 32.15, 32.6, 33.5, 34.5, 34.8, 35.1, 35.66, 35.9, 36.15, 36.38, 36.6, 36.85, 37.1, 37.45, 37.8, 38.2, 38.6, 39.3, 40.0, 40.7, 42.4, 43.2, 48.2)


def gaine_conduit(d, fin, s0, s1):
    """Volume du conduit, paroi interieure grossie de d, de la couronne (s0) au fond du bac du plenum (s1)."""
    Z = _anneau_conduit(28.0, d); x = _comme(_rect_sup(0, CONDUIT[0][1], CONDUIT[0][2] + d, CONDUIT[0][3] + d, 16.0, 720)[:, :2], Z); y = _comme(K.contour_prise(K.COL, 720, .10 + d), Z); n = len(Z)
    S = [np.c_[y, np.full(n, A_S - s0)]] + [np.c_[y + (x - y) * t, np.full(n, A_S - s)] for s, t in ((11.2, .12), (13.0, .5), (14.6, .86))]
    S += [np.c_[_comme(_rect_sup(0, y_, a + d, b + d, s, 720)[:, :2], Z), np.full(n, A_S - s)] for s, y_, a, b in CONDUIT] + [np.c_[_anneau_conduit(s, d), np.full(n, A_S - s)] for s in S_CONDUIT + (s1,)]; return loft(S, fin, bouts=(True, True))


def section_conduit(s):
    P = _anneau_conduit(s); x, y = P[:, 0], P[:, 1]; return abs(float(x @ np.roll(y, -1) - y @ np.roll(x, -1))) / 2


def _rampe(t=0.0, h=0.0):
    """Repere pose sur la partie plane du plancher montant : x en travers, y le long de la montee, z vers l'interieur du conduit ; t : le long de la montee depuis le milieu."""
    s = 34.86; u = norme((0, .80, -1.0)); n = norme((0, 1.0, .80)); return repere(np.array(ps(0, plancher(s), s)) + u * t + n * h, n, (1, 0, 0))


def de_objet(o):
    """Relit un objet booleen comme une Piece (repere H, pouces), avec ses UV et ses finitions, puis le retire de la scene."""
    me = o.data; uv = me.uv_layers.active.data; p = Piece(); M = np.linalg.inv(np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER); X = np.array([v.co[:] for v in me.vertices])
    p.ajoute((np.c_[X, np.ones(len(X))] @ M.T)[:, :3], [tuple(q.vertices) for q in me.polygons], [[tuple(uv[k].uv) for k in q.loop_indices] for q in me.polygons], [me.materials[q.material_index].name for q in me.polygons]); jette(o); return p


def tuyere():
    """Tuyere d'entree : bague claire au bout de la levre, entonnoir composite tisse, couronne gris bleute."""
    n = 120; b, c, sb, sc = K.BAGUE, K.COL, K.S_BAGUE, K.S_COL; f, m, x = "composite_tisse", "alu_brut", "composite_int"; t = lambda s: min(1.0, max(0.0, (s - sb - .3) / (sc - sb - .5)))
    R = [(b, sb + .02, .03, m), (b, sb - .012, .0, m), (b, sb - .012, -.040, m), (b, sb + .02, -.055, m), (b, sb + .06, -.055, "interieur_noir"), (b, sb + .065, -.045, f), (b, sb + .19, -.045, m), (b, sb + .195, -.058, m), (b, sb + .225, -.058, m), (b, sb + .23, -.042, f)]
    R += [(K.entre(b, c, t(s)), s, -.042 * (1 - t(s)), f) for s in (4.9, 5.8, 6.7, 7.6, 8.5, 9.4)] + [(c, sc - .20, 0, "bord_lavande"), (c, sc - .215, -.13, "bord_lavande"), (c, sc - .16, -.17, "bord_lavande"), (c, sc + .04, -.17, "bord_lavande"), (c, sc + .08, -.12, "interieur_noir"), (c, sc + .09, .10, x), (c, sc + .09, .22, x)]
    R += [(K.entre(b, c, t(s)), s, .13, x) for s in (9.0, 7.7, 6.4, 5.1)] + [(b, sb + .06, .13, x), (b, sb + .02, .03, m)]
    p = loft([_coupe_prise(q, s, d, n) for q, s, d, _ in R], f)
    for i, q in enumerate(R[:-1]):
        for k in range(i * n, (i + 1) * n):
            p.m[k] = q[3]
    return p


def equipements_prise():
    """Details visibles au fond de la bouche : equerre a quatre lumieres, deux pattes et leur tige, deux embouts, rivets lateraux."""
    p = Piece(); f = "primaire_vert"; X = lambda x, y, s: repere(ps(x, y, s), (0, 0, 1), (1, 0, 0))
    q = [(-8.85, -14.86), (-8.95, -15.45), (-8.75, -15.52), (-7.45, -15.05), (-7.42, -14.42), (-8.3, -14.50)]
    p = p + extrusion(adouci(q, .10), -.03, .03, [adouci(rect(.10, .30, .04, x, y), .03)[::-1] for x, y in ((-8.62, -15.10), (-8.30, -14.98), (-7.98, -14.87), (-7.68, -14.76))], f).T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, A_S - 10.9], [0, 0, 0, 1.0]]))
    for c in (-1, 1):
        g = [(-.42, .40), (.42, .40), (.42, -.10), (.26, -.52), (0, -.68), (-.26, -.52), (-.42, -.10)]; M = X(c * 7.45, -14.85, 14.4); p = p + bloc(adouci(g, .12), -.04, .04, .015, f).T(M) + aux(bombee(.10, "visserie"), [(-.18, .12), (.18, .12), (0, -.28)], .04).T(M)
        p = p + tige(0, 3.4, .11, 10, "anodise_noir").T(repere(ps(c * 8.75, -16.35, 15.2), (-c, 0, 0))) + revolution([(0, .15), (0, .19), (.30, .19), (.36, .13), (.36, .07), (.2, .06)], 12, "visserie").T(repere(ps(c * 5.35, -16.35, 15.2), (-c, 0, 0)))
        for s, y in ((11.6, -16.62), (12.6, -16.72), (14.2, -16.95), (16.4, -17.1)):
            p = p + rivet(.13, "visserie").T(repere(ps(c * float(np.interp(s, [10.3, 13, 16, 23], [9.10, 8.90, 8.60, 8.0])), y, s), (-c, 0, 0)))
    return p + tige(-7.4, 7.4, .045, 6, "visserie").T(repere(ps(0, -14.98, 14.4), (1, 0, 0)))


def degivrage_levre():
    """Rechauffage permanent de la levre : une prise dans la tubulure d'echappement gauche, un retour dans la droite."""
    p = Piece(); f = "inox"
    for c in (1, -1):
        P = [ps(c * 8.05, -12.98, 4.32), ps(c * 8.05, -12.98, 8.0), ps(c * 8.05, -12.90, 11.4), ps(c * 9.3, -10.6, 13.4), ps(c * 10.7, -7.0, 14.2), ps(c * 12.0, -4.05, 14.75)]
        p = p + tuyau(P, .44, 1.7, 14, f, lg=10.0) + _embase(P[0], (0, 0, -1), .44) + _embase(P[-1], norme(np.array(P[-2]) - np.array(P[-1])), .44)
    return p


def conduit_admission():
    """Conduit d'air sous le moteur, de la couronne jusqu'au plenum : son plancher remonte devant le puits du train avant et son toit epouse le moteur. Rend le conduit et ses brides."""
    from pieces_capot import tole
    f, g = "composite_int", "interieur_noir"; KW = dict(souder=0); sc = K.S_COL + .09
    o = objet(gaine_conduit(.12, f, sc, S_BAC[1]), "CONDUIT_ADMISSION", **KW); i = objet(gaine_conduit(0, f, sc - .3, S_BAC[1] - .12), "dedans", **KW)
    c = objet(boite((-9.0, 9.0), (-13.45, -4.0), (A_S - 54.0, A_S - S_BAC[0]), f), "haut", **KW)                              # au droit du plenum, le conduit n'est plus qu'un bac ouvert
    b = objet(extrusion(rect(12.4, 5.3, .25), -.5, .5, fin=g).T(_rampe()), "volet", **KW)                                       # logement du volet de derivation
    booleen(o, [i, c, b]); jette(i, c, b); nettoie(o, .12)
    p = Piece(); s, y, a, b = CONDUIT[1]                                                                                    # bride avant ; bandeau au bout du toit, contre le plenum
    p = p + loft([_rect_sup(0, y, a + .12 + k, b + .12 + k, s + ds, 60) for k, ds in ((0, -.35), (.35, -.30), (.35, .30), (0, .35))], f)
    A = lambda s, d: [(x, y_, A_S - s) for x, y_ in _anneau_conduit(s, d)[1:30]]
    p = p + tole([A(41.72, .125), A(41.75, .20), A(42.27, .20), A(42.30, .125)], [A(s, .095) for s in (41.72, 41.75, 42.27, 42.30)], f)
    return o, p


def _derivation():
    """Chambre de derivation du separateur : elle prolonge le conduit tout droit sous le plancher montant ; paroi arriere devant l'ouverture du train."""
    f = "composite_int"; S = []
    for s, e in ((28.75, .05), (28.85, 0), (29.9, 0), (31.0, 0), (32.6, 0), (34.5, 0), (36.0, 0), (37.1, 0), (38.0, 0), (39.0, 0), (40.12, 0), (40.30, .18)):
        w = _forme_conduit(s)[0] + .195 - e; y0, y1 = -21.42 + e, plancher(s) - .12 + (1.05 if s < 36 else 1.05 - .16 * (s - 36)) - e; S.append([(x, y, A_S - s) for x, y in adouci([(w, y0), (w, y1), (-w, y1), (-w, y0)], [.75, .10, .10, .75], 19)])
    o = objet(loft(S, f, bouts=(True, True), lg=60), "derivation", souder=0); d = objet(gaine_conduit(.095, f, K.S_COL + .09, S_BAC[1]), "conduit", souder=0); booleen(o, [d]); jette(d); nettoie(o, .4); return o


CHEMIN_SORTIE = {1: ((7.55, -18.45, 37.6), (9.3, -18.52, 37.75), (11.3, -19.10, 39.2), (12.5, -20.2, 42.0), (12.75, -21.0, 45.5), (12.6, -21.15, 50.0), (12.35, -21.2, 54.0), (12.25, -21.2, 58.2), (11.8, -21.2, 60.9), (11.5, -21.6, 62.8), (11.40, -22.6, 64.05), (11.40, -23.95, 64.50)),
                 -1: ((-7.55, -18.45, 37.6), (-9.4, -18.47, 37.8), (-11.7, -18.80, 39.2), (-13.4, -19.8, 41.8), (-13.85, -20.75, 45.0), (-13.8, -21.0, 51.0), (-13.55, -21.1, 56.6), (-12.7, -21.15, 60.2), (-11.7, -21.6, 62.8), (-11.40, -22.6, 64.05), (-11.40, -23.95, 64.50))}
R_SORTIE = 1.65


def _bague(P, d0, l, r, ep, fin, n=40):
    """Bande d'epaisseur ep serree sur la gaine P (rayon r), de largeur l, centree a l'abscisse d0 : elle suit la courbe de la gaine, memes anneaux inclines."""
    P = np.asarray(P, float); L = longueur(P); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; T = np.vstack([d[:1], d[1:] + d[:-1], d[-1:]]); T /= np.linalg.norm(T, axis=1)[:, None]; a, b = d0 - l / 2, d0 + l / 2; M = [(float(k), r + ep) for k in L if a + .05 < k < b - .05]; c = .02
    D = [(a, r * .985)] + ([(a, r + ep - c), (a + c, r + ep)] + M + [(b - c, r + ep), (b, r + ep - c)] if ep > .1 else [(a, r + ep)] + M + [(b, r + ep)]) + [(b, r * .985)]; S = []
    for k, R in D:
        q = np.array([np.interp(k, L, P[:, m]) for m in range(3)]); t = norme(np.array([np.interp(k, L, T[:, m]) for m in range(3)])); x = norme(np.array([0, 1.0, 0]) - t[1] * t); y = np.cross(t, x); S.append([q + R * (math.cos(w) * x + math.sin(w) * y) for w in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    return loft(S, fin, lg=30)


def _collier_plat(P, d0, r, tete, l=.36, ep=.04):
    """Collier plat a vis tangente : bande et cage de la vis."""
    a, t = au_long(P, d0); h = bloc(rect(l + .06, .52, .04), -.03, .20, .025, "inox").T(repere((r + ep, 0, 0), (1, 0, 0), (0, 0, 1))) + tige(-.40, .36, .105, 12, "inox").T(repere((r + ep + .10, 0, 0), (0, 1, 0))) + six_pans(.27, .13, fin="inox", deux_faces=True).T(repere((r + ep + .10, .36, 0), (0, 1, 0)))
    return _bague(P, d0, l, r, ep, "inox") + h.T(repere(a, t, tete))


def _collier_coussine(P, d0, r, patte, l=.70, lp=.60, ep=.12, dos=0.0):
    """Collier coussine d'une gaine : bande de caoutchouc, feuillard et patte vissee sur un support d'epaisseur dos."""
    a, t = au_long(P, d0); q = _bague(P, d0, l, r, ep, "gaine_noire") + _bague(P, d0, l * .40, r + ep - .02, .055, "inox")
    q = q + (bloc(rect(lp + .12, .14, .03, r + ep + lp / 2 - .04), -l * .30, l * .30, .015, "inox", bas=.015) + ecrou(.17, tige_=.10).T(repere((r + ep + lp * .62, .07, 0), (0, 1, 0))) + tige(0, .10, .15, 10, "inox").T(repere((r + ep + lp * .62, -.07 - dos, 0), (0, -1, 0)))).T(repere(a, t, patte)); return q


def sorties_separateur():
    """Derivation du separateur inertiel : la chambre sous le conduit et ses deux gaines, qui contournent le puits du train et finissent evasees dans les trous ronds du ventre."""
    from pieces_capot import y_bas, tole, SORTIE_X, SORTIE_A, SORTIE_R
    f, g = "composite_int", "interieur_noir"; p = de_objet(_derivation()); X = repere(ps(0, -18.2, 40.30), (0, 0, -1), (1, 0, 0))
    for x in (-5.2, -2.6, 0, 2.6, 5.2):                                                                                     # raidisseurs de la paroi arriere
        p = p + bloc(rect(.30, 5.2, .10, 0, -.15), -.04, .22, .04, f).T(X @ tra(x))
    p = p + aux(rivet(.10), [(x, y) for y in (-2.86, 2.62) for x in np.arange(-6.5, 6.6, 1.3)], 0).T(X)
    for c in (1, -1):
        for s in np.arange(29.6, 36.0, 1.05):                                                                               # rivets du rebord colle contre les flancs du conduit
            w = _forme_conduit(float(s))[0] + .195; p = p + rivet(.10).T(repere(ps(c * w, plancher(float(s)) + .55, s), (c, 0, 0)))
        P = allege(souple([V(*q) for q in CHEMIN_SORTIE[c]], .55), 7.0, 5.0); L = longueur(P); T = np.zeros_like(P); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; T[0], T[-1] = d[0], d[-1]; T[1:-1] = d[1:] + d[:-1]; T /= np.linalg.norm(T, axis=1)[:, None]
        T[0] = (c, 0, 0); T[-1] = (0, -1, 0); n = 40; x = np.array([0, 1.0, 0]); A, B = [], []
        for q, t, l in zip(P, T, L):
            x = norme(x - (x @ t) * t); y = np.cross(t, x); r = R_SORTIE + .40 * max(0, 1 - (L[-1] - l) / 2.4) ** 1.6; C = lambda r: np.array([q + r * (math.cos(a) * x + math.sin(a) * y) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]); A.append(C(r)); B.append(C(r - .06))
        u = [norme((v[0] - P[-1][0], 0, v[2] - P[-1][2])) for v in A[-1]]                                                   # dernier anneau : suit la peau, dans la bague de la sortie
        for R_, G in ((SORTIE_R - .075, A), (SORTIE_R - .135, B)):
            G.append(np.array([(c * SORTIE_X + R_ * v[0], y_bas(c * SORTIE_X + R_ * v[0], A_S - SORTIE_A - R_ * v[2]) + .20, SORTIE_A + R_ * v[2]) for v in u]))
        p = p + tole(A, B, f, g, f, ferme=True); pte = (_forme_conduit(39.7)[0] - _forme_conduit(35.5)[0]) / 4.2; M = repere(np.array([c * (_forme_conduit(37.6)[0] + .195), *P[0][1:]]), norme((c, 0, pte))); r_ = R_SORTIE + .02      # la paroi se resserre vers l'arriere
        p = p + revolution([(-.08, r_ + .52), (.08, r_ + .52), (.10, r_ + .50), (.12, r_ + .08), (.62, r_ + .04), (.62, r_ - .04)], 44, f, seuil=30).T(M) + aux(chc(.15), [polaire(r_ + .33, 60 * i + 30) for i in range(6)], .10).T(M)      # collerette vissee
        for d0 in (5.6, 25.2):                                                                                              # manchettes souples, qui suivent la gaine, et leurs colliers
            p = p + _bague(P, d0, 1.9, R_SORTIE, .06, "caoutchouc_noir")
            for k in (-.64, .64):
                p = p + _collier_plat(P, d0 + k, R_SORTIE + .06, (c * .6, -.8, 0))
    # appuis : a droite, patte sous le condenseur ; a gauche, patte contre le radiateur d'huile
    d_ = float(np.interp(55.6, A_S - P[:, 2], L)); a, t = au_long(P, d_); p = p + _collier_coussine(P, d_, R_SORTIE, (0, 1, 0), dos=.08)      # P : gaine droite ; equerre rivetee sous le condenseur
    p = p + boite((a[0] - .15, a[0] - .07), (a[1] + R_SORTIE + .24, -17.90), (a[2] - .24, a[2] + .24), "inox", .015) + boite((a[0] - .15, a[0] + .95), (-17.965, -17.885), (a[2] - .24, a[2] + .24), "inox", .015) + aux(rivet(.09), [(a[0] + .42, a[2]), (a[0] + .75, a[2])], 0).T(np.array([[1, 0, 0, 0], [0, 0, -1, -17.965], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    P = allege(souple([V(*q) for q in CHEMIN_SORTIE[1]], .55), 7.0, 5.0); d_ = float(np.interp(58.2, A_S - P[:, 2], longueur(P))); a, _ = au_long(P, d_); R_ = _repere_radiateur(); w, v = R_[:3, 2], R_[:3, 1]      # gaine gauche ; w, v : travers et hauteur du radiateur
    yj = float((R_[:3, 3] - a) @ v) - RAD["h"] / 2 - .15; p = p + _collier_coussine(P, d_, R_SORTIE, tuple(w), dos=.08)                                                     # yj : dessous de la joue basse du radiateur
    Z = bloc([(1.96, .07), (2.92, .07), (2.92, yj - .08), (3.62, yj - .08), (3.62, yj), (2.84, yj), (2.84, .15), (1.96, .15)], -.24, .24, .015, "inox", bas=.015); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = w, v, np.cross(w, v), a
    p = p + Z.T(M) + somme([rivet(.09).T(repere(a + w * k + v * (yj - .08), -v)) for k in (3.12, 3.42)])
    p.angle = 38.0; return p


def separateur():
    """Deux volets du separateur inertiel : l'un le long du toit, l'autre couche dans le plancher montant ou il ferme la derivation ; axes, verin electrique et tringlerie, a gauche."""
    f = "alu_brut"; X = lambda y, s: repere(ps(0, y, s), (1, 0, 0), (0, 0, -1)); p = Piece(); q = Piece(); xv = 9.0
    c = [(-.25, .18), (.1, .22), (4.3, .08), (4.3, -.04), (.1, -.10), (-.25, -.06)]; y1, s1 = -13.15, 32.75
    p = p + extrusion(c, -6.95, 6.95, fin=f).T(X(y1, s1) @ rot("Z", -7)) + tige(-7.9, xv + .22, .16, 10, "acier_usine").T(X(y1, s1))
    p = p + bloc(rect(12.24, 5.14, .20), -.085, .02, .02, f, bas=.02).T(_rampe()) + aux(rivet(.09), [(x, y) for y in (-2.25, 2.35) for x in np.arange(-5.6, 5.7, 1.4)], .02).T(_rampe())
    p = p + somme([tige(x - .55, x + .55, .17, 10, "acier_usine").T(_rampe(-2.62, .12) @ rot("Y", 90)) for x in (-5.0, -1.7, 1.7, 5.0)]) + tige(-7.9, xv + .22, .10, 10, "acier_usine").T(_rampe(-2.62, .12) @ rot("Y", 90))
    # verin, le long du flanc gauche du conduit, devant l'arceau du bati
    b, a = V(xv, y1 - 1.9, s1), V(xv, -15.30, 24.35); d = norme(b - a); L = float(np.linalg.norm(b - a))
    q = q + revolution([(0, 0), (0, .72), (.1, .80), (4.2, .80), (4.3, .72), (4.3, .42), (7.0, .40), (7.05, .3), (7.05, .19), (L, .19)], 24, "anodise_noir").T(repere(a, d)) + bloc(rect(2.6, 1.5, .2), .3, 1.5, .08, "anodise_noir").T(repere(a + d * 1.6, (0, 1, 0), d))
    for w in (a, b):
        q = q + (tige(-.5, .5, .22, 12, "acier_usine") + ecrou(.24).T(tra(0, 0, .5))).T(repere(w, (1, 0, 0)))
    q = q + bloc(rect(1.2, 1.4, .3), -1.02, -.45, .05, "alu_brut").T(repere(a, (1, 0, 0), (0, 0, 1))) + connecteur(.32, 1.0, "acier_usine", "gaine_noire", 14, .7).T(repere(a + d * .4 + np.array([0, 1.5, 0]), (0, .3, -1)))
    h = (_rampe(-2.62, .12) @ np.array([0, 0, 0, 1.0]))[:3]; h[0] = xv; m = h + norme((0, 1.0, -.30)) * 1.75
    lev = lambda e, v, l: bloc(enveloppe([(0, 0, .42), (0, l, .30)], 16), -.12, .12, .03, "acier_usine").T(repere(e, (1, 0, 0), np.cross(norme(v), (1, 0, 0))))
    q = q + lev(V(xv, y1, s1), (0, -1, 0), 1.9) + lev(h, m - h, 1.75) + balaye([b + np.array([.24, 0, 0]), m + np.array([.24, 0, 0])], .13, 8, "acier_usine")
    for w in (b, m):
        q = q + (revolution([(-.12, .17), (-.12, .27), (.12, .27), (.12, .17)], 14, "acier_usine", ferme=True) + ecrou(.17, tige_=.08).T(tra(0, 0, .12))).T(repere(w + np.array([.24, 0, 0]), (1, 0, 0)))
    for y_, s_ in ((y1, s1), (h[1], A_S - h[2])):                                                                            # paliers des axes, sur le flanc
        w = _forme_conduit(s_)[0] + .12; q = q + (revolution([(-.05, .42), (.10, .42), (.14, .34), (.30, .30), (.30, .16)], 18, "alu_brut") + aux(ecrou(.12), [polaire(.52, 120 * i + 90) for i in range(3)], .03) + bloc(cercle(0, 0, .66, 20), -.05, .04, .015, "alu_brut")).T(repere(V(w + (.075 if y_ < -16 else 0), y_, s_), (1, 0, 0)))
    return p, q


# ================================================================== cloison pare-feu
# Bord de l'ouverture du train avant dans la cloison pare-feu, de bas en haut a gauche (x > 0) puis de haut en bas a droite. KT.DECOUPE_CLOISON, elargie la ou les pieces mobiles y passent :
# le corps du verin (x -6,19, y -16,79 train rentre), le levier de relais au braquage de 28 deg (x -7,11, y -22,95) et les cornieres des charnieres de trappe (x 6,74).
OUV_CLOISON = [(6.95, None), (6.95, -22.60), (4.50, -22.60), (4.50, -8.80), (-4.50, -8.80), (-4.50, -16.62), (-6.42, -16.62), (-6.42, -22.80), (-7.35, -22.80), (-7.35, None)]
PASSAGES_HARNAIS = ((8.55, -8.45), (10.0, -8.0), (-8.7, -8.45))                                                         # cables du moteur vers l'EEC : hors de la largeur du puits et au-dessus du raidisseur
TUYAUX_PUITS = ((6.62, -10.84), (-6.50, -10.74))                                                                       # tuyaux des angles du plafond du puits, qui debouchent ici
FLEXIBLES_VERIN = ((-6.62, -12.95), (-6.50, -11.85))                                                                   # flexibles hydrauliques du verin


def _cote(P, d):
    """Ligne brisee P decalee de d vers sa droite, angles vifs."""
    P = np.array(P, float); D = np.diff(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; N = np.stack([D[:, 1], -D[:, 0]], 1); Q = [P[0] + d * N[0]] + [P[i] + d * (N[i - 1] + N[i]) / (1 + N[i - 1] @ N[i]) for i in range(1, len(P) - 1)] + [P[-1] + d * N[-1]]; return [tuple(q) for q in Q]


def _entaille(C, e=0.0):
    """Contour ferme C entaille, par le bas, du passage du train avant elargi de e : l'arc qui reste, puis les dix points de l'ouverture, de droite a gauche dans le sens direct."""
    O = OUV_CLOISON; xg, xd = O[0][0] + e, O[-1][0] - e; P = [tuple(q) for q in C]; P = P if aire(P) > 0 else P[::-1]; n = len(P); bas = lambda q: xd < q[0] < xg and q[1] < -15; i = next(k for k in range(n) if bas(P[k]) and not bas(P[k - 1])); G = [P[(i + k) % n] for k in range(n)]; k = next(k for k in range(n) if not bas(G[k])); R = G[k:]
    y = lambda x, a, b: a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); d, g = R[0], R[-1]                              # sens direct : le bas se parcourt de x < 0 vers x > 0, R commence au bord x > 0 de l'entaille
    M = _cote([(x, -40.0 if y_ is None else y_) for x, y_ in O], e); return R + [(xd, y(xd, g, G[0]))] + M[1:-1][::-1] + [(xg, y(xg, G[k - 1], d))]


def _passe_tube(r_, fin="inox"):
    """Collerette de traversee : flasque visse et ecrou, axe z vers l'avant."""
    return revolution([(.012, 0), (.012, r_), (.075, r_), (.095, r_ - .03), (.095, 0)], 24, fin) + aux(rivet(.10), [polaire(r_ - .10, 45 + 90 * i) for i in range(4)], .095)


def _tube_de_liaison(Q):
    """Tuyau rigide qui relie par-dessus l'ouverture les deux tuyaux des angles du puits : raccords passe-cloison, coudes et colliers."""
    (xg, yg), (xd, yd) = TUYAUX_PUITS; P = coude([(xg, yg, .55), (xg, yg, 1.02), (xg, -8.1, 1.02), (5.75, -7.62, .86), (-4.55, -7.62, .86), (-5.22, -8.25, 1.02), (-5.22, -10.1, 1.02), (xd, yd, 1.02), (xd, yd, .55)], .42); P = np.array(P); p = balaye(P, .16, 12, "inox"); L = longueur(P)
    for x, y in TUYAUX_PUITS:
        p = p + (_passe_tube(.50) + six_pans(.62, .24, fin="inox", deux_faces=True).T(tra(0, 0, .09)) + raccord(.175, "inox", .55).T(tra(0, 0, .30))).T(tra(x, y))
    for f in (.24, .42, .62):
        a, t = au_long(P, f * L[-1]); p = p + collier(a, t, .16, (0, 0, -1), "gaine_noire", l=.40, lp=.60, ep=.07)
    return p.T(Q)


def _coupleur():
    """Coupleur hydraulique auto-obturant et son capuchon, axe z vers l'avant."""
    p = _passe_tube(.46) + six_pans(.70, .30, fin="inox", deux_faces=True).T(tra(0, 0, .09)) + revolution([(.36, 0), (.36, .30), (.40, .34), (.86, .34), (.90, .30), (.90, 0)], 24, "acier_usine")
    p = p + somme([revolution([(z - .03, .33), (z - .02, .365), (z + .02, .365), (z + .03, .33)], 24, "acier_usine", ferme=True) for z in (.50, .62, .74)])
    return p + revolution([(.86, 0), (.86, .36), (.89, .39), (1.24, .39), (1.29, .34), (1.29, 0)], 20, "rouge_vif", seuil=30) + revolution([(1.27, 0), (1.27, .13), (1.36, .13), (1.38, .11), (1.38, 0)], 12, "inox")


def cloison_pare_feu():
    """Tole inox a l'arriere du compartiment, ouverte au passage du train avant ; raidisseurs, passages de cables et raccords des tuyaux du puits."""
    from pieces_capot import section
    C = section(K.S_CLOISON, 96); c = rentre([tuple(q) for q in C], .30); Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, A_S - K.S_CLOISON], [0, 0, 0, 1.0]])
    p = extrusion(_entaille(c), -.06, 0, trous=[cercle(x, y, .49, 24)[::-1] for x, y in TUYAUX_PUITS] + [cercle(x, y, .40, 24)[::-1] for x, y in FLEXIBLES_VERIN], fin="cloison").T(Q); r = rentre(c, .10); s = rentre(c, 1.1)
    R, S = _entaille(r, .45), _entaille(s, .45); a, b = len(R) - 9, len(S) - 9                                               # cadre de rive, interrompu par l'ouverture : on garde l'arc, sans les bords de l'entaille
    p = p + extrusion([R[-1]] + R[:a] + (S[:b][::-1] + [S[-1]]), 0, .10, fin="primaire_vert").T(Q)
    for x in (-14.5, 0, 14.5):
        h = 13.6 if x else 15.2
        if x == 0:
            p = p + bloc(rect(1.4, h - 12.2, .1, 0, (h + 12.2) / 2), 0, .7, .06, "cloison").T(Q)
        else:
            p = p + bloc(rect(1.4, 6.0, .1, x * .88, -21.0 + 6.0), 0, .7, .06, "cloison").T(Q)
    for y, x0 in ((12.2, .8), (-10.0, 7.35)):
        for c_ in (-1, 1):
            p = p + bloc(rect(20.8 - x0, 1.2, .1, c_ * (20.8 + x0) / 2, y), 0, .6, .06, "cloison").T(Q)
    # renfort plie autour de l'ouverture du train avant : trois bandes ; il laisse la place aux ferrures des pattes de la jambe et a la semelle du relais de direction
    O = OUV_CLOISON; bf, hf = -16.74, -13.58                                                                                # bas et haut des ferrures A
    for T in ([(O[0][0], -23.35), O[1], O[2], (O[2][0], bf)], [(O[2][0], hf), O[3], O[4], (O[4][0], hf)], [(O[6][0], bf), (O[6][0], -21.38)]):
        p = p + extrusion(_cote(T, .62)[::-1] + _cote(T, .02), -.02, .09, fin="primaire_vert").T(Q); M_ = np.array([(*q, 0) for q in _cote(T, .34)]); L = longueur(M_); n = max(2, int(L[-1] / 1.15))
        for i in range(n):
            q = au_long(M_, (i + .5) / n * L[-1])[0]; p = p + rivet(.11).T(Q @ tra(q[0], q[1], .09))
    # caisson d'appui de la semelle du relais de direction, dont la face est a a -74,10
    x, y = KT.RELAIS_P[:2]; e = .10; p = p + bloc(adouci([(x - 1.85 - e, y - .80 - e), (x - .92, y - .80 - e), (x - .92, y + .40), (x + .90 + e, y + .40), (x + .90 + e, y + 1.62 + e), (x - 1.85 - e, y + 1.62 + e)], [.2, .1, .1, .1, .2, .2]), -.02, .745, .05, "cloison").T(Q)
    # passages : presse-etoupes
    for x, y, r_ in ((12.4, -3.4, 1.45), (12.0, 12.5, .95), (14.9, 10.7, .92), (9.4, 13.4, .75), (-3.9, 12.7, .8), (2.3, 13.3, .8), (-6.2, -8.6, .65), (12.9, 8.9, .45), (11.8, 8.6, .45), (17.0, -18.9, 1.0), (17.4, -16.6, .95), (18.6, -17.9, .55), (14.6, 5.4, .55), (12.3, -8.0, .42), (-13.5, 6.0, .5), (-9.6, 7.2, .6)) + tuple((*q, .30) for q in PASSAGES_HARNAIS):
        p = p + revolution([(0, r_ + .35), (.08, r_ + .35), (.10, r_ + .28), (.10, r_ + .10), (.38, r_ + .04), (.38, r_ - .10)], 24, "inox").T(Q @ tra(x, y))
    p = p + _tube_de_liaison(Q) + somme([_coupleur().T(Q @ tra(x, y)) for x, y in FLEXIBLES_VERIN])
    P = np.array(r); L = longueur(np.vstack([P, P[:1]])); n = 60
    for i in range(n):
        q, t = au_long(np.vstack([np.c_[P, np.zeros(len(P))], np.r_[P[0], 0][None]]), (i + .5) / n * L[-1]); m = np.array([-t[1], t[0]])
        if not (O[-1][0] - .75 < q[0] < O[0][0] + .75 and q[1] < 0) and not (-10.2 < q[0] < -7.0 and q[1] < 0):
            p = p + rivet(.13).T(Q @ tra(q[0] + m[0] * .5, q[1] + m[1] * .5, .10))
    return p


def longeron():
    """Poutre superieure en primaire vert : elle porte les charnieres des deux portes."""
    f = "primaire_vert"; h = K.hauteur; ss = np.linspace(32.6, 69.0, 9); p = Piece(); KW = dict(souder=0)
    a = math.atan2(float(h(69.0) - h(32.6)), 69.0 - 32.6); L = 36.4 / math.cos(a); o = np.array(ps(0, float(h(32.6)) - 1.25, 32.6)); M = repere(o, (0, math.cos(a), math.sin(a)), (0, math.sin(a), -math.cos(a)))      # x local = arriere, z local = haut
    tr = [rect(4.4, 2.0, 1.0, x, 0) for x in np.linspace(4.2, L - 4.2, 5)]
    p = p + extrusion([(0, -2.55), (L, -2.55), (L, 2.55), (0, 2.55)], -.05, .05, tr, f).T(M)
    for c in (-1, 1):
        p = p + extrusion([(0, c * 2.50), (L, c * 2.50), (L, c * 2.60), (0, c * 2.60)], -.05, .78, fin=f).T(M) + extrusion([(0, c * 2.50), (L, c * 2.50), (L, c * 3.30), (0, c * 3.30)], 0.69, .78, fin=f).T(M)
        p = p + somme([rivet(.10, "primaire_vert").T(M @ tra(x, c * 2.85, .78)) for x in np.arange(.8, L, 1.75)])
        for x in np.arange(.3, L - .4, 1.0):                                                                                  # noeuds de charniere
            p = p + tige(0, .48, .085, 7, "alu_brut").T(M @ tra(x, c * 3.30, .76) @ rot("Y", 90))
    return p
