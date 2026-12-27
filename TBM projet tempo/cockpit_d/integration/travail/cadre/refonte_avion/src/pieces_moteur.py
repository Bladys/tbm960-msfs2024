# -*- coding: utf-8 -*-
"""Pratt & Whitney Canada PT6E-66XT, d'apres les vues officielles du constructeur. Axes et unites : voir formes.py."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_moteur as K


def bosse(e, th, R0, R1, r, fin, n=20, cone=.05):
    """Bossage cylindrique radial venu de fonderie, entre les rayons R0 et R1."""
    return revolution([(R0, 0), (R0, r + cone * (R1 - R0)), (R1 - .05, r), (R1, r - .05), (R1, 0)], n, fin).T(radial(e, th))


def sur(e, y, R, cote=1):
    """Angle theta d'un point de la vue de profil (hauteur y, rayon R) : cote 1 = gauche de l'avion, -1 = droite."""
    t = math.degrees(math.asin(max(-.999, min(.999, y / R))))
    return t if cote > 0 else 180 - t


def polaire_lobes(R, lobes, n=120):
    """Contour ferme R(theta) avec des lobes [(theta, demi-largeur, hauteur)]."""
    out = []
    for i in range(n):
        t = 360 * i / n; r = R
        for t0, w, h in lobes:
            d = abs((t - t0 + 180) % 360 - 180)
            if d < w:
                r = max(r, R + h * (.5 + .5 * math.cos(math.pi * d / w)) ** .55) if h > 0 else r + h * (.5 + .5 * math.cos(math.pi * d / w))
        out.append(polaire(r, t))
    return out


def disque(contour, e0, e1, trous=(), fin="acier", c=0.0, fin_cote=None):
    """Plaque perpendiculaire a l'axe moteur, contour dans le plan (x, y), de e0 (avant) a e1 (arriere)."""
    if c:
        return bloc(contour, A_E - e1, A_E - e0, c, fin, trous=trous)
    return extrusion(contour, A_E - e1, A_E - e0, trous, fin, fin_cote)


# ================================================================== arbre et reducteur
def arbre_helice():
    t = [cercle(*polaire(2.125, 22.5 + 45 * i), .30, 14) for i in range(8)]
    p = disque(cercle(0, 0, K.R_BRIDE, 72), 0, .53, t, "visserie", c=.05)
    p = p + rev([(-.40, 0), (-.40, 1.28), (-.34, 1.34), (.02, 1.34)], 48, "visserie")                                    # centrage plein, sans alesage : vues officielles de face et de trois quarts
    p = p + couronne(revolution([(0, .27), (.24, .27), (.29, .22), (.29, 0)], 14, "acier_usine"), 2, .01, 2.125, 90)
    return p + rev([(.52, 2.02), (.60, 1.72), (.74, 1.57), (.95, 1.53), (2.06, 1.53)], 48, "acier_usine") + rev([(1.96, 1.52), (2.0, 1.60), (2.10, 1.60)], 48, "acier_poli")


def nez_reducteur():
    """Couvercle du roulement de butee et bride avant du reducteur."""
    f = "fonte_reducteur"
    lob = polaire_lobes(2.44, [(18 + 36 * i, 9.5, .32) for i in range(10)], 160)                                                     # couvercle festonne : une oreille par ecrou
    p = disque(lob, 1.90, 2.80, [cercle(0, 0, 1.64, 48)], f, c=.06) + rev([(1.90, 2.34), (1.84, 2.26), (1.84, 1.86), (1.93, 1.72), (1.93, 1.63)], 64, f)
    p = p + couronne(ecrou(.17, tige_=.05), 10, 1.90, 2.55, 18)
    bride = polaire_lobes(3.52, [(22.5 + 45 * i, 13, .10) for i in range(8)] + [(90, 8, .26)], 160)                                  # bride presque ronde, 8 gros boulons a rondelle
    p = p + disque(bride, 2.76, 3.30, [cercle(0, 0, 2.20, 40)], f, c=.06) + rev([(3.24, 3.0), (3.24, 3.60), (3.29, 3.66), (3.56, 3.66), (3.56, 3.0)], 72, f)
    p = p + couronne(vis12(.33).T(tra(0, 0, .05)) + revolution([(0, .37), (.05, .37), (.05, .1)], 18, "visserie"), 8, 2.76, 3.16, 22.5)
    p = p + bloc(rect(.62, 1.10, .28), 0, .34, .06, f).T(axial(2.80, 2.78, 90))                                                    # languette superieure
    for t in (225, 315):                                                                                                              # semelles des capteurs beta
        p = p + bloc([(2.7, -.82), (3.72, -.82), (3.90, -.64), (3.90, .64), (3.72, .82), (2.7, .82)], A_E - 3.50, A_E - 2.62, .07, f).T(rot("Z", t))
    return p


def carter_reducteur():
    f = "fonte_reducteur"
    p = rev([(3.42, 2.6), (3.42, 3.46), (3.56, 3.58), (3.80, 3.62), (4.6, 3.64), (5.2, 3.68), (5.6, 3.72), (6.05, 3.80), (6.5, 3.90), (6.9, 4.03), (7.3, 4.20), (7.65, 4.40), (7.9, 4.55), (8.1, 4.70), (8.3, 4.87), (8.45, 5.0), (8.6, 5.14), (8.73, 5.28), (8.86, 5.43), (9.0, 5.59), (9.15, 5.78), (9.3, 6.0), (9.5, 6.28), (9.72, 6.52),
             (9.88, 6.58), (9.90, 7.17), (9.98, 7.25), (10.55, 7.25), (10.55, 6.2)], 120, f, seuil=30)
    # Pas de nervures sur les vues officielles : flancs pleins, presque coniques, et une cuvette en croissant derriere chaque plaque laterale (paraboloide d'axe la plaque, qui debouche a 2,9 in de cet axe).
    e = A_E - p.v[:, 2]; R = np.hypot(p.v[:, 0], p.v[:, 1]); u = p.v[:, :2] / np.maximum(R, 1e-9)[:, None]; corps = (e > 3.9) & (e < 9.87)
    flanc = np.interp(e, [3.8, 4.6, 5.2, 5.6, 6.05, 6.5, 6.9, 7.3, 7.65, 8.0, 8.3, 8.6, 8.85, 9.1, 9.3, 9.5, 9.72], [3.62, 3.66, 3.78, 3.92, 4.15, 4.45, 4.76, 5.08, 5.36, 5.63, 5.85, 6.04, 6.18, 6.30, 6.38, 6.45, 6.53]); N = np.where(corps, R + (np.maximum(flanc, R) - R) * u[:, 0]**2 * np.where(u[:, 0] > 0, 1, .55), R)      # a droite, la place du capteur de couple
    for c in (1, -1):
        g = 3.2 + .345 * ((e - 5.95)**2 + .3); b = u[:, 0] * c + .38 * u[:, 1]; d = b * b - 1.38 * u[:, 1]**2 * g; fond = np.where((u[:, 0] * c > 0) & (d > 0) & corps, 2 * g / np.maximum(b + np.sqrt(np.maximum(d, 0)), .05), 99.0); h = np.maximum(.22 - abs(N - fond), 0) / .22; N = np.minimum(N, fond) - h * h * .055
    p.v[:, :2] = u * N[:, None]
    # semelle superieure du regulateur d'helice
    p = p + bloc(rect(3.75, 3.35, .22, 5.65, 0), 2.4, 4.30, .05, f).T(repere((0, 0, A_E), (0, 1, 0), (0, 0, -1)))
    p = p + bloc(rect(.55, .62, .12), 0, .16, .05, f).T(repere(pe(-1.2, 3.86, 3.80), (0, 0, 1), (1, 0, 0))) + bloc(rect(1.05, .55, .25), 0, .12, .05, f).T(repere(pe(.25, 3.72, 3.80), (0, 0, 1), (1, 0, 0)))
    # semelles laterales : fut rond puis platine carree
    for c in (1, -1):
        M = repere(pe(0, .55, 5.95), (c, 0, 0), (0, 0, -1))
        p = p + revolution([(2.0, 0), (2.0, 2.55), (3.55, 2.32), (3.72, 2.20), (3.80, 2.02), (3.80, 0)], 44, f, seuil=50).T(M) + bloc(rect(3.06, 3.06, .42), 4.22, 4.52, .05, f, bas=.05).T(M)
        p = p + bloc(rect(2.52, 2.30, .55), 3.0, 4.30, .05, f).T(M) + somme([revolution([(3.2, .40), (4.30, .36), (4.30, 0)], 14, f).T(tra(x, y)) for x in (-1.15, 1.15) for y in (-1.15, 1.15)]).T(M)
        p = p + somme([bloc(rect(1.05, .62, .30, 0, y), 4.0, 4.52, .02, f) for y in (-1.08, 1.08)]).T(M)
    # bossages : (e, y ou angle, rayon exterieur, rayon)
    for e, th, R1, r in ((9.0, 22, 7.05, .36), (8.4, 134, 6.6, .52), (8.7, 154, 6.55, .42), (6.05, 50, 5.05, .62), (8.6, 205, 6.4, .40), (7.25, 323, 5.35, .58)):
        p = p + bosse(e, th, 3.0, R1, r, f)
    p = p + revolution([(0, 0), (0, .37), (1.35, .33), (1.40, .28), (1.40, .15), (1.1, .15), (1.1, 0)], 18, f).T(repere(pe(*polaire(6.35, 24), 9.95), (0, 0, 1)))      # bossage axial
    p = p + revolution([(0, 0), (0, 1.12), (.42, 1.06), (.48, 1.0), (.48, .78), (.40, .74), (.40, 0)], 32, f).T(repere(pe(*polaire(4.95, 131), 7.55), (*polaire(.62, 131), .78)))  # couvercle rond
    p = p + bloc(adouci([(-.95, -.55), (.95, -.55), (.95, .55), (-.95, .55)], .30), 0, 1.0, .07, f).T(repere(pe(*polaire(4.7, 62), 8.3), (*polaire(.55, 62), .83), (-math.sin(1.08), math.cos(1.08), 0)))
    p = p + bloc(adouci([(-.85, -.5), (.85, -.5), (.85, .5), (-.85, .5)], .28), 0, .9, .07, f).T(repere(pe(*polaire(5.2, 44), 8.5), (*polaire(.55, 44), .83), (-math.sin(.77), math.cos(.77), 0)))
    p = p + bloc(adouci([(-.8, -.5), (.8, -.5), (.8, .5), (-.8, .5)], .28), 0, .8, .07, f).T(repere(pe(*polaire(4.9, 322), 7.6), (*polaire(.7, 322), .71), (-math.sin(-.66), math.cos(-.66), 0)))
    # canal de retour d'huile le long du flanc droit
    p = p + tuyau([pe(-2.2, -4.3, 4.6), pe(-2.6, -5.0, 6.4), pe(-3.2, -5.6, 9.7)], .42, 1.2, 14, f)
    # puisard inferieur : porte l'ecusson et le bouchon detecteur
    c = adouci([(-1.28, -3.0), (-1.28, -6.55), (-.95, -7.0), (1.05, -7.0), (1.30, -6.7), (1.30, -3.0)], [0, .42, .3, .3, .42, 0])
    p = p + disque(c, 3.95, 7.6, (), f, c=.12) + disque(adouci([(-1.62, -2.6), (-1.75, -5.4), (1.75, -5.4), (1.62, -2.6)], .35), 5.0, 9.6, (), f, c=.12)
    p = p + disque(adouci([(-.95, -2.7), (-.98, -3.55), (-.72, -3.86), (-.1, -4.05), (.62, -4.10), (1.10, -3.72), (1.20, -3.3), (1.05, -2.7)], [0, .22, .25, .5, .3, .25, .2, 0]), 3.30, 3.98, (), f, c=.06)
    p = p + revolution([(0, 0), (0, 1.08), (.08, 1.08), (.12, 1.03), (.12, .97), (.07, .94), (.07, 0)], 44, f).T(repere(pe(.06, -5.28, 3.97), (0, 0, 1)))
    p = p + bloc(rect(1.1, .9, .3), 0, .7, .08, f).T(repere(pe(-1.75, -5.15, 5.0), (0, 0, 1), (1, 0, 0))) + bosse(5.4, 270, 6.6, 7.35, .55, f)
    return p


