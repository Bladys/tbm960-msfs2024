# -*- coding: utf-8 -*-
"""Entourage du moteur du TBM 960, d'apres la video de visite avant vol (cote gauche) et le PIM.
Les positions viennent de la video : elles sont approchees a 1 ou 2 pouces. Les pieces du cote droit, que la video ne montre pas, sont estimees."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_moteur as K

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
    p = p + extrusion(g, -13.9, -8.2, [h], f).T(Q) + extrusion(rect(15.6, 11.8, 1.1, 0, 47.1), -13.95, -13.82, [h], f).T(Q)
    p = p + somme([rivet(.11).T(repere(ps(x, -13.80, 47.1 + y), (0, 1, 0))) for x, y in [(sx * 7.5, y) for sx in (-1, 1) for y in np.linspace(-5, 5, 8)] + [(x, sy * 5.62) for sy in (-1, 1) for x in np.linspace(-6.4, 6.4, 8)]])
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
def caisson():
    """Caisson habille d'un matelas isolant en treillis inox, bas arriere gauche."""
    Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]]); c = adouci([(13.3, -3.9), (22.3, -4.3), (21.2, -16.4), (12.9, -16.4)], [.8, .9, 1.0, .8])
    p = bloc(c, 49.0, 64.9, .45, "treillis", bas=.45).T(Q)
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
    q, P = dur([V(-13.05, -9.3, 54.4), V(-11.95, -9.4, 53.9), V(-11.5, -9.9, 51.0), V(-11.5, -10.9, 46.0), V(-11.3, -11.8, 41.5), V(-8.4, -12.45, 38.4), V(0, -12.5, 38.0), V(8.4, -12.4, 38.0), V(12.7, -10.2, 38.4), V(13.6, -6.6, 39.2), V(12.7, -2.8, 40.5), V(11.5, .4, 41.9),
                V(11.35, 3.2, 44.2), V(11.25, 5.6, 47.0), V(11.2, 7.4, 49.8), V(10.8, 9.2, 53.0), V(10.2, 10.1, 55.2), V(9.6, 10.35, 56.2)], .80); r_ = r_ + q; L = longueur(P)[-1]
    r_ = r_ + manchon(P, L - 1.9, L - .6, .83, "jaune_vif", 16, .01) + manchon(P, L - 4.4, L - 3.6, .84, "inox_poli", 16, .01) + manchon(P, L - 8.4, L - 7.4, .92, "gaine_noire", 16, .06) + manchon(P, L - 21.4, L - 20.2, .92, "gaine_noire", 16, .06)
    a, t = au_long(P, L - 7.9); r_ = r_ + collier(a, t, .80, (.5, -.8, 0), "gaine_noire", l=.7, lp=.6, ep=.12); r_ = r_ + _embase(V(-13.15, -9.3, 54.4), (1, 0, 0), .80)
    for d in (12.0, 24.0, 33.0):
        a, t = au_long(P, d); n_ = n_ + ligature(a, t, .82, (0, 1, 0))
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
    q, _ = dur([np.array(pe(4.58, -8.8, 64.25)), V(4.4, -10.4, 64.0), V(4.8, -11.6, 62.6), V(6.2, -12.2, 60.8), V(7.0, -12.75, 59.7)], .52); r_ = r_ + q; q, _ = dur([V(2.2, -12.75, 59.6), V(2.1, -11.6, 60.4), V(.6, -10.0, 60.8), V(-.6, -8.6, 59.6)], .52); r_ = r_ + q
    # gaine annelee noire : air de refroidissement de l'alternateur, pris au flanc du capot avant ; elle passe derriere les vannes
    K_ = [V(16.0, -4.7, 26.3), V(14.2, -4.45, 27.2), V(13.5, -3.0, 30.4), V(13.5, -1.7, 32.9), V(14.55, -1.0, 35.7), V(14.0, .4, 38.3), V(13.6, 1.0, 41.6), V(13.35, 1.7, 46.0), V(13.1, 2.3, 50.4), V(13.05, 2.6, 52.6), V(12.5, 2.75, 54.2), V(12.05, 2.75, 55.0)]
    g = annelee(K_, 1.42, .42, .13, 18, "tuyau_annele", .6) + _embase(V(16.35, -4.75, 26.2), (-.93, .1, -.35), 1.42, "alu_brut") + tube(-.7, .5, 1.30, 1.50, 22, "gaine_noire").T(repere(V(12.05, 2.73, 54.3), (-.2, .05, -1)))
    # gaine annelee basse : ventilation du caisson ; gaine de l'entree NACA gauche vers le radiateur d'huile
    g = g + annelee([V(16.55, -13.05, 27.35), V(15.2, -13.45, 29.2), V(14.0, -13.85, 33.0), V(13.6, -14.0, 38.0), V(13.6, -13.9, 43.0), V(14.2, -13.2, 46.6), V(14.9, -12.7, 48.95)], 1.10, .42, .12, 16, "tuyau_annele", .6) + _embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), 1.10, "alu_brut")
    g = g + annelee([V(17.9, -18.9, 48.5), V(17.5, -18.9, 49.8), V(15.6, -18.6, 52.2), V(12.6, -17.9, 54.4), V(10.6, -17.2, 55.0), V(9.35, -17.0, 55.0)], 1.18, .42, .12, 16, "tuyau_annele", .6)
    g = g + bloc(rect(1.95, 2.3, .25), 0, 1.4, .15, "composite_noir").T(repere(V(18.2, -18.85, 48.4), (0, 0, 1))) + _embase(V(17.95, -18.9, 48.4), (0, 0, -1), 1.18, "alu_brut")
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
def radiateur_huile():
    """Radiateur d'huile, sa vanne thermostatique et sa boite a air (emplacement gauche selon le PIM, position estimee)."""
    f = "gris_radiateur"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]])
    p = bloc(rect(8.6, 6.6, .15, 4.6, -16.6), 57.0, 60.4, .08, f, bas=.08).T(Q)
    for i in range(15):
        y = -19.55 + i * .42; p = p + boite((.6, 8.6), (y - .07, y + .07), (60.38, 60.54), f).T(Q)
    for x in (.45, 8.75):
        p = p + bloc(adouci([(x - .55, -20.1), (x + .55, -20.1), (x + .55, -13.1), (x - .55, -13.1)], .3), 56.8, 60.6, .15, "alu_brut", bas=.15).T(Q)
    p = p + (bloc(rect(1.9, 1.7, .3), 0, 1.5, .1, "alu_brut") + six_pans(1.1, .5, fin="nickel").T(tra(0, 0, 1.5))).T(repere(ps(4.6, -13.4, 58.7), (0, 1, 0)))
    for x in (2.2, 7.0):
        p = p + (six_pans(1.05, .42, fin="nickel") + tige(-.6, .1, .5, 14, "alu_brut")).T(repere(ps(x, -13.25, 59.6), (0, 1, 0)))
    # boite a air devant le faisceau, alimentee par l'entree NACA gauche ; bras de reprise vers la cloison
    p = p + bloc(adouci([(-.4, -20.6), (9.3, -20.6), (9.3, -12.9), (-.4, -12.9)], .5), 53.5, 56.9, .25, "composite_noir", bas=.10).T(Q) + aux(rivet(.10), [(x, y) for x in np.linspace(.4, 8.6, 7) for y in (-20.2, -13.3)], 56.84).T(Q) + _embase(ps(9.25, -17.0, 55.0), (1, 0, 0), 1.18, "alu_brut")
    for x in (.45, 8.75):
        p = p + boite((x - .3, x + .3), (-19.7, -19.5), (60.5, 70.95), "primaire_vert", .05).T(Q) + boite((x - .06, x + .06), (-19.6, -18.7), (60.5, 70.95), "primaire_vert").T(Q)
    return p