def boulons_bride_a():
    p = couronne(ecrou(.23), 36, 9.90, 6.92, 1.4) + couronne(ecrou(.19, tige_=.02, rondelle=False), 36, 10.93, 7.12, 6.4, "ar")
    return p + couronne(revolution([(0, .12), (.05, .12), (.05, 0)], 10, "fonte_reducteur"), 9, 9.905, 6.78, 16)


def couvercles_lateraux():
    p = Piece()
    for c in (1, -1):
        M = repere(pe(0, .55, 5.95), (c, 0, 0), (0, 0, -1))
        q = bloc(rect(3.10, 3.10, .42), 4.54, 4.86, .06, "anodise_brun") + aux(vis12(.29), [(x, y) for x in (-1.15, 1.15) for y in (-1.15, 1.15)], 4.86) + bloc(rect(3.2, 3.2, .45), 4.50, 4.55, .01, "joint_brun")
        p = p + q.T(M)
    return p


def brides_reducteur():
    """Petites brides, capteurs et raccords montes sur le carter du reducteur."""
    p = Piece()

    def losange(M, l=.62, r=.44, e=.20, fin="visserie", tete="anodise_brun"):
        q = bloc(enveloppe([(0, 0, r), (-l, 0, .20), (l, 0, .20)], 16), 0, e, .03, fin) + aux(ecrou(.17), [(-l, 0), (l, 0)], e)
        return (q + revolution([(e, r * .72), (e + .28, r * .72), (e + .33, r * .62), (e + .33, 0)], 16, tete)).T(M)
    p = p + losange(radial(6.05, 50, 5.05, 65)) + losange(radial(7.25, 323, 5.35, 90)) + losange(radial(8.6, 205, 6.40, 90))
    p = p + losange(repere(pe(*polaire(5.25, 62), 7.42), (*polaire(.55, 62), .83), (-math.sin(1.08), math.cos(1.08), 0))) + losange(repere(pe(*polaire(5.7, 44), 7.72), (*polaire(.55, 44), .83), (-math.sin(.77), math.cos(.77), 0)), tete="acier_usine")
    p = p + losange(repere(pe(*polaire(5.45, 322), 7.02), (*polaire(.7, 322), .71), (-math.sin(-.66), math.cos(-.66), 0)))
    # bride des sondes au pied du regulateur
    p = p + bloc(rect(1.5, .34, .06), 0, .22, .03, "acier_usine").T(radial(9.3, 74, 6.62, 0)) + aux(ecrou(.17), [(-.5, 0), (0, 0), (.5, 0)], .22).T(radial(9.3, 74, 6.62, 0))
    p = p + bosse(9.0, 22, 7.05, 7.16, .22, "visserie", 6) + six_pans(.72, .22, fin="visserie").T(radial(8.7, 154, 6.55))
    return p


def bride_arriere():
    """Bride d'acier entre le reducteur et le conduit d'echappement, avec l'anneau de levage."""
    p = rev([(10.55, 6.3), (10.55, 7.30), (10.60, 7.36), (10.88, 7.36), (10.92, 7.32), (10.92, 6.3)], 90, "acier_sombre")
    p = p + disque([(-1.25, 6.9)] + adouci([(-1.05, 7.35), (-.32, 8.65), (.32, 8.65), (1.05, 7.35)], .24)[1:-1] + [(1.25, 6.9)], 10.62, 10.80, [cercle(0, 8.28, .17, 12)], "acier_sombre")
    return p


def capteurs_beta():
    """Deux capteurs de vitesse et de pas, en regard de l'anneau beta dente."""
    p = Piece()
    for t in (225, 315):
        q = bloc(rect(1.02, 1.10, .30, 4.50, 0), A_E - 1.92, A_E - .82, .06, "nickel", bas=.06)                                                   # tete, a 0,15 in des dents
        q = q + bloc(rect(.80, .92, .12, 4.45, 0), A_E - 2.70, A_E - 1.86, .04, "nickel") + bloc(rect(1.05, .55, .1, 4.0, 0), A_E - 2.62, A_E - 2.05, .05, "peinture_noire")
        q = q + aux(ecrou(.17), [(3.62, -.42), (3.62, .42)], A_E - 2.62) + bloc(rect(.9, 1.3, .15, 3.75, 0), A_E - 2.66, A_E - 2.45, .03, "nickel")
        q = q + connecteur(.36, 1.15, "inox", "gaine_noire", 14, .75).T(repere((4.62, 0, A_E - 2.62), (.42, 0, -.9)))
        p = p + q.T(rot("Z", t))
    return p


def regulateur_helice():
    """PCU : regulateur d'helice et de survitesse, commande par le calculateur."""
    f = "noir_brillant"; H = repere((0, 0, A_E), (0, 1, 0), (0, 0, -1))              # x local = e, y local = -x
    # embase
    p = bloc(adouci([(3.95, -1.72), (7.35, -1.72), (7.35, 1.72), (3.95, 1.72)], .25), 4.32, 5.02, .06, f).T(H)
    p = p + bloc(adouci([(4.40, -1.30), (6.9, -1.30), (7.05, 0), (6.9, 1.30), (4.40, 1.30), (4.25, 0)], .35), 4.9, 6.75, .06, f).T(H)
    for x, y in ((4.35, -1.38), (4.35, 1.38), (6.98, -1.38), (6.98, 1.38)):
        p = p + (ecrou(.27, h=.34, tige_=.12)).T(H @ tra(x, y, 5.02)) + tige(5.0, 5.75, .30, 14, f).T(H @ tra(x + (.0 if x < 5 else 0), y * .62, 0))
    for y in (-.85, .85):
        p = p + tige(4.95, 6.7, .34, 14, f).T(H @ tra(4.35, y)) + tige(4.95, 6.7, .34, 14, f).T(H @ tra(6.95, y))
    # corps principal, profil incline vers l'avant (vue de cote)
    G = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]])      # (e, y) dans le plan, epaisseur suivant x
    corps = adouci([(2.55, 6.42), (2.50, 7.15), (3.15, 8.35), (3.85, 9.02), (4.55, 9.10), (5.05, 8.72), (5.7, 8.80), (6.15, 9.30), (7.35, 9.42), (7.45, 8.9), (7.45, 6.75), (6.9, 6.45), (5.2, 6.30), (3.4, 6.28)], .22)
    p = p + bloc(corps, -2.85, .12, .10, f, bas=.10).T(G)
    p = p + bloc(adouci([(3.05, 6.5), (3.0, 7.35), (3.45, 8.25), (4.05, 8.85), (4.75, 8.95), (5.15, 8.55), (5.7, 8.62), (6.15, 9.12), (7.3, 9.22), (7.35, 6.75), (6.9, 6.45), (5.2, 6.32)], .22), .05, 1.05, .10, f).T(G)
    for e, y, r, x0, x1 in ((3.42, 8.22, .36, -.55, 1.30), (4.35, 8.92, .36, -.30, 1.22), (6.35, 9.10, .34, -2.2, 1.18), (3.0, 6.95, .42, -2.1, -.75)):       # lobes transversaux
        p = p + revolution([(x0, 0), (x0, r - .06), (x0 + .06, r), (x1 - .06, r), (x1, r - .06), (x1, 0)], 18, f).T(repere(pe(0, y, e), (1, 0, 0), (0, 0, -1)))
    p = p + revolution([(0, 0), (0, .42), (.62, .40), (.70, .33), (.70, .24), (.62, .22), (.62, 0)], 22, f).T(repere(pe(1.12, 7.32, 3.15), (0, 0, 1)))                      # embout avant
    for x, y in ((-2.55, 6.85), (-2.55, 8.25), (.42, 7.05), (.42, 8.1)):
        e = 2.62 + max(0, y - 7.15) * .54
        p = p + (revolution([(-.5, .24), (.10, .24), (.10, 0)], 14, f) + chc(.18).T(tra(0, 0, .10))).T(repere(pe(x, y, e), (0, 0, 1)))
    p = p + bloc(rect(1.56, 1.10, .07), 0, .05, .015, "plaque_grise").T(repere(pe(-1.05, 7.78, 2.80), (0, .476, .879), (1, 0, 0)))
    p = p + bloc(adouci([(2.75, 6.5), (3.0, 7.9), (3.7, 8.55), (4.6, 8.6), (5.0, 7.9), (4.7, 6.55)], .25), 1.0, 1.85, .12, f).T(G)
    p = p + bloc(adouci([(3.05, 6.75), (3.22, 7.55), (3.65, 7.9), (4.1, 7.5), (4.0, 6.8)], .2), 1.8, 2.02, .06, f).T(G) + bloc(adouci([(5.1, 6.6), (5.1, 7.4), (5.7, 8.5), (6.3, 8.4), (6.2, 6.6)], .25), 1.0, 1.55, .10, f).T(G)
    # cylindres, bouchons et vis
    X = lambda e, y, x0, c: repere(pe(x0, y, e), (c, 0, 0), (0, 0, -1))
    p = p + revolution([(0, 0), (0, .62), (.72, .60), (.80, .52), (.80, 0)], 26, f).T(X(6.75, 7.75, 1.0, 1)) + revolution([(0, .42), (.10, .42), (.14, .36), (.14, 0)], 6, "visserie").T(X(5.55, 8.25, 1.52, 1))
    for (e, y, r) in ((3.35, 6.72, .16), (4.55, 6.85, .16), (4.05, 8.75, .16), (6.05, 9.05, .16), (7.1, 9.1, .14), (7.1, 7.0, .14)):
        p = p + (revolution([(0, r * 1.9), (.35, r * 1.9), (.38, r * 1.6), (.38, 0)], 14, f) + chc(.18).T(tra(0, 0, .38))).T(X(e, y, .98, 1))
    for e, y in ((3.3, 8.2), (4.6, 8.9)):
        p = p + (revolution([(0, .30), (.9, .30), (.95, .25), (.95, 0)], 14, f) + chc(.18).T(tra(0, 0, .95))).T(repere(pe(-.6, y, e), (0, .75, .66)))
    # deux gros bouchons cote droit de l'avion
    for e, y in ((4.95, 8.55), (6.45, 8.72)):
        p = p + (revolution([(0, .82), (.12, .82), (.16, .76), (.16, 0)], 28, f) + six_pans(1.30, .34, fin="nickel").T(tra(0, 0, .16)) + revolution([(.48, .52), (.53, .48), (.53, 0)], 22, "nickel")).T(X(e, y, -2.83, -1))
    for e, y in ((4.2, 7.2), (5.6, 6.8), (7.15, 7.6), (4.3, 9.0)):
        p = p + chc(.20).T(X(e, y, -2.84, -1))
    # boitier du moteur couple, a l'arriere
    p = p + bloc(rect(2.70, 2.72, .20, 0, 8.05), 0, 1.02, .05, "alu_brut").T(repere(pe(0, 0, 7.40), (0, 0, -1), (-1, 0, 0)))
    p = p + aux(vis12(.20), [(x, 8.05 + y) for x in (-1.08, 1.08) for y in (-1.08, 0, 1.08)], 1.02).T(repere(pe(0, 0, 7.40), (0, 0, -1), (-1, 0, 0)))
    p = p + revolution([(1.0, .98), (1.06, .98), (1.06, .88), (1.62, .88), (1.68, .80), (1.68, 0)], 36, "alu_brut").T(repere(pe(0, 8.05, 7.40), (0, 0, -1)))
    # deux connecteurs electriques cote droit
    for e, y in ((8.05, 7.55), (6.85, 6.95)):
        p = p + bloc(rect(1.05, 1.05, .12), 0, .10, .02, f).T(X(e, y, -2.80, -1)) + connecteur(.48, 1.55, "inox", None, 18).T(X(e, y, -2.90, -1)) + tuyau([pe(-4.40, y, e), pe(-4.95, y - .08, e + .1), pe(-5.35, y - .85, e + .75)], .30, .5, 12, "gaine_noire")
    return p


def capteur_couple():
    """Capteur de pression de couple, sur sa console inox, avec ses deux tuyauteries (cote droit)."""
    x = -6.55; e = 9.05; h = lambda y: pe(x, y, e)
    p = revolution([(0, 0), (0, .30), (.10, .42), (.55, .42), (.60, .50), (3.05, .50), (3.10, .36), (3.45, .36), (3.50, .26), (3.50, 0)], 22, "inox").T(repere(h(-1.55), (0, 1, 0)))
    p = p + revolution([(0, .36), (.06, .52), (1.35, .52), (1.40, .47), (1.40, .60), (1.55, .60), (1.6, .3)], 22, "inox").T(repere(h(-3.05), (0, 1, 0))) + six_pans(.62, .42, fin="inox").T(repere(h(1.95), (0, 1, 0)))
    p = p + revolution([(0, .40), (.5, .36), (.8, .22), (.8, 0)], 14, "gaine_noire").T(repere(h(-3.0), (0, -1, 0)))
    # console : tole ajouree boulonnee sur la bride A
    p = p + extrusion(rect(1.75, 2.85, .16), 0, .09, [rect(.85, 1.15, .16, -.12, .05)[::-1]], "inox").T(repere(pe(-7.12, .30, 10.05), (-.35, 0, .94), (-.94, 0, -.35)))
    p = p + extrusion(rect(1.2, 2.4, .1), 0, .09, fin="inox").T(repere(pe(-6.98, .30, 9.9), (0, 0, 1), (1, 0, 0)))
    for y in (1.35, -.65):
        p = p + collier(h(y), (0, 1, 0), .50, (-.55, 0, -.83), l=.62, lp=.45)
    # tuyauteries inox : prise haute et prise basse sur le carter
    p = p + tuyau([h(2.3), h(2.75), pe(-6.05, 3.35, 8.1), pe(-5.45, 4.15, 7.35), pe(-4.75, 4.55, 7.85), pe(-4.5, 4.62, 9.3)], .115, .38, 9, "inox_poli") + (bloc(enveloppe([(0, 0, .36), (-.62, 0, .20), (.62, 0, .20)], 14), -.5, .16, .03, "inox") + aux(ecrou(.17), [(-.62, 0), (.62, 0)], .16) + revolution([(.1, .24), (.55, .22), (.58, .12)], 10, "inox")).T(repere(pe(-4.5, 4.62, 9.62), (0, 0, 1), (.7, .7, 0))) + raccord(.115, "inox").T(repere(h(2.25), (0, 1, 0)))
    p = p + six_pans(.46, .5, fin="inox").T(repere(pe(-6.05, .45, 8.6), (.55, 0, .83))) + tuyau([pe(-6.0, .45, 8.5), pe(-5.62, .45, 7.55), pe(-5.4, .0, 6.75), pe(-5.35, -.9, 6.85), pe(-5.15, -1.35, 7.9), pe(-5.0, -1.45, 8.6)], .115, .40, 9, "inox_poli")
    p = p + six_pans(.46, .4, fin="inox").T(repere(pe(-5.05, -1.42, 8.45), (.3, 0, -.95)))
    return p


def detecteur_limaille():
    """Bouchon magnetique detecteur de limaille sous le reducteur."""
    M = repere(pe(0, -7.30, 5.4), (0, -1, 0))
    return six_pans(.95, .34, fin="inox").T(M) + revolution([(.34, .30), (.42, .42), (1.25, .42), (1.30, .36), (1.30, .30), (1.42, .30), (1.42, 0)], 20, "inox").T(M) + revolution([(1.40, .22), (1.75, .20), (1.82, .12), (1.82, 0)], 12, "gaine_noire").T(M)


# ================================================================== echappement et generateur de gaz
def conduit():
    """Conduit d'echappement noir mat, deux sorties laterales ; solide creux obtenu par operations booleennes."""
    f = "noir_mat"; KW = dict(souder=0); N = 84
    ext = objet(rev([(10.92, 0), (10.92, 6.95), (12.6, 7.18), (17.0, 7.86), (21.0, 8.50), (23.7, 8.92), (23.7, 0)], N, f), "CONDUIT", **KW)
    aj, ret = [], []
    for c in (1, -1):
        M = repere(pe(0, K.Y_PORT, K.E_PORT), (c, 0, 0), (0, 0, -1))
        aj.append(objet(revolution([(2.0, 0), (2.0, 5.35), (6.2, 5.05), (7.7, 4.78), (9.08, 4.60), (9.08, 5.15), (9.12, 5.20), (9.28, 5.20), (9.30, 5.18), (9.30, 0)], 72, f, seuil=25).T(M), "port", **KW))
        ret.append(objet(tige(3.0, 9.6, K.R_PORT, 72, f, .0).T(M), "alesage", **KW))
        ret += [objet(tige(9.0, 9.5, .15, 12, f, 0).T(M @ tra(*polaire(4.86, 15 + 30 * i))), "trou", **KW) for i in range(12)]
    ret.append(objet(rev([(11.0, 0), (11.0, 6.80), (12.6, 7.05), (17.0, 7.73), (21.0, 8.37), (24.0, 8.84), (24.0, 0)], N, f), "dedans", **KW))
    booleen(ext, aj, "UNION"); booleen(ext, ret); jette(*(aj + ret)); nettoie(ext, .4, lisse=32)
    return ext


def cone_interne():
    """Cone interieur du conduit et sortie de turbine de puissance, visibles par les sorties d'echappement."""
    f = "acier_chaud"
    p = rev([(11.05, 2.2), (12.5, 2.35), (15.5, 2.9), (18.5, 3.75), (20.6, 4.5), (21.8, 4.75), (21.8, 0)], 48, f) + rev([(20.4, 8.25), (21.9, 7.35), (23.6, 7.30)], 60, f)
    for c in ([(11.1, 2.1), (11.1, 6.75), (17.0, 7.68), (20.3, 8.18), (20.3, 4.3), (15.5, 2.8)],):                                                    # separation des deux sorties
        q = extrusion(c, -.06, .06, fin=f).T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]])); p = p + q + q.T(rot("Z", 180))
    for i in range(30):                                                                                                                              # aubes de la turbine de puissance
        a = pol(4.7, 12 * i, 22.3); b = pol(7.28, 12 * i + 1.5, 22.3)
        c = [(-.42, .02), (-.1, .13), (.30, .10), (.55, -.10), (.28, -.02), (-.1, .02)]; ax = norme(np.subtract(b, a)); M = repere(a, ax, (0, 0, 1))
        p = p + extrusion(c, 0, float(np.linalg.norm(np.subtract(b, a))), fin="acier_aube").T(M @ rot("Z", 28))
    return p


def ferrures_conduit():
    """Platine superieure et tube coude au dessus du conduit."""
    M = repere(pe(0, 7.32, 13.55), (0, .988, .152), (0, .152, -.988))
    p = bloc(rect(2.75, 3.4, .06), -.12, .30, .04, "inox").T(M) + extrusion(rect(3.05, 3.55, .05), -.15, -.08, fin="inox").T(M) + aux(vis12(.23), [(-1.05, -1.3), (-1.05, 0), (-1.05, 1.3), (1.05, -1.3), (1.05, 0), (1.05, 1.3)], .30).T(M)
    p = p + tuyau([pe(-1.5, 8.05, 21.0), pe(-1.65, 9.25, 21.25), pe(-1.9, 9.42, 23.2), pe(-3.3, 8.95, 23.6), pe(-5.2, 7.75, 23.5)], .15, .42, 10, "inox_poli") + bloc(rect(.75, 1.25, .1), 0, .30, .04, "inox").T(radial(20.95, 100, 8.35)) + aux(ecrou(.18), [(0, -.42), (0, .42)], .30).T(radial(20.95, 100, 8.35))
    return p


def bride_c():
    """Bride C : separation entre section de puissance et generateur de gaz, 60 boulons."""
    p = rev([(23.62, 8.7), (23.62, 9.32), (23.66, 9.36), (23.98, 9.36)], 96, "noir_mat") + rev([(23.98, 9.36), (23.98, K.R_BRIDE_C - .04), (24.02, K.R_BRIDE_C), (24.36, K.R_BRIDE_C), (24.40, 9.44), (24.40, 9.0)], 96, "acier_sombre")
    p = p + couronne(ecrou(.17, tige_=.15, n=8), 60, 23.62, 9.16, 2) + couronne(revolution([(0, .15), (.10, .15), (.10, 0)], 6, "acier_sombre"), 60, 24.40, 9.22, 2, "ar")
    for i in range(24):                                                                                                                              # languettes de l'ecran thermique
        p = p + boite((9.02, 9.14), (-.62, .62), (A_E - 25.05, A_E - 24.38), "acier_sombre").T(rot("Z", 15 * i + 5))
    return p


def carter_gaz():
    f = "acier_sombre"
    e1, e2 = K.E_ECRANS[:2]
    p = rev([(24.38, 8.95), (24.50, 9.03), (24.9, 9.06), (e1 - .80, 9.06), (e1 - .70, 9.12), (e1 - .20, 9.12), (e1 - .10, 9.06), (e1 - .10, 8.6)], 96, f)
    p = p + rev([(e1 - .15, 9.0), (34.45, 9.0)], 96, f) + rev([(37.25, 8.98), (37.6, 8.90), (e2 - .15, 8.80)], 96, f)
    for e, th in ((K.E_INJECTEURS - .65, -2), (K.E_INJECTEURS - .80, 182), (K.E_INJECTEURS - .50, 219)):                                             # bossages d'allumeurs et de sonde
        p = p + bosse(e, th, 8.8, 9.42, .52, f, 24)
    p = p + somme([boite((9.05, 9.10), (-.03, .03), (A_E - e1 + .85, A_E - 24.5), f).T(rot("Z", t)) for t in (97, 277)])                                # cordons de soudure
    return p


def injecteurs():
    """14 injecteurs avec leurs brides et la double rampe de carburant."""
    p = Piece(); t = Piece()
    c = enveloppe([(-.98, -.10, .22), (.98, -.10, .22), (-.18, .92, .20), (.18, .92, .20), (0, -.72, .30)], 14)
    q = bloc(c, .02, .16, .03, "nickel") + aux(ecrou(.17), [(-.96, -.10), (.96, -.10)], .16)
    q = q + bloc(rect(1.02, .78, .12, 0, .10), .10, .86, .07, "nickel") + bloc(rect(.70, 1.05, .10, 0, -.45), .10, .62, .06, "nickel")
    for x in (-.22, .22):
        q = q + revolution([(-1.02, 0), (-1.02, .20), (-.35, .22), (-.30, .26), (.42, .26), (.46, .22), (.86, .21), (.90, .17), (.90, 0)], 14, "nickel").T(repere((x, 0, .60), (0, 1, 0)))
    for th in K.TH_INJECTEURS:
        p = p + q.T(radial(K.E_INJECTEURS, th, 9.05))
        for x in (-.22, .22):
            A = (radial(K.E_INJECTEURS, th, 9.05) @ np.array([x, .82, .60, 1]))[:3]; B = (radial(K.E_INJECTEURS, th + 360 / 14, 9.05) @ np.array([x, -.95, .60, 1]))[:3]
            t = t + balaye([A, B], .105, 10, "acier_sombre", bouts=False) + tube(-.10, .10, .10, .155, 10, "acier_sombre").T(repere(A + (B - A) * .1, B - A)) + tube(-.10, .10, .10, .155, 10, "acier_sombre").T(repere(B + (A - B) * .1, B - A))
    return p, t


def allumeurs():
    """Deux allumeurs, une sonde obturee."""
    p = Piece()
    for th, s_ in ((-2, 1), (219, -1)):
        M = radial(K.E_INJECTEURS - (.65 if th < 0 else .50), th, 9.42)
        p = p + (six_pans(.80, .34, fin="inox") + revolution([(.34, .30), (.45, .42), (.80, .42), (.86, .34), (.86, 0)], 20, "inox")).T(M)
        a = lambda x, y, z: (M @ np.array([x, y, z, 1]))[:3]
        p = p + tuyau([a(0, 0, .75), a(0, 0, 1.18), a(-.55, -.45 * s_, 1.32)], .20, .30, 12, "inox") + tuyau([a(-.45, -.37 * s_, 1.30), a(-.95, -.95 * s_, 1.38)], .235, .3, 12, "gaine_noire")
    M = radial(K.E_INJECTEURS - .80, 182, 9.42)
    return p + revolution([(0, .62), (.12, .62), (.12, .50), (.40, .50)], 24, "acier_sombre").T(M) + six_pans(.78, .42, fin="nickel").T(M @ tra(0, 0, .2))