def climatisation_droite():
    """Condenseur de climatisation, soufflante et conduite depuis l'entree NACA droite (implantation estimee)."""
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
    # diffuseur : de l'entree NACA droite a la face avant du condenseur
    S = []
    for s, x, y, a, b in ((47.2, -18.35, -18.85, .95, 1.15), (48.4, -18.2, -18.6, 1.15, 1.3), (50.0, -17.8, -16.6, 2.0, 2.6), (51.6, -17.4, -13.6, 3.2, 4.3), (52.9, -17.2, -12.5, 3.85, 5.0)):
        S.append([(x + a * abs(math.cos(t)) ** .55 * math.copysign(1, math.cos(t)), y + b * abs(math.sin(t)) ** .55 * math.copysign(1, math.sin(t)), A_S - s) for t in np.linspace(0, 2 * math.pi, 36, endpoint=False)])
    p = p + loft(S, "composite_noir", bouts=(True, False))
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


# conduit derriere la couronne : station, hauteur du centre, demi-largeur, demi-hauteur ; paroi interieure, d'apres l'ecorche du PIM
CONDUIT = [(16.0, -17.35, 8.6, 3.05), (23.0, -17.55, 8.0, 3.55), (30.0, -17.45, 7.7, 3.75), (36.0, -17.20, 7.5, 3.65), (41.6, -16.95, 7.35, 3.55)]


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
    """Conduit d'air sous le moteur, de la couronne jusqu'au plenum, avec sa derivation vers l'exterieur (separateur inertiel)."""
    f, g = "composite_int", "interieur_noir"; KW = dict(souder=0); n = 60; sc = K.S_COL + .09

    def gaine(d, fin, s0, s1):
        x = _regulier(_rect_sup(0, CONDUIT[0][1], CONDUIT[0][2] + d, CONDUIT[0][3] + d, 16.0, 720)[:, :2], n); y = _regulier(K.contour_prise(K.COL, 720, .10 + d), n); S = [np.c_[y, np.full(n, A_S - s0)]] + [np.c_[y + (x - y) * t, np.full(n, A_S - s)] for s, t in ((11.2, .12), (13.0, .5), (14.6, .86))]
        S += [np.c_[_regulier(_rect_sup(0, y_, a + d, b + d, s, 720)[:, :2], n), np.full(n, A_S - s)] for s, y_, a, b in CONDUIT + [(47.0, -16.9, 7.3, 3.5), (s1, -16.9, 7.3, 3.5)]]; return loft(S, fin, bouts=(True, True))
    o = objet(gaine(.12, f, sc, 52.9), "CONDUIT_ADMISSION", **KW); i = objet(gaine(0, f, sc - .3, 52.75), "dedans", **KW)
    c = objet(extrusion(rect(14.1, 10.3, .7, 0, 47.1), -16.0, -12.0, fin=g).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])), "haut", **KW)
    b = [objet(extrusion(rect(5.4, 6.0, .5, x, 47.6), -24.0, -17.5, fin=g).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])), "bas", **KW) for x in (-3.2, 3.2)]
    booleen(o, [i, c] + b); jette(*([i, c] + b)); nettoie(o, .4)
    # deux goulottes de rejet vers le dessous du capot, brides de jonction
    p = Piece(); Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])
    for x in (-3.2, 3.2):
        p = p + extrusion(rect(5.6, 6.2, .55, x, 47.6), -24.0, -20.25, [rect(5.4, 6.0, .5, x, 47.6)], f).T(Q)
    p = p + somme([loft([_rect_sup(0, y, a + .12 + k, b + .12 + k, s + ds, n) for k, ds in ((0, -.35), (.35, -.30), (.35, .30), (0, .35))], f) for s, y, a, b in (CONDUIT[1], CONDUIT[3])])
    return o, p