# ================================================================== cloisons, anneau de fixation, compresseur
# Contours (x, y) des grands ecrans de tole. [P] flanc gauche et dessus : vue officielle trois quarts, camera calee (3 px) ; flanc droit : vue officielle droite (a 0,4 in pres) ;
# bas de l'ecran 1 entre x = 1 et 8, cache par les tubes sur toutes les vues : raccorde [E].
ECRAN_1 = [(9.39, -6.2), (9.47, -3.5), (9.57, -.2), (9.65, 2.2), (9.73, 4.4), (9.66, 5.6), (9.24, 6.45), (8.3, 7.65), (7.3, 8.65), (6.2, 9.45), (5.0, 9.85), (3.4, 9.95), (0, 10.0), (-3.4, 10.05), (-6.3, 10.0), (-7.5, 9.55), (-8.6, 8.5), (-10.0, 6.4), (-10.8, 4.3), (-11.1, 2.0),
           (-11.05, -.2), (-10.7, -1.9), (-9.85, -3.0), (-9.25, -4.0), (-9.0, -5.2), (-8.85, -6.4), (-8.2, -7.4), (-6.9, -8.5), (-5.6, -9.35), (-3.7, -10.05), (-1.4, -10.50), (.9, -10.45), (3.0, -9.95), (5.2, -9.55), (6.8, -9.1), (8.05, -8.1), (8.85, -7.2)]
ECRAN_2 = [(-38.5, 10.75), (-37, 11.10), (-35, 11.2), (-20, 11.2), (0, 11.25), (10, 11.3), (30, 11.22), (50, 11.17), (64, 11.1), (78, 11.08), (90, 11.03), (112, 10.95), (150, 11.1), (180, 11.2), (200, 11.12), (209, 11.05), (213.5, 10.85), (216, 10.45)]      # (angle, rayon) du bord exterieur ; ouvert en bas
ECRAN_3 = [(9.46, -6.77), (9.74, -4.6), (10.12, -2.86), (10.32, -1.0), (10.38, .45), (10.28, 2.2), (9.97, 3.7), (9.95, 5.27), (9.77, 6.25), (9.2, 7.15), (7.87, 8.04), (6.24, 8.75), (4.19, 9.55), (2.31, 10.03), (.4, 10.06), (-2.0, 10.02), (-3.9, 9.9), (-5.5, 9.5), (-6.7, 8.65),
           (-8.45, 6.85), (-9.9, 5.1), (-10.45, 3.4), (-10.5, 1.8), (-10.45, -.65), (-10.3, -3.1), (-10.0, -5.5), (-9.3, -7.1), (-8.3, -8.3), (-6.7, -9.0), (-4.55, -9.3), (-2.65, -9.45), (0, -9.4), (2.2, -9.75), (4.3, -10.25), (6.33, -10.29), (8.18, -9.45), (9.13, -8.52)]
_LIGNES = []


def dedans(q, C):
    """Point a l'interieur d'un contour ferme."""
    x, y = q; d = False
    for (a, b), (c, e) in zip(C, [C[-1]] + list(C[:-1])):
        if (b > y) != (e > y) and x < (c - a) * (y - b) / (e - b) + a:
            d = not d
    return d


def traversees(e, jeu=.14):
    """Tubes et cables qui coupent le plan e : enveloppe de chaque section, relevee sur son maillage et elargie de jeu. Les sections voisines sont reunies."""
    if not _LIGNES:
        _LIGNES.extend([tubes_huile(), tubes_droite(), vanne_decharge(), harnais()[0]])
    out = []
    for p in _LIGNES:
        z = np.asarray(p.v)[:, 2] - (A_E - e); lien = {}; vu = set()
        for f in p.f:
            c = [(min(i, j), max(i, j)) for i, j in zip(f, f[1:] + f[:1]) if (z[i] > 0) != (z[j] > 0)]
            for a, b in zip(c[::2], c[1::2]):
                lien.setdefault(a, []).append(b); lien.setdefault(b, []).append(a)
        for a in lien:
            if a in vu:
                continue
            pile = [a]; lot = []; vu.add(a)
            while pile:
                k = pile.pop(); lot.append(k)
                for b in lien[k]:
                    if b not in vu:
                        vu.add(b); pile.append(b)
            out.append(enveloppe([(*(p.v[i] + (p.v[j] - p.v[i]) * (z[i] / (z[i] - z[j])))[:2], jeu) for i, j in lot], 6))
    i = 0
    while i < len(out):
        j = next((k for k in range(len(out)) if k != i and any(dedans(q, out[i]) for q in out[k])), None)
        if j is None:
            i += 1
        else:
            out[i] = enveloppe([(*q, 0) for q in out[i] + out[j]], 1); out.pop(j); i = 0
    return out


def entaille(C, H):
    """Contour C ouvert par un passage convexe H qui deborde de la tole."""
    P = [tuple(np.array(a) + (np.array(b) - np.array(a)) * k / n) for a, b in zip(C, C[1:] + C[:1]) for n in [max(1, math.ceil(math.dist(a, b) / .06))] for k in range(n)]; d = [dedans(q, H) for q in P]
    if True not in d or False not in d:
        return C
    i = next(k for k in range(len(P)) if d[k - 1] and not d[k]); P = P[i:] + P[:i]; d = d[i:] + d[:i]; P = P[:d.index(True)]
    h = [dedans(q, C) for q in H]; j = next((k for k in range(len(H)) if h[k] and not h[k - 1]), 0); H = [q for q in H[j:] + H[:j] if dedans(q, C)]
    if H and math.dist(H[0], P[-1]) > math.dist(H[-1], P[-1]):
        H = H[::-1]
    P = P + H; return [q for k, q in enumerate(P) if abs(np.cross(np.subtract(q, P[k - 1]), np.subtract(P[(k + 1) % len(P)], q))) > 2e-5]


def cloison(e, contour, r_int, nb, r_b, fin="noir_satin", ep=.07, t_ar=.10):
    """Ecran de tole : contour, petits trous du bord, passages des tubes et cables avec leur bague, vis de la corniere des deux cotes."""
    C = [tuple(q) for q in contour]; tr = [cercle(0, 0, r_int, 72)]; T_ = []; B = []
    for H in traversees(e):
        d = [dedans(q, C) for q in H]
        if all(d) and min(math.hypot(*q) for q in H) > r_int:
            T_.append(H)
        elif any(d):
            C = entaille(C, H); B.append(H)
    R_ = np.array(rentre(contour, .33)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([R_, R_[:1]]), axis=0), axis=1))]; n = round(L[-1] / 2.6)
    for k in range(n):                                                                                                       # trous d'attache des joints du capotage, tous les 2,6 in
        i = int(np.searchsorted(L, L[-1] * (k + .5) / n)) - 1; q = R_[i] + (R_[(i + 1) % len(R_)] - R_[i]) * (L[-1] * (k + .5) / n - L[i]) / (L[i + 1] - L[i])
        if math.hypot(*q) > r_b + .4 and min([math.dist(q, h) for H in T_ + B for h in H] or [9]) > .3:
            tr.append(cercle(*q, .085, 8))
    p = disque(C, e, e + ep, tr + T_, fin)
    for H in T_:                                                                                                             # bagues de caoutchouc
        p = p + disque(enveloppe([(*q, .08) for q in H], 6), e - .06, e + ep + .06, [rentre(H, .06)], "gaine_noire")
    return p + couronne(ecrou(.17, tige_=max(t_ar, .04), n=8), nb, e, r_b, 3) + couronne(ecrou(.17, tige_=t_ar, n=8, rondelle=t_ar > .05), nb, e + ep, r_b, 3, "ar")


def cloison_1():
    e = K.E_ECRANS[0]
    return cloison(e, courbe(ECRAN_1, 2), 9.0, 24, 9.22, t_ar=.02) + rev([(e - .10, 9.0), (e - .10, 9.12), (e + .01, 9.16)], 90, "noir_satin")


def cloison_2():
    e = K.E_ECRANS[1]; A, R = zip(*ECRAN_2)
    c = [polaire(float(np.interp(a, A, R)), a) for a in sorted({*A, *np.arange(-32, 208, 4.0).tolist()})] + [polaire(9.10, a) for a in range(221, 320, 6)]            # en bas, il ne reste que la couronne boulonnee
    return cloison(e, c, 8.62, 24, 8.82) + rev([(e - .20, 8.6), (e - .20, 8.92), (e - .01, 8.95)], 90, "noir_satin")


def cloison_3():
    c = [tuple(np.array(q) * min(1, K.R_ECRAN_3 / math.hypot(*q))) for q in courbe(ECRAN_3, 2)]                               # rogne dans la virole du plenum
    return cloison(K.E_ECRANS[2], c, 8.3, 20, 9.22)


def anneau_fixation():
    """Anneau usine qui recoit le bati moteur : poches, percages et bossage quatre vis de chaque cote."""
    f = "anodise_noir"; KW = dict(souder=0); e0, e1 = K.E_ANNEAU; em = (e0 + e1) / 2; R = K.R_ANNEAU
    o = objet(rev([(e0, 8.98), (e0, R - .08), (e0 + .08, R), (e1 - .08, R), (e1, R - .08), (e1, 8.98)], 120, f, ferme=True), "ANNEAU", **KW); ret = []
    P = lambda piece, th, y: piece.T(radial(em, th + math.degrees(y / R), 0))
    for th in (-2, 178):
        for y in (4.95, 3.75, -4.95, -3.75):
            ret.append(objet(P(tige(9.15, 10.2, .50, 22, f, 0), th, y).T(tra(0, 0, .15 if abs(y) > 4 else -.15)), "rond", **KW))
        for y in (5.9, -5.9):
            ret.append(objet(P(tige(9.15, 10.2, .46, 22, f, 0), th, y).T(tra(0, 0, .22)), "rond", **KW))
        for y in (4.6, -4.6):
            ret.append(objet(P(extrusion(rect(.42, 1.35, .20), 9.25, 10.2, fin=f), th, y).T(tra(0, 0, .98)), "lumiere", **KW))
        for y in (6.6, -6.6, 2.95, -2.95):
            for x in (-.95, .95):
                ret.append(objet(P(tige(9.3, 10.2, .15, 12, f, 0), th, y).T(tra(0, 0, x)), "vis", **KW))
        for y in (1.92, -1.92):                                                                                                                         # gorges cylindriques
            ret.append(objet(tige(-1.12, 1.12, .84, 30, f, 0).T(repere(pol(9.98, th + math.degrees(y / R), em), (0, 0, 1))), "gorge", **KW))
    for th in (58, 122):
        ret.append(objet(P(extrusion(rect(2.1, 2.6, .10), 9.38, 10.2, fin=f), th, 0), "poche", **KW))
        ret += [objet(P(tige(9.2, 10.2, .20, 12, f, 0), th, y).T(tra(0, 0, x)), "vis", **KW) for x in (-.7, .7) for y in (-.9, .9)]
    for t in ret:
        t.data.materials.clear(); t.data.materials.append(matiere("alu_noir_fond"))
    booleen(o, ret); jette(*ret); nettoie(o, .4)
    return o


def vis_anneau():
    p = Piece(); em = sum(K.E_ANNEAU) / 2
    for th in (-2, 178):
        for y in (-.75, .75):
            for x in (-.75, .75):
                p = p + (ecrou(.24, tige_=.05) + revolution([(-.02, .36), (.04, .36), (.04, .1)], 16, "visserie")).T(radial(em, th + math.degrees(y / K.R_ANNEAU), K.R_ANNEAU) @ tra(x, 0, 0))
    return p


def carter_compresseur():
    f = "acier_sombre"
    a = K.E_ECRANS[1] - .15; b = K.E_JOINT_AV[0]                                                                              # de l'ecran 2 au joint bleu avant
    p = rev([(a, 8.80), (a + .75, 8.74), (a + 1.8, 8.48), (a + 3.1, 8.10), (b - .95, 7.62), (b - .70, 7.55), (b - .65, 8.0), (b - .59, 8.05), (b - .33, 8.05), (b - .29, 8.0), (b - .29, 7.0)], 90, f)
    p = p + rev([(b - .33, 7.0), (b - .33, 8.22), (b - .05, 8.22), (b - .01, 8.18), (b - .01, 7.0)], 90, "noir_satin")
    return p + couronne(ecrou(.17, tige_=.12, n=8), 24, b - .65, 7.80, 4) + bosse(K.E_P3, 90, 7.5, 8.75, .92, f, 30) + bosse(K.E_VANNE, 180, 7.0, 8.35, 2.28, f, 44, 0)


def bossage_p3():
    """Prise d'air P3 superieure, obturee : elle alimente la commande du moteur."""
    M = radial(K.E_P3, 90, 0)
    p = extrusion(rect(2.15, 2.0, .35), 8.72, 8.98, fin="acier_sombre").T(M) + bloc(rect(2.15, 2.0, .35), 9.0, 9.38, .04, "acier_sombre").T(M)
    return p + aux(vis12(.23), [(x, y) for x in (-.80, .80) for y in (-.72, .72)], 9.38).T(M) + aux(ecrou(.2, tige_=.02).T(rot("X", 180)), [(x, y) for x in (-.80, .80) for y in (-.72, .72)], 8.72).T(M)


def vanne_decharge():
    """Vanne de decharge du compresseur, cote droit, avec sa tuyauterie de commande."""
    M = radial(K.E_VANNE, 180, 0); f = "alu_brut"
    p = revolution([(8.33, 0), (8.33, 2.34), (8.50, 2.36), (8.54, 2.32), (8.54, 2.16)], 48, "noir_satin").T(M)
    p = p + revolution([(8.50, 2.18), (8.66, 2.18), (8.72, 2.12), (8.72, 1.55), (8.68, 1.45), (8.40, 1.10), (8.34, .8), (8.34, .30), (8.62, .26), (8.62, 0)], 48, f, seuil=50).T(M)
    p = p + aux(vis12(.20), [polaire(1.78, a) for a in (45, 135, 225, 315)], 8.72).T(M) + bloc(rect(.55, 1.75, .25, 0, .62), 8.70, 8.84, .03, "inox").T(M) + vis12(.26).T(M @ tra(0, 0, 8.84))
    # raccord et petit tube inox jusqu'a la sortie du compresseur
    x = -8.95; e = K.E_VANNE + 1.05; i = K.E_INJECTEURS
    p = p + six_pans(.5, .6, fin="inox").T(repere(pe(x, 1.75, e - .15), (0, 0, -1))) + revolution([(0, 0), (0, .22), (.75, .22), (.8, .17), (.8, 0)], 12, "inox").T(repere(pe(x, 1.05, e), (0, 1, 0)))
    p = p + tuyau([pe(x, 1.7, e), pe(x, 3.6, e - .05), pol(9.6, 143, 41.2), pol(9.85, 138, 39.6), pol(9.9, 137, 37.4), pol(9.78, 137, 33.0), pol(9.95, 138, 31.2), pol(10.15, 141, i + 1.05), pol(10.18, 145, i - .15), pol(9.95, 150.5, i - 1.0), pol(9.15, 153, i - 1.3)], .15, .6, 10, "inox_poli")
    p = p + (bloc(enveloppe([(0, 0, .34), (-.62, 0, .19), (.62, 0, .19)], 14), 0, .16, .03, "inox") + aux(ecrou(.17), [(-.62, 0), (.62, 0)], .16)).T(radial(i - 1.3, 153, 9.05, 60))
    return p


# ================================================================== entree d'air du moteur
def joints_bleus():
    f = "silicone_bleu"
    e, g = K.E_JOINT_AV; h, i = K.E_JOINT_AR
    a = rev([(e, 8.15), (e, 8.84), (e + .08, 9.00), (e + .24, 9.09), (e + .42, 9.06), (e + .56, 8.94), (g - .10, 8.68), (g, 8.55), (g, 8.25)], 96, f, seuil=60, repet=4)
    b = rev([(h, 8.25), (h, 8.52), (h + .12, 8.64), (h + .42, 8.90), (h + .60, 9.02), (i - .08, 9.02), (i, 8.90), (i, 8.2)], 96, f, seuil=60, repet=4)
    return a, b


def grille():
    """Tamis inox : cylindre a texture ajouree, maille de 0,22 in."""
    n = 96; e0, e1 = K.E_GRILLE; V, F, UV = [], [], []; R = K.R_GRILLE; u = 2 * math.pi * R
    for i in range(n):
        t = 360 * i / n; V += [pol(R, t, e0), pol(R, t, e1)]
    for i in range(n):
        j = (i + 1) % n; F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1)); a, b = u * i / n, u * (i + 1) / n; UV.append([(a, 0), (b, 0), (b, e1 - e0), (a, e1 - e0)])
    return Piece().ajoute(V, F, UV, "grille")


def entree_air():
    """Carter d'entree d'air derriere le tamis : levres, moyeu, bras et premier etage du compresseur axial."""
    f = "acier_sombre"
    a, b = K.E_GRILLE
    p = rev([(a - .70, 8.2), (a + .02, 8.35), (a + .14, 8.10), (a + .08, 7.4), (a - .20, 6.5), (a - .60, 5.9), (a - .90, 5.75)], 72, f, seuil=50) + rev([(b - .12, 8.30), (b - .27, 7.9), (b - .62, 6.6), (b - 1.35, 5.0), (b - 2.5, 3.9), (b - 3.75, 3.35), (b - 4.87, 3.2)], 60, f, seuil=50)
    for i in range(6):
        c = [(a + .10, 8.1), (b - .20, 8.15), (b - .62, 6.5), (b - 1.45, 4.9), (b - 2.5, 3.8), (b - 3.5, 3.45), (a - .20, 6.3)]
        q = extrusion(c, -.10, .10, fin=f).T(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]]))
        p = p + q.T(rot("Z", 30 + 60 * i))
    for i in range(20):
        a, b = pol(3.2, 18 * i, K.E_GRILLE[0] - .85), pol(5.78, 18 * i + 4, K.E_GRILLE[0] - .85); M = repere(a, np.subtract(b, a), (0, 0, 1)) @ rot("Z", 48)
        p = p + extrusion([(-.75, .03), (0, .09), (.75, .02), (.75, -.02), (0, .0), (-.75, -.02)], 0, float(np.linalg.norm(np.subtract(b, a))), fin="acier_aube").T(M)
    return p


# ================================================================== reservoir d'huile et boitier d'accessoires
def reservoir():
    f = "alu_sable"; R = K.R_RESERVOIR; e0, e1 = K.E_RESERVOIR; ev = K.E_VOYANT                                             # gris clair autour du voyant sur la video
    p = rev([(e0, 7.9), (e0, R - .12), (e0 + .15, R), (e1, R), (e1 + .05, R + .22), (e1 + .12, R + .28), (e1 + .42, R + .28), (e1 + .48, R + .22), (e1 + .48, 7.6)], 96, f)
    p = p + couronne(ecrou(.17, tige_=.12, n=8), 28, e1 + .48, R + .06, 5, "ar")
    p = p + disque([(-1.3, 8.4)] + adouci([(-1.0, 8.9), (-.35, 10.25), (.35, 10.25), (1.0, 8.9)], .26)[1:-1] + [(1.3, 8.4)], e1 + .15, e1 + .35, [cercle(0, 9.85, .18, 12)], f)              # anneau de levage arriere
    # plage plane du voyant jusqu'a la bride, avec ses trois bourrelets de fonderie, et platines du cote droit
    M = radial(ev, K.TH_VOYANT); z = 8.86; b = np.array([(1.18, 1.9, z), (1.18, -2.43, z)] + [(*polaire(1.18, -a) + np.array([0, -2.43]), z) for a in range(15, 166, 15)] + [(-1.18, -2.43, z), (-1.18, -1.7, z)])
    p = p + bloc(rect(3.16, 7.3, 1.10, .40, -.20), 7.5, z, .06, f).T(M) + balaye(b, .10, 10, f).T(M) + balaye(coude([(1.48, 1.9, z), (1.48, -3.05, z), (1.84, -3.05, z), (1.84, 1.9, z)], .17), .10, 10, f).T(M) + bosse(ev - .10, -13, 8.0, 8.78, .40, f)
    p = p + extrusion(rect(3.15, 4.15, .30), 8.35, 8.80, fin=f).T(radial(ev + .10, 171)) + extrusion(rect(3.05, 3.05, .35), 8.3, 9.0, fin=f).T(radial(ev + .30, 196))
    for a in (60, 72, 84, 104, 116, 236, 250, 290, 304):
        p = p + boite((8.55, 8.82), (-.09, .09), (A_E - e1, A_E - e0 - .20), f).T(rot("Z", a))
    return p


def voyant():
    """Voyant de niveau d'huile, cote gauche : lisere clair, filet noir, plaque rouge, verte puis rouge, fente noire au milieu et huit vis. [V] haut, milieu et pointe du bas ; [P] limite basse du vert."""
    M = radial(K.E_VOYANT, K.TH_VOYANT, 8.87); r = .675; h0, h1 = -2.43, 2.43; g, d = .115, (-2.30, 2.20); v0, v1 = -1.95, 1.50          # x vers l'arriere, y vers le haut du moteur
    stade = lambda q, n=26: enveloppe([(0, h0, q), (0, h1, q)], n)
    p = bloc(stade(.94), 0, .07, .03, "primaire_vert") + bloc(stade(.80), .06, .115, .02, "noir_satin") + extrusion(rect(2 * g + .06, d[1] - d[0], .02, 0, (d[0] + d[1]) / 2), .10, .125, fin="noir_brillant")
    arc = [polaire(r, a) for a in range(12, 180, 12)]
    haut = [(r, v1), (r, h1)] + [(x, h1 + y) for x, y in arc] + [(-r, h1), (-r, v1), (-g, v1), (-g, d[1]), (g, d[1]), (g, v1)]
    bas = [(-r, v0), (-r, h0)] + [(-x, h0 - y) for x, y in arc] + [(r, h0), (r, v0), (g, v0), (g, d[0]), (-g, d[0]), (-g, v0)]
    p = p + bloc(haut, .11, .16, .015, "rouge_vif") + bloc(bas, .11, .16, .015, "rouge_vif") + somme([bloc([(a, v0), (b, v0), (b, v1), (a, v1)], .11, .16, .015, "vert_voyant") for a, b in ((-r, -g), (g, r))])
    p = p + aux(ecrou(.17, tige_=.05) + revolution([(0, .24), (.03, .24), (.03, .1)], 14, "visserie"), [(-.45, 1.40), (.45, 1.40), (-.47, -.10), (.47, -.10), (-.45, -1.55), (.45, -1.55), (0, 2.80), (0, -2.80)], .16)
    return (p + aux(revolution([(0, .045), (.015, .045), (.025, 0)], 8, "inox"), [(-.58, .55), (.58, .55), (-.58, -.92), (.58, -.92)], .16)).T(M)


def platines_droites():
    N = radial(K.E_VOYANT + .10, 171); p = bloc(rect(2.85, 3.85, .28), 8.82, 8.95, .03, "anodise_gris").T(N) + aux(vis12(.17), [(x, y) for x in (-1.2, 1.2) for y in (-1.65, -.35, 1.65)], 8.95).T(N)
    M = radial(K.E_VOYANT + .30, 196)
    p = p + bloc(rect(2.85, 2.85, .32), 9.0, 9.22, .04, "noir_satin").T(M) + revolution([(9.2, 1.32), (9.38, 1.32), (9.44, 1.26), (9.44, 0)], 36, "noir_satin").T(M) + aux(vis12(.24), [(x, y) for x in (-1.13, 1.13) for y in (-1.13, 1.13)], 9.22).T(M)
    return p + aux(revolution([(9.43, .20), (9.50, .20), (9.50, 0)], 14, "noir_satin"), [(0, .75), (-.65, -.4), (.65, -.4)]).T(M)


def bouchon_huile():
    """Goulotte de remplissage d'huile avec jauge et bouchon."""
    a = np.array(pe(3.55, 5.55, 57.8)); d = norme((.42, .80, -.42)); M = repere(a, d)
    p = revolution([(-.6, .95), (.35, .74), (1.05, .70), (1.08, .78), (1.22, .78)], 28, "fonte_sombre").T(M)
    p = p + revolution([(1.20, .60), (1.20, .74), (1.42, .76), (1.46, .94), (2.05, .96), (2.12, .90), (2.12, 0)], 32, "alu_brut", seuil=25).T(M)
    return p + extrusion(rect(1.75, .30, .1), 2.10, 2.42, fin="alu_brut").T(M) + tige(-.5, .5, .08, 8, "inox").T(M @ tra(0, 0, 2.28) @ rot("X", 90))