def separateur():
    """Deux volets du separateur inertiel, axes, verin electrique et tringlerie."""
    f = "alu_brut"; X = lambda y, s: repere(ps(0, y, s), (1, 0, 0), (0, 0, -1)); p = Piece(); q = Piece()
    c = [(-.25, .18), (.1, .22), (4.3, .08), (4.3, -.04), (.1, -.10), (-.25, -.06)]
    p = p + extrusion(c, -6.95, 6.95, fin=f).T(X(-13.75, 39.6) @ rot("Z", -26)) + tige(-7.6, 7.6, .16, 10, "acier_usine").T(X(-13.75, 39.6))
    p = p + extrusion([(-3.0, .05), (3.0, .05), (3.0, -.05), (-3.0, -.05)], -6.2, 6.2, fin=f).T(X(-20.0, 47.6)) + tige(-7.6, 7.6, .16, 10, "acier_usine").T(X(-20.0, 44.7))
    p = p + somme([boite((-.10, .10), (-.7, .02), (-2.8, 2.8), f).T(repere(ps(x, -20.0, 47.6), (0, 0, 1), (1, 0, 0))) for x in (-5.8, -.6, .6, 5.8)])
    # verin, cote gauche du conduit
    a, b = V(8.35, -15.4, 43.0), V(8.35, -13.9, 33.2); d = norme(b - a)
    q = q + revolution([(0, 0), (0, .72), (.1, .80), (4.2, .80), (4.3, .72), (4.3, .42), (7.6, .40), (7.65, .3), (7.65, .19), (float(np.linalg.norm(b - a)), .19)], 24, "anodise_noir").T(repere(a, d)) + bloc(rect(2.6, 1.5, .2), .3, 1.5, .08, "anodise_noir").T(repere(a + d * 1.6, (0, 1, 0), d))
    for w in (a, b):
        q = q + (tige(-.5, .5, .22, 12, "acier_usine") + ecrou(.24).T(tra(0, 0, .5))).T(repere(w, (1, 0, 0))) + bloc(rect(1.2, 1.4, .3), -.95, -.45, .05, "alu_brut").T(repere(w, (1, 0, 0), (0, 0, 1)))
    q = q + connecteur(.32, 1.0, "acier_usine", "gaine_noire", 14, .7).T(repere(a + d * .4 + np.array([0, 1.5, 0]), (0, .3, -1)))
    e = V(8.35, -13.75, 39.6); q = q + bloc(enveloppe([(0, 0, .42), (0, -1.9, .30)], 16), -.12, .12, .03, "acier_usine").T(repere(e, (1, 0, 0), (0, 0, -1))) + balaye([e + np.array([.2, -1.85, 0]), b + np.array([.2, 0, -.3])], .13, 8, "acier_usine")
    return p, q