def boitier_accessoires():
    """AGB : couvercle de fonderie arriere, semelles d'accessoires."""
    f = "fonte_sombre"
    b = K.E_RESERVOIR[1] + .45                                                                                               # contre la bride arriere du reservoir ; carter allonge jusqu'a la face arriere, restee en place
    p = rev([(b - .05, 8.62), (b + .25, 8.55), (b + .35, 8.25), (b + .55, 8.05), (56.0, 7.82), (57.4, 7.35), (58.1, 6.90), (58.55, 6.30), (59.05, 5.7), (59.42, 5.4), (59.50, 5.2), (59.50, 0)], 72, f)
    # grande semelle ronde a gauche (demarreur-generateur), semelle carburant a droite, semelle basse des pompes
    p = p + revolution([(b + .20, 0), (b + .20, 3.80), (56.6, 3.78), (58.4, 3.62), (59.35, 3.40), (59.55, 3.32), (59.60, 3.22), (59.60, 0)], 48, f, seuil=25).T(repere((4.4, 2.1, A_E), (0, 0, -1)))
    p = p + bloc(adouci([(-5.0, -2.2), (-.4, -2.2), (-.4, 4.6), (-5.0, 4.6)], .7), 57.8, 60.75, .12, f).T(np.diag([1, 1, -1, 1.0])).T(tra(0, 0, A_E))
    p = p + bloc(adouci([(-3.4, -8.1), (3.9, -8.1), (4.4, -4.0), (-3.9, -4.0)], .8), b + .30, 60.2, .12, f, bas=.12).T(np.diag([1, 1, -1, 1.0])).T(tra(0, 0, A_E))
    for t in range(12):                                                                                                                                      # nervures rayonnantes
        q = extrusion([(b + .15, 8.42), (b + .55, 8.30), (57.4, 7.62), (58.3, 7.0), (59.3, 5.7), (59.3, 3.0), (b + .15, 3.0)], -.09, .09, fin=f).T(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]]))
        p = p + q.T(rot("Z", 30 * t + 12))
    p = p + revolution([(0, 0), (0, .42), (.9, .36), (.94, .32), (.94, .16), (.7, .14), (.7, 0)], 16, f).T(repere(pe(6.4, 1.2, 58.9), (.8, 0, -.6)))
    p = p + couronne(ecrou(.17, tige_=.1, n=8), 9, 59.50, 4.9, 30, "ar", th1=150) + aux(chc(.16), [polaire(2.92, 60 * i + 10) for i in range(6)], 59.58).T(repere((4.4, 2.1, A_E), (0, 0, -1)))
    return p


def regulateur_carburant():
    """FCU / module de carburant et alternateur a aimants permanents, sur la semelle droite."""
    f = "noir_brillant"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])                                                    # x, y, e
    B = lambda x0, x1, y0, y1, e0, e1, c=.10, r=.22, fin=f: bloc(adouci([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r), e0, e1, c, fin).T(Q)
    p = B(-4.7, -.2, -1.6, 4.3, 60.6, 61.3) + B(-4.3, .35, .2, 6.15, 61.0, 64.8, .14, .35) + B(-4.75, -2.6, 1.0, 4.6, 61.4, 65.6, .16, .4) + B(-2.4, .9, 1.9, 5.7, 64.4, 65.5, .12, .3)
    p = p + B(-3.6, .8, -2.3, .9, 61.2, 64.2, .16, .35) + B(-1.6, 1.2, -1.7, 1.5, 63.9, 65.9, .14, .3) + B(-4.4, .5, 6.05, 6.35, 61.2, 64.6, .05, .3)
    for x in (-3.9, -2.0, -.1):                                                                                                                             # couvercle superieur boulonne
        for e in (61.55, 64.25):
            p = p + (tige(5.4, 6.45, .26, 12, f) + chc(.20).T(tra(0, 0, 6.45))).T(repere((x, 0, A_E - e), (0, 1, 0)))
    for x, y in ((-3.9, 4.9), (-3.9, .8), (.0, 5.6), (.45, 2.3), (-1.2, -1.3), (.8, .9)):
        e = 64.8 if x < -2 or y > 5 else 65.9
        p = p + (revolution([(-.4, .24), (0, .24), (0, 0)], 12, f) + chc(.19)).T(repere(pe(x, y, e), (0, 0, -1)))
    # corps cylindriques : doseur, filtre a carburant et son bol, alternateur
    p = p + revolution([(0, 0), (0, .95), (1.7, .92), (1.78, .84), (1.78, 0)], 30, f).T(repere(pe(-3.55, 2.6, 65.4), (0, 0, -1))) + bloc(rect(1.5, 1.1, .2), 0, .35, .05, "nickel").T(repere(pe(-3.55, 2.6, 67.15), (0, 0, -1), (1, 0, 0)))
    p = p + revolution([(0, 0), (0, .98), (2.55, .92), (2.62, 1.02), (2.95, 1.02), (3.05, .92), (3.15, .55), (3.15, .30), (3.38, .30), (3.38, 0)], 34, f).T(repere(pe(-5.05, 3.4, 61.9), (-.12, -.97, -.2)))
    p = p + six_pans(.62, .3, fin="nickel").T(repere(pe(-5.40, .10, 62.55), (-.12, -.97, -.2)))
    p = p + revolution([(0, 0), (0, 1.35), (1.7, 1.30), (1.8, 1.2), (1.8, 0)], 36, "alu_brut").T(repere(pe(-1.2, .6, 65.7), (0, 0, -1))) + aux(ecrou(.17), [polaire(1.05, 60 * i) for i in range(6)], 1.8).T(repere(pe(-1.2, .6, 65.7), (0, 0, -1)))
    # deux connecteurs coudes superieurs, retour de carburant, raccords
    for y, x in ((5.35, -.3), (4.35, -.9)):
        p = p + connecteur(.44, 1.55, "inox", None, 16).T(repere(pe(x, y, 65.3), (0, 0, -1))) + tuyau([pe(x, y, 66.75), pe(x, y, 67.35), pe(x + .15, y - .75, 67.75)], .33, .42, 12, "inox")
    p = p + revolution([(0, .56), (.9, .56), (.95, .45), (1.2, .45), (1.25, .60), (1.7, .60), (1.75, .5), (1.75, 0)], 20, "nickel", seuil=25).T(repere(pe(1.55, -1.65, 63.4), (0, 0, -1))) + tuyau([pe(1.55, -1.65, 65.0), pe(1.55, -1.65, 65.75), pe(1.9, -1.05, 65.95)], .30, .35, 12, "nickel")
    p = p + revolution([(0, .50), (2.4, .50), (2.4, .46)], 20, "nickel").T(repere(pe(1.55, -1.65, 61.0), (0, 0, -1)))
    for x, y, e, d in ((-2.9, -2.3, 62.1, (0, -1, -.1)), (-1.7, -2.3, 62.6, (0, -1, 0)), (-3.6, -2.0, 63.3, (-.5, -.8, -.2))):
        p = p + (six_pans(.62, .28, fin="inox") + revolution([(.28, .24), (.62, .24), (.66, .30), (.95, .30), (.95, 0)], 14, "inox")).T(repere(pe(x, y, e), d))
    return p


def echangeur_huile():
    """Rechauffeur de carburant par l'huile moteur, bas arriere droit, avec son corps de regulation."""
    f = "nickel"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])
    p = bloc(adouci([(-5.35, -9.35), (-2.65, -9.35), (-2.65, -6.95), (-5.35, -6.95)], .30), 56.2, 61.1, .20, f, bas=.20).T(Q)
    p = p + bloc(adouci([(-5.5, -9.0), (-2.5, -9.0), (-2.5, -7.4), (-5.5, -7.4)], .1), 58.4, 58.6, .02, f).T(Q)
    p = p + revolution([(57.0, 0), (57.0, .66), (57.08, .74), (61.9, .74), (61.98, .66), (61.98, 0)], 30, f).T(repere((-4.0, -5.85, A_E), (0, 0, -1)))
    for e in (58.0, 60.0):
        p = p + revolution([(0, .34), (1.6, .30), (1.7, .2)], 16, f).T(repere(pe(-4.55, -6.0, e), (-.10, -.98, .14)))
    p = p + (six_pans(.85, .36, fin=f) + revolution([(.36, .34), (.95, .34), (1.0, .42), (1.45, .42)], 16, "inox")).T(repere(pe(-4.0, -7.75, 61.05), (0, 0, -1)))
    p = p + (six_pans(.55, .5, fin=f) + six_pans(.38, .3, fin="inox").T(tra(0, 0, .5))).T(repere(pe(-5.1, -9.1, 57.6), (-.5, -.86, 0)))
    p = p + aux(chc(.2), [(-5.0, -5.4), (-3.0, -5.4)], 0).T(repere(pe(0, 0, 57.0), (0, 0, 1), (1, 0, 0)))
    # couvercle triangulaire vers le boitier d'accessoires
    return p + extrusion([(-2.9, -8.6), (-2.2, -8.6), (-2.2, -4.0), (-3.4, -5.0)], 56.0, 56.15, fin="inox").T(Q)


def pompe_recuperation():
    """Pompe de recuperation d'huile du reducteur et son carter, sous le boitier d'accessoires."""
    f = "nickel"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])
    p = Piece()
    for x, y, r, e0, e1 in ((-3.35, -8.65, 1.02, 53.0, 55.0), (-2.55, -9.35, .78, 52.8, 55.2), (3.3, -5.4, 1.05, 60.1, 62.3), (4.35, -5.0, .82, 60.1, 62.9), (2.4, -5.85, .78, 60.1, 63.2)):
        p = p + revolution([(e0, 0), (e0, r - .06), (e0 + .06, r), (e1 - .10, r), (e1, r - .10), (e1, 0)], 26, f).T(repere((x, y, A_E), (0, 0, -1))) + aux(ecrou(.17), [polaire(r * .72, a) for a in (30, 150, 270)], e1).T(repere((x, y, A_E), (0, 0, -1)))
    p = p + bloc(adouci([(1.5, -6.6), (5.2, -6.3), (5.2, -4.2), (1.6, -4.4)], .4), 60.1, 61.2, .1, f).T(Q) + bloc(adouci([(-4.3, -9.6), (-1.9, -10.05), (-1.8, -7.9), (-4.2, -7.7)], .5), 53.4, 54.2, .08, f).T(Q)
    # coude de sortie vers le radiateur d'huile
    p = p + tuyau([pe(4.35, -5.0, 62.6), pe(4.35, -5.0, 64.15), pe(4.5, -7.6, 64.25)], .46, .85, 16, "inox") + (six_pans(1.25, .55, fin="alu_brut") + revolution([(.55, .55), (1.35, .55), (1.40, .48), (1.40, 0)], 20, "alu_brut")).T(repere(pe(4.5, -7.45, 64.25), (.06, -1, 0)))
    p = p + (bloc(rect(.75, 1.1, .1), 0, .55, .05, "alu_brut")).T(repere(pe(4.5, -7.0, 64.55), (0, 0, -1), (1, 0, 0)))
    return p


def tubes_huile():
    """Les deux gros tubes inox du flanc gauche : retour d'huile du reducteur vers le boitier d'accessoires."""
    f = "inox"; a = [pe(2.0, -4.55, 7.4), pe(3.7, -4.75, 7.9), pe(4.95, -5.95, 10.4), pe(5.35, -6.55, 16.0), pe(6.2, -7.15, 21.8), pe(6.95, -7.62, 24.9), pe(6.95, -7.62, 37.6), pe(6.35, -7.12, 42.6), pe(6.35, -7.12, 54.2), pe(6.2, -7.05, 57.6), pe(4.6, -6.2, 60.0)]
    b = [pe(6.7, -5.9, 25.7), pe(7.9, -6.70, 27.0), pe(7.95, -6.75, 37.6), pe(7.05, -6.45, 42.6), pe(7.05, -6.45, 54.2), pe(6.7, -6.4, 57.6), pe(4.9, -5.3, 60.2)]
    p = tuyau(a, .40, 1.1, 16, f) + tuyau(b, .30, 1.0, 14, f) + bloc(rect(1.5, 1.1, .25), 0, .35, .05, "nickel").T(radial(25.9, -41.5, 8.95))
    p = p + revolution([(0, 0), (0, .62), (.5, .66), (.62, .58), (2.2, .52), (2.3, .42)], 22, "nickel", seuil=50).T(repere(pe(3.0, -4.62, 7.6), np.subtract(a[2], a[1]) + np.array([.3, .1, 0]))) + couronne_locale(ecrou(.19), 2, .82, repere(pe(3.0, -4.62, 7.6), (0, 0, 1)))
    for e in (22.4, 56.6):
        i = int(np.argmin(abs(coude(a, 1.1)[:, 2] - (A_E - e)))); C_ = coude(a, 1.1); p = p + tube(-.55, .55, .39, .47, 18, f).T(repere(C_[i], norme(C_[min(i + 1, len(C_) - 1)] - C_[i - 1])))
    return p + manchette((6.95, -7.62), .40) + manchette((7.95, -6.75), .30) + passe_paroi((6.35, -7.12), .40) + passe_paroi((7.05, -6.45), .30)