# ================================================================== cloison pare-feu
def cloison_pare_feu():
    """Tole inox a l'arriere du compartiment, raidisseurs et passages de cables."""
    from pieces_capot import section
    C = section(K.S_CLOISON, 96); c = rentre([tuple(q) for q in C], .30); Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, A_S - K.S_CLOISON], [0, 0, 0, 1.0]])
    p = extrusion(c, -.06, 0, fin="cloison").T(Q); r = rentre(c, .10); s = rentre(c, 1.1)
    p = p + extrusion(r, 0, .10, [s], "primaire_vert").T(Q)
    for x in (-14.5, 0, 14.5):
        h = 13.6 if x else 15.2; b = -18.0 if x else -22.0
        if x == 0:
            p = p + bloc(rect(1.4, h - 12.2, .1, 0, (h + 12.2) / 2), 0, .7, .06, "cloison").T(Q) + bloc(rect(1.4, -9.0 - b, .1, 0, (b - 9.0) / 2), 0, .7, .06, "cloison").T(Q)
        else:
            p = p + bloc(rect(1.4, 6.0, .1, x * .88, -21.0 + 6.0), 0, .7, .06, "cloison").T(Q)
    for y in (12.2, -10.0):
        for x0, x1 in ((-20.8, -.8), (.8, 20.8)):
            p = p + bloc(rect(x1 - x0, 1.2, .1, (x0 + x1) / 2, y), 0, .6, .06, "cloison").T(Q)
    # passages : presse-etoupes
    for x, y, r_ in ((12.4, -3.4, 1.45), (12.0, 12.5, .95), (14.9, 10.7, .92), (9.4, 13.4, .75), (-3.9, 12.7, .8), (2.3, 13.3, .8), (-6.2, -8.6, .65), (12.9, 8.9, .45), (11.8, 8.6, .45), (17.0, -18.9, 1.0), (17.4, -16.6, .95), (18.6, -17.9, .55), (14.6, 5.4, .55), (12.3, -8.0, .42), (-13.5, 6.0, .5), (-9.6, 7.2, .6), (4.4, -11.6, .42), (5.2, -11.6, .42), (3.5, -12.1, .42)):
        p = p + revolution([(0, r_ + .35), (.08, r_ + .35), (.10, r_ + .28), (.10, r_ + .10), (.38, r_ + .04), (.38, r_ - .10)], 24, "inox").T(Q @ tra(x, y))
    P = np.array(r); L = longueur(np.vstack([P, P[:1]])); n = 60
    for i in range(n):
        q, t = au_long(np.vstack([np.c_[P, np.zeros(len(P))], np.r_[P[0], 0][None]]), (i + .5) / n * L[-1]); m = np.array([-t[1], t[0]]); p = p + rivet(.13).T(Q @ tra(q[0] + m[0] * .5, q[1] + m[1] * .5, .10))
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