def passe_paroi(q, r):
    """Passe-paroi de caoutchouc dans la paroi arriere du plenum (rayon 12,1 a e = 49,45, puis 9,1 a e = 50,59)."""
    e = 50.59 - (math.hypot(*q) - 9.1) * .38
    return revolution([(-.22, r), (-.22, r + .16), (-.16, r + .22), (.16, r + .22), (.22, r + .16), (.22, r)], 18, "gaine_noire", seuil=60).T(repere((*q, A_E - e), (0, 0, 1)))


def manchette(q, r):
    """Manchette de caoutchouc autour d'un tube parallele a l'axe, a la traversee du cone avant du plenum (rayon 9,1 a e = 30,7 puis 0,43 in par pouce)."""
    e = 30.69 + (math.hypot(*q) - 9.1) / .4306; l = r / .4306 + .16
    return revolution([(-l, r), (-l, r + .07), (-l + .04, r + .10), (l - .04, r + .10), (l, r + .07), (l, r)], 18, "gaine_noire", seuil=50).T(repere((*q, A_E - e), (0, 0, 1)))


def couronne_locale(piece, n, r, M, a0=0):
    return somme([piece.T(M @ tra(*polaire(r, a0 + 360 / n * i))) for i in range(n)])


def tubes_droite():
    """Tubes inox du flanc droit et du dessous : drainage, pressurisation des joints, reprise d'air."""
    P = lambda th, R, e: pol(R, th, e)
    p = tuyau([P(236, 9.42, 55.0), P(236, 9.42, 50.6), P(233, 9.42, 41.2), P(232.3, 9.6, 39.6), P(232, 9.97, 37.6), P(232, 9.97, 32.3), P(229, 9.97, 27.0), P(222, 9.75, 24.9)], .24, .8, 12, "inox_poli")
    p = p + raccord(.24, "inox").T(repere(P(236, 9.42, 55.2), (0, 0, 1))) + bloc(rect(1.1, 1.0, .2), 0, .62, .08, "alu_brut").T(radial(33.6, 232, 9.0))
    for th, R, r in ((262, 9.70, .15), (268, 9.75, .19), (275, 9.70, .15)):
        q = [P(th, 8.9, 25.6), P(th, R + .4, 26.1), P(th, R + .4, 31.5), P(th + 1, R + .4, 37.6), P(th, 9.36, 40.2), P(th, 9.36, 50.6), P(th - 1, 9.15, 54.4), P(th - 3, 8.2, 58.2)]
        p = p + tuyau(q, r, .6, 10, "inox_poli") + raccord(r, "inox").T(repere(P(th, R + .4, 26.6), (0, 0, -1))) + manchette(polaire(R + .4, th), r) + passe_paroi(polaire(9.36, th), r)
    for e, a, b in ((27.0, 10.10, 10.15), (42.6, 9.36, 9.36), (47.0, 9.36, 9.36)):
        p = p + collier(P(262, a, e), (0, 0, 1), .15, polaire(1, 280) + (0,), l=.5, lp=.35, vis=False) + collier(P(268, b, e), (0, 0, 1), .19, polaire(1, 270) + (0,), l=.5, lp=.35)
    # tube vertical devant la cloison 3, cote gauche (vu sur le profil)
    e = K.E_ECRANS[2] - .43
    p = p + tuyau([P(74, 9.55, e), P(74, 10.3, e - 1), P(62, 10.15, e - 1.1), P(44, 9.75, e - .4), P(24, 9.45, e - .02), P(8, 9.45, e), P(-8, 9.45, e), P(-22, 9.45, e), P(-35, 9.5, e - .15)], .20, .8, 10, "inox") + manchette(polaire(9.97, 232), .24) + passe_paroi(polaire(9.42, 236), .24)
    for t in (38, 28):
        q = P(t, 9.60, e - .17); p = p + six_pans(.62, .55, fin="nickel").T(repere(q, np.subtract(P(t - 4, 9.55, e - .12), q)))
    return p + tige(0, .95, .20, 12, "acier_usine").T(repere(P(41.7, 9.72, e - .25), (0, 0, -1)))                             # embout vers le raccord de la paroi arriere du plenum


def raccords_superieurs():
    """Deux raccords coudes au sommet du boitier et sonde de temperature."""
    p = Piece(); b = K.E_VOYANT + .65                                                                                        # sur le reservoir, un peu derriere le voyant
    for x, e, l in ((-1.6, b, 1.6), (.9, b - .20, .55)):
        p = p + (six_pans(.8, .4, fin="alu_brut") + revolution([(.4, .36), (l, .34), (l + .05, .30)], 16, "alu_brut")).T(repere(pe(x, 8.5, e), (0, 1, 0)))
    p = p + tuyau([pe(-1.6, 9.9, b), pe(-1.6, 10.45, b), pe(-1.6, 10.45, b + .8)], .36, .30, 14, "alu_brut") + revolution([(0, .50), (.45, .50), (.5, .44), (.5, 0)], 18, "nickel").T(repere(pe(-1.6, 10.45, b + .75), (0, 0, -1)))
    return p + revolution([(0, .46), (.75, .46), (.8, .52), (1.1, .52), (1.15, .42), (1.15, 0)], 18, "alu_brut").T(repere(pe(.9, 9.0, b - .20), (.1, .93, .35)))


# ================================================================== harnais electriques
def passe_cable(a, r):
    """Passe-cable de caoutchouc au point a du cone avant du plenum."""
    return revolution([(-.13, r), (-.13, r + .17), (-.07, r + .23), (.07, r + .23), (.13, r + .17), (.13, r)], 16, "gaine_noire", seuil=60).T(repere(a, (*norme(np.array([a[0], a[1], 0]))[:2], .4306)))


def harnais():
    """Faisceaux blancs du moteur, colliers bleus et connecteurs principaux. Trois maillages : cables, colliers, connecteurs."""
    c, k, q = Piece(), Piece(), Piece(); P = lambda th, R, e: pol(R, th, e)

    def fil(pts, r, cols=(), pas=None, n=8, fin="cable_blanc", patte=None):
        nonlocal c, k
        S = allege(souple(pts, pas or (.40 if r < .25 else .7)), 5.5); c = c + balaye(S, r, n, fin)
        for f in cols:
            a, t = au_long(S, f * longueur(S)[-1]); pt = patte or tuple(-np.array([a[0], a[1], 0]) / max(np.hypot(a[0], a[1]), 1e-6)); pose_ = 37.4 < A_E - a[2] < 50 and np.hypot(a[0], a[1]) > 12; k = k + collier(a, t, r, pt, l=.42, lp=.10 if pose_ else .42, vis=not pose_)      # pose_ : couche sur la virole du plenum
    # deux gros faisceaux du cote droit, du PCU vers les connecteurs arriere
    A = [pe(-5.35, 6.75, 8.75), P(140, 8.6, 10.4), P(163, 8.75, 10.2), P(184, 8.55, 9.9), P(204, 8.8, 10.4), P(222, 9.6, 13.5), P(228, 10.0, 18.5)]
    fil(A, .20, (.42, .72)); fil([pe(-5.35, 6.15, 7.6), P(148, 7.9, 8.8), P(166, 8.15, 9.3), P(186, 8.35, 9.4), P(206, 8.7, 10.2), P(223, 9.95, 13.4), P(229.5, 10.35, 18.5)], .20, (.5,))
    fil([P(228, 10.1, 18.5), P(218, 10.25, 22.0), P(200, 10.2, 24.4), P(180, 10.0, 25.0), P(160, 10.0, 25.3), P(142, 10.2, 26.4), P(133, 11.1, 30.0), P(129, 11.6, 33.0), P(128, 12.05, 35.85), P(128, 12.68, 38.2), P(129, 12.66, 41.0), P(134, 12.64, 45.4), P(144, 12.64, 47.4), P(157, 12.64, 48.3), P(174, 12.64, 48.6), P(190, 12.64, 48.7), P(204, 12.6, 48.9), P(216, 12.5, 50.2), P(231, 12.9, 51.9), P(237, 13.0, 54.0), P(238, 12.6, 56.4)],
        .33, (.13, .22, .30, .40, .48, .60, .69, .76), n=12)
    fil([P(92, 9.6, 57.2), P(103, 10.7, 56.3), P(116, 12.1, 54.4), P(135, 12.35, 52.3), P(160, 12.1, 51.3), P(182, 12.05, 51.3), P(204, 12.05, 51.1), P(217, 12.4, 51.7), P(227, 12.8, 53.2), P(231, 12.85, 55.4)], .33, (.42, .60), n=12)
    q = q + revolution([(0, .43), (.12, .47), (1.5, .44), (2.0, .345)], 16, "gaine_noire", seuil=50).T(repere(P(227.2, 9.98, 17.4), np.subtract(P(221, 10.2, 20.8), P(228, 10.05, 17.4))))
    # rameaux
    fil([P(128, 12.0, 35.7), P(128, 11.6, 36.3), P(131, 10.75, 37.4), P(140, 10.45, 38.2), P(152, 10.35, 38.1), P(168, 10.3, 38.0), P(175, 10.15, 38.3), P(175.5, 9.85, 39.6), P(167, 9.5, 40.7), P(159, 9.15, 41.8), P(153, 9.15, 43.0), P(149, 9.42, 44.0), P(147.5, 9.6, 44.9), P(147, 9.8, 45.8), pe(-8.55, 5.55, 46.5), pe(-8.607, 4.9, 46.6)], .165, (.35,)); q = q + passe_cable(P(128, 11.6, 36.35), .165)
    fil([P(175.3, 9.88, 39.45), P(180, 9.8, 40.1), P(190, 9.8, 40.5), P(200, 9.7, 40.8), P(206, 9.5, 41.4), P(207, 9.4, 42.2)], .165, (.45,))
    fil([P(219, 11.0, 28.75), P(224, 11.5, 30.6), P(226, 12.4, 33.2), P(226, 13.08, 35.85), P(225.6, 12.6, 38.3), P(225.4, 12.46, 42.0), P(225.2, 12.45, 47.0), P(225, 12.42, 50.0), P(225, 12.15, 53.4), P(224.6, 12.15, 60.0), pe(-8.55, -8.2, 63.6), pe(-8.45, -7.4, 66.4), pe(-8.6, -6.75, 68.2), pe(-9.1, -6.53, 69.05), pe(-9.75, -6.53, 69.2)], .17, (0.4742, 0.6502, 0.8064))
    fil([P(-14, 10.6, 28.05), P(-22, 11.2, 27.4), P(-34, 11.6, 28.6), P(-42, 12.0, 31.2), P(-45, 12.6, 33.6), P(-45.4, 13.08, 35.85), P(-45.4, 12.6, 38.3), P(-45.3, 12.47, 42.0), P(-45.2, 12.46, 47.0), P(-44.6, 12.42, 50.2), P(-43, 12.1, 53.4), P(-41.5, 12.3, 60.0), pe(8.75, -7.7, 63.2), pe(6.9, -7.05, 65.7), pe(3.2, -6.8, 66.8), pe(-2.0, -6.7, 66.9), pe(-6.2, -5.9, 67.4), pe(-8.2, -5.15, 68.5), pe(-9.1, -4.97, 69.1), pe(-9.75, -4.97, 69.2)], .175, (0.404, 0.5313, 0.6487))
    fil([pe(-1.75, -7.62, 7.1), pe(1.6, -7.9, 7.6), P(-54, 9.0, 9.6), P(-57, 8.9, 14.0), P(-57, 9.6, 21.0), P(-54, 10.7, 25.5), P(-51, 11.6, 30.5), P(-49.8, 12.6, 33.6), P(-49.6, 13.08, 35.85), P(-49.4, 12.6, 38.3), P(-49.3, 12.47, 42.0), P(-49.2, 12.46, 47.0), P(-48.6, 12.42, 50.2), P(-47, 12.1, 53.4), P(-45.6, 12.05, 60.0), P(-44.8, 12.03, 66.0), P(-44.7, 12.02, 71.5)], .175, (.1315, .5561, .7579))
    # alimentation du boitier d'allumage : de sa prise au passage de la cloison
    fil([pe(-15.7, -8.75, 69.2), pe(-15.45, -9.35, 69.1), pe(-14.2, -9.55, 68.9), pe(-11.4, -9.15, 68.95), pe(-9.5, -8.65, 69.6), pe(-8.75, -8.45, 70.7), pe(-8.7, -8.45, 71.7)], .13, (.45,), fin="gaine_noire")
    # cables des capteurs avant
    for s_, th in ((1, 315), (-1, 225)):
        a = polaire(5.05, th); fil([pe(a[0], a[1], 4.1), pe(a[0] * 1.04, a[1] * 1.12, 5.0), pe(a[0] * .75, -7.35, 5.9), pe(s_ * .6, -7.62, 6.6), pe(-1.7, -7.55, 7.0), pe(-4.0, -7.2, 8.4), P(230, 9.3, 11.0), P(223, 9.62, 13.6)], .125, (.52,) if s_ > 0 else ())
    fil([pe(0, -9.05, 5.4), pe(-.1, -9.55, 5.6), pe(-1.2, -9.7, 6.5), pe(-3.0, -8.8, 8.3), P(236, 9.4, 11.8), P(226, 9.85, 16.0)], .09)
    fil([pe(-6.55, -3.75, 9.05), pe(-6.5, -4.5, 9.3), pe(-6.2, -5.4, 10.2), P(219, 9.35, 12.4), P(225, 9.8, 15.5)], .15, (.55,))
    # sondes T5 : deux fils fins et leurs cosses en haut a droite de la bride C
    for i, (t, col) in enumerate(((124, "rouge_vif"), (128, "vert_vif"), (134, "or_anodise"), (138, "or_anodise"))):
        a = P(t, 9.75, 24.75); q = q + (bloc(rect(.42, .30, .05), 0, .14, .02, "or_anodise") + ecrou(.13, tige_=.08, fin="or_anodise").T(tra(0, 0, .14))).T(repere(a, (*polaire(1, t), 0), (0, 0, 1))); q = q + tige(0, .42, .075, 8, col).T(repere(a, (-.5, .3, -.8)))
        fil([a, P(t - 1, 10.2, 25.6), P(t + 3, 10.5, 27.4), P(132, 11.0, 29.8)] if i < 2 else [a, P(t, 10.3, 23.6), P(t + 6, 10.3, 22.9), P(t + 12, 9.7, 23.2), P(t + 9, 9.55, 23.6)], .07, pas=.6, n=6)
    q = q + bloc(rect(1.6, 3.6, .1), 9.45, 9.55, .02, "noir_satin").T(radial(24.9, 131))
    # connecteurs principaux arriere (deux gros), connecteurs de branche
    for th, e, R0 in ((238.2, 58.8, 12.45), (231.2, 57.8, 12.8)):
        d = (.02, .05, 1); a = np.array(P(th, R0, e)); q = q + connecteur(.78, 1.9, "acier_usine", "gaine_noire", 22, .8).T(repere(a, d)) + bloc(rect(1.75, 1.75, .15), -.1, .02, .02, "acier_usine").T(repere(a, d)) + revolution([(-1.1, 0), (-1.1, .60), (-.95, .68), (0, .68)], 22, "acier_usine").T(repere(a, d))
    for th, R, e, d in ((207, 9.4, 42.2, (0, 0, -1)),):
        q = q + connecteur(.30, 1.5, "inox", "gaine_noire", 14, .7).T(repere(P(th, R, e + 1.4), (0, 0, 1)))
    q = q + connecteur(.42, 1.7, "inox", "gaine_noire", 16, .8).T(repere(P(163, 9.0, 46.6), (0, 1, 0)))      # [P] au bout du rameau superieur ; un fil mince le relie au connecteur du rameau inferieur
    fil([pe(-8.607, 2.75, 46.6), P(170, 8.82, 46.55), P(180, 8.82, 46.3), P(192, 9.05, 45.6), P(200, 9.3, 44.8), P(205, 9.42, 44.0), P(207, 9.4, 43.5)], .09, fin="gaine_noire")
    for th, e, R1, d, rf, suite in ((206, 58.75, 7.75, (.02, .93, -.37), .16, [pe(-6.7, 3.4, 61.3), pe(-5.8, 6.4, 61.2), pe(-4.0, 8.5, 59.3), P(100, 9.75, 57.5), P(95, 9.62, 57.3)]),
                                    (184, 58.45, 7.95, (.03, .96, -.27), .20, [pe(-7.3, 5.1, 59.8), pe(-5.4, 7.6, 59.2), P(110, 9.7, 58.0), P(92, 9.62, 57.25)])):
        n_ = np.array((*polaire(1, th), 0)); a = np.array(P(th, 5.9, e)); b = np.array(P(th, R1, e)); d = norme(d); c0 = b + d * .55
        q = q + (revolution([(0, .55), (.62, .50), (.66, .44), (.66, 0)], 18, "fonte_sombre")).T(repere(a + n_ * .35, n_)) + tuyau([a, b, c0 + d * .1], .28, .40, 12, "nickel") + six_pans(.78, .34, fin="nickel").T(repere(a + n_ * 1.0, n_))
        q = q + connecteur(.42, 2.1, "nickel", "gaine_noire", 16, .9).T(repere(c0, d)); fil([c0 + d * 2.9, c0 + d * 3.5] + suite, rf, (.62,))
    q = q + revolution([(0, .24), (.25, .38), (1.5, .39), (1.7, .33)], 14, "gaine_noire", seuil=50).T(repere(P(91, 9.62, 57.55), np.subtract(P(103, 10.7, 56.3), P(92, 9.6, 57.2))))
    fil([pe(-.2, 4.6, 67.7), pe(.6, 2.6, 68.0), pe(1.2, .2, 67.6), pe(1.5, -1.1, 66.0)], .12, (.35,), patte=(1, 0, 0)); fil([pe(-.75, 3.5, 67.7), pe(.2, 1.4, 68.2), pe(.9, -1.8, 68.0), pe(1.9, -4.6, 66.6), pe(2.4, -5.85, 64.6), pe(2.4, -5.85, 63.9)], .10); q = q + connecteur(.24, .8, "inox", None, 12).T(repere(pe(2.4, -5.85, 63.2), (0, 0, -1)))
    return c, k, q


# ================================================================== calculateur
def calculateur():
    """EEC : calculateur double canal, boitier de memorisation et boitier d'allumage, dans la soute avant derriere la cloison pare-feu."""
    f = "noir_satin"; g = "noir_brillant"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]); e = 76.2
    c = adouci([(-6.2, -12.4), (6.2, -12.4), (6.2, 2.0), (-6.2, 2.0)], .35)
    p = bloc(c, e, e + 1.95, .06, f).T(Q) + bloc(rentre(c, .35), e + 1.9, e + 4.9, .12, g).T(Q)
    for y in (-12.4 + 14.4 * i / 5 for i in range(6)):
        for x in (-6.05, 6.05):
            p = p + (boite((-.32, .32), (-.28, .28), (e + 1.6, e + 2.3), f, .08).T(tra(x, y * .965 - .15)) + chc(.17).T(tra(x, y * .965 - .15, e + 2.3))).T(Q)
    p = p + somme([boite((x - .12, x + .12), (-12.0, 1.6), (e + 4.8, e + 5.05), g, .04) for x in (-4.5, -1.5, 1.5, 4.5)]).T(Q)
    for x, y, r, fin in ((3.6, -.9, .95, g), (3.6, -3.9, .80, g), (3.6, -6.2, .72, "alu_brut"), (3.6, -8.2, .72, "alu_brut"), (3.6, -10.6, .95, g), (-3.6, -1.6, .8, "alu_brut"), (-3.6, -9.2, .8, "alu_brut")):
        p = p + (bloc(rect(2 * r + .3, 2 * r + .3, .12), 0, .10, .02, g) + revolution([(0, r * .8), (.10, r), (.85, r), (.95, r * .92), (.95, 0)], 26, fin)).T(repere(pe(x, y, e + 4.9), (0, 0, -1)))
    p = p + (six_pans(.6, .3, fin="nickel") + revolution([(.3, .2), (.75, .2), (.75, 0)], 12, "nickel")).T(repere(pe(-1.5, 2.0, e + 1.2), (0, 1, 0)))
    d = adouci([(-4.0, -7.8), (1.2, -7.8), (1.2, -2.6), (-4.0, -2.6)], .3); p = p + bloc(d, e + 6.4, e + 8.6, .10, g).T(Q) + aux(chc(.18), [(-3.6, -7.4), (.8, -7.4), (.8, -3.0), (-3.6, -3.0)], e + 8.6).T(Q)
    p = p + connecteur(.55, 1.4, "nickel", "gaine_noire", 16).T(repere(pe(-1.4, -4.6, e + 8.6), (0, 0, -1)))
    return p


BOITIER_A = (-14.2, -5.75)            # [E] place du boitier d'allumage sur la face avant de la cloison, cote droit, entre le puits du train et le condenseur


def boitier_allumage():
    """Boitier d'allumage haute energie sur quatre plots, contre la face avant de la cloison pare-feu : deux sorties vers les allumeurs, une prise d'alimentation."""
    x, y = BOITIER_A; M = repere(pe(x, y, 71.19), (0, 0, 1), (1, 0, 0)); p = bloc(rect(7.0, 3.1, .30), .34, .46, .02, "alu_brut").T(M) + bloc(rect(5.6, 3.3, .18), .46, 3.45, .10, "noir_satin").T(M) + bloc(rect(5.75, 3.45, .20), 2.72, 2.84, .02, "noir_satin").T(M)
    p = p + aux(revolution([(0, .34), (.02, .36), (.30, .36), (.34, .33)], 14, "gaine_noire") + ecrou(.19, .12).T(tra(0, 0, .46)), [(a * 3.16, b * 1.12) for a in (-1, 1) for b in (-1, 1)], 0).T(M) + aux(chc(.12), [(a * 2.5, b * 1.38) for a in (-1, 1) for b in (-1, 1)], 3.45).T(M)
    for dy in (.78, -.78):
        p = p + (six_pans(.75, .40, fin="inox") + revolution([(.40, .28), (1.2, .28), (1.2, 0)], 14, "inox") + revolution([(1.15, .24), (1.9, .2), (1.9, 0)], 12, "gaine_noire")).T(repere(pe(x + 2.80, y + dy, 69.2), (1, 0, 0)))
    return p + connecteur(.42, 1.05, "nickel", "gaine_noire", 16, .6).T(repere(pe(x - 1.5, y - 1.65, 69.2), (0, -1, 0)))


def balais_degivrage():
    """Porte-balais du degivrage electrique des pales : six balais sur les trois pistes de cuivre de la bague collectrice."""
    th = 208; M = radial(0, th, 0); X = np.eye(4); u = np.array([*polaire(1, th), 0]); w = np.array([-u[1], u[0], 0]); X[:3, 0], X[:3, 1], X[:3, 2] = w, u, (0, 0, 1)     # x tangentiel, y radial, z vers le nez
    X[:3, 3] = (0, 0, A_E); p = bloc(rect(2.5, 1.35, .18, 0, 7.23), -1.05, .28, .06, "gaine_noire", bas=.05).T(X)
    for x in (-.62, .62):
        for y in (6.93, 7.24, 7.55):
            p = p + boite((x - .19, x + .19), (y - .09, y + .09), (.25, .385), "cuivre", .02).T(X)
    p = p + aux(chc(.13), [(-1.02, 7.23), (1.02, 7.23), (0, 7.23)], .28).T(X)
    p = p + bloc(adouci([(-.95, 5.0), (.95, 5.0), (1.15, 6.4), (1.15, 7.7), (-1.15, 7.7), (-1.15, 6.4)], .2), -1.20, -1.05, .03, "alu_brut").T(X) + bloc(rect(1.9, .14, .03, 0, 5.07), -6.55, -1.10, .02, "alu_brut").T(X) + bloc(rect(1.9, .9, .15, 0, 5.45), -6.70, -6.56, .02, "alu_brut").T(X)
    p = p + aux(ecrou(.22), [(-.6, 5.6), (.6, 5.6)], 0).T(X @ tra(0, 0, -6.70) @ rot("X", 180)) + connecteur(.30, .9, "inox", "gaine_noire", 14, .6).T(X @ tra(.55, 7.2, -1.20) @ rot("X", 180))
    q = (X @ np.array([.55, 7.2, -3.0, 1]))[:3]; r_ = (X @ np.array([.75, 6.6, -5.4, 1]))[:3]; s = pol(8.6, 214, 9.4)
    return p + balaye(allege(souple([q, r_, s, pol(9.5, 221, 13.0)], .5), 6), .11, 8, "gaine_noire")
