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
    p = disque(cercle(0, 0, K.R_BRIDE, 72), 0, .53, t, "acier_usine", c=.05)
    p = p + rev([(-.36, .84), (-.36, 1.33), (-.31, 1.38), (.02, 1.38)], 48, "acier_usine") + rev([(.6, .82), (-.36, .84)], 32, "acier_usine")
    p = p + couronne(revolution([(0, .27), (.24, .27), (.29, .22), (.29, 0)], 14, "acier_usine"), 2, .01, 2.125, 90)
    return p + rev([(.52, 2.02), (.60, 1.72), (.74, 1.57), (.95, 1.53), (2.06, 1.53)], 48, "acier_usine") + rev([(1.96, 1.52), (2.0, 1.60), (2.10, 1.60)], 48, "acier_poli")


def nez_reducteur():
    """Couvercle du roulement de butee et bride avant du reducteur."""
    f = "fonte_grise"
    lob = polaire_lobes(2.62, [(18 + 36 * i, 9, .32) for i in range(10)], 160)
    p = disque(lob, 1.90, 2.80, [cercle(0, 0, 1.64, 48)], f, c=.06) + rev([(1.90, 2.50), (1.84, 2.42), (1.84, 1.86), (1.93, 1.72), (1.93, 1.63)], 64, f)
    p = p + couronne(ecrou(.17, tige_=.05), 10, 1.90, 2.72, 18)
    bride = polaire_lobes(3.12, [(22.5 + 45 * i, 15.5, .38) for i in range(8)] + [(90, 9, .30)], 160)
    p = p + disque(bride, 2.76, 3.30, [cercle(0, 0, 2.30, 40)], f, c=.06) + rev([(3.24, 3.0), (3.24, 3.46), (3.29, 3.52), (3.56, 3.52), (3.56, 3.0)], 72, f)
    p = p + couronne(vis12(.27), 8, 2.76, 3.13, 22.5)
    p = p + bloc(rect(.62, 1.10, .28), 0, .34, .06, f).T(axial(2.80, 2.78, 90))                                                    # languette superieure
    for t in (225, 315):                                                                                                              # semelles des capteurs beta
        p = p + bloc([(2.7, -.82), (3.72, -.82), (3.90, -.64), (3.90, .64), (3.72, .82), (2.7, .82)], A_E - 3.50, A_E - 2.62, .07, f).T(rot("Z", t))
    return p


def carter_reducteur():
    f = "fonte_grise"
    p = rev([(3.42, 2.6), (3.42, 3.46), (3.56, 3.58), (3.80, 3.62), (4.6, 3.64), (5.6, 3.72), (6.5, 3.90), (7.3, 4.20), (8.0, 4.62), (8.6, 5.14), (9.1, 5.72), (9.5, 6.28), (9.72, 6.52), (9.88, 6.58), (9.90, 7.17), (9.98, 7.25),
             (10.55, 7.25), (10.55, 6.2)], 90, f, seuil=30)
    # nervures entre le fut et la bride arriere
    for t in (18, 57, 123, 162, 200, 238, 302, 340):
        q = bloc([(3.6, 2.8), (3.7, 3.80), (5.6, 4.16), (7.4, 4.98), (8.6, 5.86), (9.4, 6.62), (9.95, 6.98), (9.95, 5.8)], -.12, .12, .045, f, bas=.045)
        p = p + q.T(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]])).T(rot("Z", t))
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
    return p + couronne(revolution([(0, .12), (.05, .12), (.05, 0)], 10, "fonte_grise"), 9, 9.905, 6.78, 16)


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
    p = rev([(24.38, 8.95), (24.50, 9.03), (24.9, 9.06), (31.35, 9.06), (31.45, 9.12), (31.95, 9.12), (32.05, 9.06), (32.05, 8.6)], 96, f)
    p = p + rev([(32.0, 9.0), (34.45, 9.0)], 96, f) + rev([(37.25, 8.98), (37.6, 8.90), (39.6, 8.80)], 96, f)
    for e, th in ((29.75, -2), (29.6, 182), (29.9, 219)):                                                                                            # bossages d'allumeurs et de sonde
        p = p + bosse(e, th, 8.8, 9.42, .52, f, 24)
    p = p + somme([boite((9.05, 9.10), (-.03, .03), (A_E - 31.3, A_E - 24.5), f).T(rot("Z", t)) for t in (97, 277)])                                    # cordons de soudure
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
        M = radial(29.75 if th < 0 else 29.9, th, 9.42)
        p = p + (six_pans(.80, .34, fin="inox") + revolution([(.34, .30), (.45, .42), (.80, .42), (.86, .34), (.86, 0)], 20, "inox")).T(M)
        a = lambda x, y, z: (M @ np.array([x, y, z, 1]))[:3]
        p = p + tuyau([a(0, 0, .75), a(0, 0, 1.18), a(-.55, -.45 * s_, 1.32)], .20, .30, 12, "inox") + tuyau([a(-.45, -.37 * s_, 1.30), a(-.95, -.95 * s_, 1.38)], .235, .3, 12, "gaine_noire")
    M = radial(29.6, 182, 9.42)
    return p + revolution([(0, .62), (.12, .62), (.12, .50), (.40, .50)], 24, "acier_sombre").T(M) + six_pans(.78, .42, fin="nickel").T(M @ tra(0, 0, .2))


# ================================================================== cloisons, anneau de fixation, compresseur
def cloison(e, R, lobes, r_int, trous=(), nb=0, r_b=0, fin="noir_satin", ep=.09):
    p = disque(polaire_lobes(R, lobes, 180), e, e + ep, [cercle(0, 0, r_int, 72)] + list(trous), fin)
    if nb:
        p = p + couronne(ecrou(.17, tige_=.10, n=8), nb, e, r_b, 3) + couronne(ecrou(.17, tige_=.10, n=8), nb, e + ep, r_b, 3, "ar")
    return p


def cloison_1():
    tr = [cercle(*q, .46, 16) for q in ((6.78, -7.45), (7.80, -6.65))] + [cercle(*polaire(9.95, 232), .34, 14), cercle(*polaire(10.35, 78), .20, 10)]
    return cloison(32.15, 9.42, [(90, 30, 1.45), (222, 32, 2.15), (313, 24, 1.62)], 9.0, tr, 24, 9.22) + rev([(32.05, 9.0), (32.05, 9.12), (32.16, 9.16)], 90, "noir_satin")


def cloison_2():
    tr = [cercle(*q, .44, 16) for q in ((5.72, -7.37), (6.43, -6.60))] + [cercle(*polaire(9.45, 232.5), .34, 14), cercle(*polaire(10.2, 101), .20, 10)]
    return cloison(39.75, 8.98, [(90, 22, 2.05), (120, 14, .9), (186, 12, .7), (222, 24, 1.5), (312, 20, 1.2)], 8.6, tr, 24, 8.82) + rev([(39.55, 8.6), (39.55, 8.92), (39.74, 8.95)], 90, "noir_satin")


def cloison_3():
    tr = [cercle(*q, .40, 16) for q in ((6.35, -7.12), (7.05, -6.45))] + [cercle(*polaire(9.3, 236), .34, 14), cercle(*polaire(9.6, 82), .16, 10)]
    return cloison(53.62, 9.25, [(82, 26, 1.05), (20, 14, .55), (225, 32, 1.25), (310, 22, .85)], 8.3, tr, 20, 8.9, ep=.12)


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
    p = rev([(39.6, 8.78), (40.5, 8.72), (42.0, 8.42), (44.0, 8.0), (46.0, 7.55), (46.25, 7.55), (46.3, 8.0), (46.36, 8.05), (46.62, 8.05), (46.66, 8.0), (46.66, 7.0)], 90, f)
    p = p + rev([(46.62, 7.0), (46.62, 8.22), (46.92, 8.22), (46.95, 8.18), (46.95, 7.0)], 90, "noir_satin")
    return p + couronne(ecrou(.17, tige_=.12, n=8), 24, 46.30, 7.80, 4) + bosse(43.8, 90, 7.5, 8.75, .92, f, 30) + bosse(44.5, 180, 7.0, 8.35, 2.28, f, 44, 0)


def bossage_p3():
    """Prise d'air P3 superieure, obturee : elle alimente la commande du moteur."""
    M = radial(43.8, 90, 0)
    p = extrusion(rect(2.15, 2.0, .35), 8.72, 8.98, fin="acier_sombre").T(M) + bloc(rect(2.15, 2.0, .35), 9.0, 9.38, .04, "acier_sombre").T(M)
    return p + aux(vis12(.23), [(x, y) for x in (-.80, .80) for y in (-.72, .72)], 9.38).T(M) + aux(ecrou(.2, tige_=.02).T(rot("X", 180)), [(x, y) for x in (-.80, .80) for y in (-.72, .72)], 8.72).T(M)


def vanne_decharge():
    """Vanne de decharge du compresseur, cote droit, avec sa tuyauterie de commande."""
    M = radial(44.5, 180, 0); f = "alu_brut"
    p = revolution([(8.33, 0), (8.33, 2.34), (8.50, 2.36), (8.54, 2.32), (8.54, 2.16)], 48, "noir_satin").T(M)
    p = p + revolution([(8.50, 2.18), (8.66, 2.18), (8.72, 2.12), (8.72, 1.55), (8.68, 1.45), (8.40, 1.10), (8.34, .8), (8.34, .30), (8.62, .26), (8.62, 0)], 48, f, seuil=50).T(M)
    p = p + aux(vis12(.20), [polaire(1.78, a) for a in (45, 135, 225, 315)], 8.72).T(M) + bloc(rect(.55, 1.75, .25, 0, .62), 8.70, 8.84, .03, "inox").T(M) + vis12(.26).T(M @ tra(0, 0, 8.84))
    # raccord et petit tube inox jusqu'a la sortie du compresseur
    x = -8.95
    p = p + six_pans(.5, .6, fin="inox").T(repere(pe(x, 1.75, 45.4), (0, 0, -1))) + revolution([(0, 0), (0, .22), (.75, .22), (.8, .17), (.8, 0)], 12, "inox").T(repere(pe(x, 1.05, 45.55), (0, 1, 0)))
    p = p + tuyau([pe(x, 1.7, 45.55), pe(x, 3.6, 45.5), pol(9.6, 143, 42.4), pol(9.95, 138, 39.6), pol(10.02, 137, 37.4), pol(10.02, 137, 33.6), pol(10.1, 140, 31.8), pe(-8.1, 5.6, 30.0), pe(-8.45, 4.2, 29.2)], .15, .8, 10, "inox_poli")
    p = p + (bloc(enveloppe([(0, 0, .34), (-.62, 0, .19), (.62, 0, .19)], 14), 0, .16, .03, "inox") + aux(ecrou(.17), [(-.62, 0), (.62, 0)], .16)).T(radial(29.1, 153, 9.05, 60))
    return p


# ================================================================== entree d'air du moteur
def joints_bleus():
    f = "silicone_bleu"
    a = rev([(46.96, 8.15), (46.96, 8.86), (47.06, 9.02), (47.28, 9.09), (47.52, 9.04), (47.72, 8.90), (48.22, 8.62), (48.32, 8.50), (48.32, 8.25)], 96, f, seuil=60, repet=4)
    b = rev([(52.78, 8.25), (52.78, 8.52), (52.90, 8.64), (53.20, 8.90), (53.38, 9.02), (53.52, 9.02), (53.61, 8.90), (53.61, 8.2)], 96, f, seuil=60, repet=4)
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
    p = rev([(47.0, 8.2), (48.25, 8.35), (48.38, 8.10), (48.30, 7.4), (47.9, 6.5), (47.3, 5.9), (46.9, 5.75)], 72, f, seuil=50) + rev([(52.75, 8.30), (52.6, 7.9), (52.2, 6.6), (51.3, 5.0), (49.8, 3.9), (48.2, 3.35), (46.9, 3.2)], 60, f, seuil=50)
    for i in range(6):
        c = [(48.32, 8.1), (52.68, 8.15), (52.2, 6.5), (51.2, 4.9), (49.8, 3.8), (48.6, 3.45), (47.9, 6.3)]
        q = extrusion(c, -.10, .10, fin=f).T(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]]))
        p = p + q.T(rot("Z", 30 + 60 * i))
    for i in range(20):
        a, b = pol(3.2, 18 * i, 46.95), pol(5.78, 18 * i + 4, 46.95); M = repere(a, np.subtract(b, a), (0, 0, 1)) @ rot("Z", 48)
        p = p + extrusion([(-.75, .03), (0, .09), (.75, .02), (.75, -.02), (0, .0), (-.75, -.02)], 0, float(np.linalg.norm(np.subtract(b, a))), fin="acier_aube").T(M)
    return p


# ================================================================== reservoir d'huile et boitier d'accessoires
def reservoir():
    f = "fonte_sombre"; R = K.R_RESERVOIR
    p = rev([(53.75, 7.9), (53.75, R - .12), (53.90, R), (57.2, R), (57.25, R + .22), (57.32, R + .28), (57.62, R + .28), (57.68, R + .22), (57.68, 7.6)], 96, f)
    p = p + couronne(ecrou(.17, tige_=.12, n=8), 28, 57.68, R + .06, 5, "ar")
    p = p + disque([(-1.3, 8.4)] + adouci([(-1.0, 8.9), (-.35, 10.25), (.35, 10.25), (1.0, 8.9)], .26)[1:-1] + [(1.3, 8.4)], 57.35, 57.55, [cercle(0, 9.85, .18, 12)], f)              # anneau de levage arriere
    # cadre du voyant et platines du cote droit
    p = p + extrusion(rect(2.35, 6.9, 1.10), 8.42, 8.86, fin=f).T(radial(55.45, 25.5)) + bosse(55.35, -13, 8.0, 8.78, .40, f)
    p = p + extrusion(rect(3.15, 4.15, .30), 8.35, 8.80, fin=f).T(radial(55.55, 171)) + extrusion(rect(3.05, 3.05, .35), 8.3, 9.0, fin=f).T(radial(55.6, 196))
    for a in (60, 72, 84, 104, 116, 236, 250, 290, 304):
        p = p + boite((8.55, 8.82), (-.09, .09), (A_E - 57.2, A_E - 53.95), f).T(rot("Z", a))
    return p


def voyant():
    """Plaque du voyant de niveau d'huile, cote gauche."""
    M = radial(55.45, 25.5, 8.87)
    p = bloc(enveloppe([(0, -2.35, .78), (0, 2.35, .78)], 26), 0, .16, .03, "alu_brut")
    p = p + bloc(rect(.16, 4.0, .07), .14, .20, .02, "alu_brut") + aux(ecrou(.17), [(-.48, -1.4), (.48, -1.4), (-.48, 0), (.48, 0), (-.48, 1.4), (.48, 1.4), (0, -2.75), (0, 2.75)], .16)
    return p.T(M)


def platines_droites():
    p = bloc(rect(2.85, 3.85, .28), 8.82, 8.95, .03, "anodise_gris").T(radial(55.55, 171)) + aux(vis12(.17), [(x, y) for x in (-1.2, 1.2) for y in (-1.65, -.35, 1.65)], 8.95).T(radial(55.55, 171))
    M = radial(55.6, 196)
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
    p = rev([(57.6, 8.62), (57.9, 8.55), (58.0, 8.25), (58.25, 7.15), (58.8, 6.35), (59.7, 5.7), (60.35, 5.4), (60.45, 5.2), (60.45, 0)], 72, f)
    # grande semelle ronde a gauche (demarreur-generateur), semelle carburant a droite, semelle basse des pompes
    p = p + revolution([(57.6, 0), (57.6, 3.75), (58.6, 3.62), (60.7, 3.30), (61.05, 3.24), (61.10, 3.18), (61.10, 0)], 48, f, seuil=25).T(repere((4.4, .85, A_E), (0, 0, -1)))
    p = p + bloc(adouci([(-5.0, -2.2), (-.4, -2.2), (-.4, 4.6), (-5.0, 4.6)], .7), 57.8, 60.75, .12, f).T(np.diag([1, 1, -1, 1.0])).T(tra(0, 0, A_E))
    p = p + bloc(adouci([(-3.4, -8.1), (3.9, -8.1), (4.4, -4.0), (-3.9, -4.0)], .8), 57.6, 60.2, .12, f).T(np.diag([1, 1, -1, 1.0])).T(tra(0, 0, A_E))
    for t in range(12):                                                                                                                                      # nervures rayonnantes
        q = extrusion([(57.7, 8.4), (58.1, 8.2), (60.2, 5.7), (60.2, 3.0), (57.7, 3.0)], -.09, .09, fin=f).T(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]]))
        p = p + q.T(rot("Z", 30 * t + 12))
    p = p + revolution([(0, 0), (0, .42), (.9, .36), (.94, .32), (.94, .16), (.7, .14), (.7, 0)], 16, f).T(repere(pe(6.4, 1.2, 58.9), (.8, 0, -.6)))
    p = p + couronne(ecrou(.17, tige_=.1, n=8), 9, 60.45, 4.9, 30, "ar", th1=150) + aux(ecrou(.26, tige_=.10), [polaire(2.85, 60 * i + 10) for i in range(6)], 61.10).T(repere((4.4, .85, A_E), (0, 0, -1)))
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
    f = "inox"; a = [pe(2.0, -4.55, 7.4), pe(3.7, -4.75, 7.9), pe(4.95, -5.95, 10.4), pe(5.35, -6.55, 16.0), pe(6.2, -7.15, 21.8), pe(6.78, -7.42, 24.6), pe(6.78, -7.45, 32.2), pe(6.78, -7.43, 37.6), pe(5.65, -7.36, 39.9), pe(6.3, -7.14, 42.6), pe(6.35, -7.12, 53.7), pe(6.2, -7.05, 57.6), pe(4.6, -6.2, 60.0)]
    b = [pe(6.7, -5.9, 25.7), pe(7.75, -6.55, 27.0), pe(7.8, -6.65, 32.2), pe(7.8, -6.63, 37.6), pe(6.35, -6.58, 39.9), pe(7.0, -6.47, 42.6), pe(7.05, -6.45, 53.7), pe(6.7, -6.4, 57.6), pe(4.9, -5.3, 60.2)]
    p = tuyau(a, .40, 1.1, 16, f) + tuyau(b, .30, 1.0, 14, f) + bloc(rect(1.5, 1.1, .25), 0, .35, .05, "nickel").T(radial(25.9, -41.5, 8.95))
    p = p + revolution([(0, 0), (0, .62), (.5, .66), (.62, .58), (2.2, .52), (2.3, .42)], 22, "nickel", seuil=50).T(repere(pe(3.0, -4.62, 7.6), np.subtract(a[2], a[1]) + np.array([.3, .1, 0]))) + couronne_locale(ecrou(.19), 2, .82, repere(pe(3.0, -4.62, 7.6), (0, 0, 1)))
    for e in (22.4, 56.6):
        i = int(np.argmin(abs(coude(a, 1.1)[:, 2] - (A_E - e)))); C_ = coude(a, 1.1); p = p + tube(-.55, .55, .39, .47, 18, f).T(repere(C_[i], norme(C_[min(i + 1, len(C_) - 1)] - C_[i - 1])))
    for q in (a[10], b[6]):                                                                                                  # passe-parois dans la paroi arriere du plenum
        p = p + revolution([(-.16, .30), (-.16, .56), (-.10, .62), (.10, .62), (.16, .56), (.16, .30)], 18, "gaine_noire", seuil=60).T(repere((q[0], q[1], A_S - 53.32), (0, 0, 1)))
    return p


def couronne_locale(piece, n, r, M, a0=0):
    return somme([piece.T(M @ tra(*polaire(r, a0 + 360 / n * i))) for i in range(n)])


def tubes_droite():
    """Tubes inox du flanc droit et du dessous : drainage, pressurisation des joints, reprise d'air."""
    P = lambda th, R, e: pol(R, th, e)
    p = tuyau([P(236, 9.3, 55.0), P(236, 9.3, 53.5), P(233, 9.25, 41.2), P(232.3, 9.5, 39.6), P(232, 9.97, 37.6), P(232, 9.97, 32.3), P(229, 9.97, 27.0), P(222, 9.75, 24.9)], .24, .8, 12, "inox_poli")
    p = p + raccord(.24, "inox").T(repere(P(236, 9.3, 55.2), (0, 0, 1))) + bloc(rect(1.1, 1.0, .2), 0, .62, .08, "alu_brut").T(radial(33.6, 232, 9.0))
    for th, R, r in ((262, 9.55, .15), (268, 9.75, .19), (275, 9.6, .15)):
        q = [P(th, 8.9, 25.6), P(th, R + .4, 26.1), P(th, R + .4, 31.5), P(th + 1, R + .4, 37.6), P(th, R - .25, 40.2), P(th, R - .35, 46.0), P(th - 1, R - .5, 54.5), P(th - 3, 8.2, 58.2)]
        p = p + tuyau(q, r, .6, 10, "inox_poli") + raccord(r, "inox").T(repere(P(th, R + .4, 26.6), (0, 0, -1)))
    for e, k in ((28.0, .4), (42.6, -.29), (50.0, -.42)):
        p = p + collier(P(262, 9.55 + k, e), (0, 0, 1), .15, polaire(1, 280) + (0,), l=.5, lp=.35, vis=False) + collier(P(268, 9.75 + k, e), (0, 0, 1), .19, polaire(1, 270) + (0,), l=.5, lp=.35)
    # tube vertical devant la cloison 3, cote gauche (vu sur le profil)
    p = p + tuyau([P(74, 9.55, 53.0), P(74, 10.3, 52.0), P(62, 10.15, 51.9), P(44, 9.75, 52.6), P(24, 9.45, 53.0), P(8, 9.45, 53.05), P(-8, 9.45, 53.05), P(-22, 9.45, 53.05), P(-35, 9.5, 52.9)], .20, .8, 10, "inox")
    for t in (38, 28):
        q = P(t, 9.60, 52.85); p = p + six_pans(.62, .55, fin="nickel").T(repere(q, np.subtract(P(t - 4, 9.55, 52.9), q)))
    return p + (tige(0, 1.55, .20, 12, "acier_usine") + tige(1.5, 2.0, .28, 12, "acier_usine")).T(repere(P(31, 9.5, 53.0), (0, 0, -1)))


def raccords_superieurs():
    """Deux raccords coudes au sommet du boitier et sonde de temperature."""
    p = Piece()
    for x, e, l in ((-1.6, 56.2, 1.6), (.9, 56.0, .55)):
        p = p + (six_pans(.8, .4, fin="alu_brut") + revolution([(.4, .36), (l, .34), (l + .05, .30)], 16, "alu_brut")).T(repere(pe(x, 8.5, e), (0, 1, 0)))
    p = p + tuyau([pe(-1.6, 9.9, 56.2), pe(-1.6, 10.45, 56.2), pe(-1.6, 10.45, 57.0)], .36, .30, 14, "alu_brut") + revolution([(0, .50), (.45, .50), (.5, .44), (.5, 0)], 18, "nickel").T(repere(pe(-1.6, 10.45, 56.95), (0, 0, -1)))
    return p + revolution([(0, .46), (.75, .46), (.8, .52), (1.1, .52), (1.15, .42), (1.15, 0)], 18, "alu_brut").T(repere(pe(.9, 9.0, 56.0), (.1, .93, .35)))


# ================================================================== harnais electriques
def harnais():
    """Faisceaux blancs du moteur, colliers bleus et connecteurs principaux. Trois maillages : cables, colliers, connecteurs."""
    c, k, q = Piece(), Piece(), Piece(); P = lambda th, R, e: pol(R, th, e)

    def fil(pts, r, cols=(), pas=None, n=8, fin="cable_blanc", patte=None):
        nonlocal c, k
        S = allege(souple(pts, pas or (.40 if r < .25 else .7)), 5.5); c = c + balaye(S, r, n, fin)
        for f in cols:
            a, t = au_long(S, f * longueur(S)[-1]); pt = patte or tuple(-np.array([a[0], a[1], 0]) / max(np.hypot(a[0], a[1]), 1e-6)); k = k + collier(a, t, r, pt, l=.42, lp=.42)
    # deux gros faisceaux du cote droit, du PCU vers les connecteurs arriere
    A = [pe(-5.35, 6.75, 8.75), P(140, 8.6, 10.4), P(163, 8.75, 10.2), P(184, 8.55, 9.9), P(204, 8.8, 10.4), P(222, 9.6, 13.5), P(228, 10.0, 18.5)]
    fil(A, .20, (.42, .72)); fil([pe(-5.35, 6.15, 7.6), P(148, 7.9, 8.8), P(166, 8.15, 9.3), P(186, 8.35, 9.4), P(206, 8.7, 10.2), P(223, 9.95, 13.4), P(229.5, 10.35, 18.5)], .20, (.5,))
    fil([P(228, 10.1, 18.5), P(218, 10.25, 22.0), P(200, 10.2, 24.4), P(180, 10.0, 25.2), P(160, 10.0, 25.7), P(135, 10.2, 27.5), P(112, 10.6, 31.0), P(102, 10.95, 35.2), P(103, 11.6, 37.8), P(106, 12.4, 41.0), P(125, 12.35, 46.3), P(150, 12.1, 48.7), P(180, 12.02, 49.0), P(202, 12.02, 48.9), P(217, 12.2, 49.3), P(231, 12.9, 51.4), P(237, 13.0, 54.0), P(238, 12.6, 56.4)],
        .33, (.13, .22, .30, .40, .48, .60, .69, .76), n=12)
    fil([P(92, 9.6, 57.2), P(103, 10.7, 56.3), P(116, 12.1, 54.4), P(135, 12.35, 52.3), P(160, 12.1, 51.3), P(182, 12.05, 51.3), P(204, 12.05, 51.1), P(217, 12.4, 51.7), P(227, 13.1, 53.2), P(231, 12.9, 55.4)], .33, (.42, .60), n=12)
    q = q + revolution([(0, .43), (.12, .47), (1.5, .44), (2.0, .345)], 16, "gaine_noire", seuil=50).T(repere(P(227.2, 9.98, 17.4), np.subtract(P(221, 10.2, 20.8), P(228, 10.05, 17.4))))
    # rameaux
    fil([P(100, 10.9, 36.4), P(110, 10.8, 38.5), P(122, 10.75, 38.7), P(136, 10.6, 38.5), P(152, 10.3, 38.0), P(168, 10.2, 38.0), P(176, 10.0, 38.6), P(174, 9.6, 40.4), P(165, 9.5, 42.0), P(158, 9.4, 44.0), P(152, 9.2, 46.6), P(147, 9.2, 47.8)], .165, (.20, .55, .70))
    fil([P(174, 10.12, 38.4), P(186, 10.0, 38.9), P(200, 9.75, 39.8), P(206, 9.45, 41.8), P(207, 9.4, 45.0)], .165, (.2, .7))
    fil([P(219, 11.0, 30.2), P(226, 11.2, 33.0), P(229, 11.05, 35.6), P(227, 10.75, 38.8), P(225, 10.8, 42.2), P(224.4, 11.4, 44.4), P(224, 12.05, 47.0), P(225, 12.05, 53.4), P(236, 12.3, 60.0), P(246, 12.5, 66.0), P(250, 12.8, 71.5)], .17, (.45, .62, .78))
    fil([P(-14, 10.6, 29.3), P(-22, 11.2, 28.6), P(-34, 11.3, 29.5), P(-42, 11.1, 32.5), P(-44, 11.05, 35.6), P(-43.5, 10.75, 38.8), P(-42.5, 10.8, 42.2), P(-42.5, 11.4, 44.4), P(-42.5, 12.05, 47.0), P(-42.8, 12.05, 53.4), P(-52, 12.3, 60.0), P(-62, 12.5, 66.0), P(-69, 12.6, 71.5)], .175, (.50, .66, .82))
    fil([pe(-1.75, -7.62, 7.1), pe(1.6, -7.9, 7.6), P(-54, 9.0, 9.6), P(-57, 8.9, 14.0), P(-57, 9.6, 21.0), P(-54, 10.7, 25.5), P(-50, 10.9, 31.0), P(-48, 11.0, 35.6), P(-47.5, 10.75, 38.8), P(-46.5, 10.8, 42.2), P(-46.4, 11.4, 44.4), P(-46.2, 12.05, 47.0), P(-46.6, 12.05, 53.4), P(-55.5, 12.35, 60.0), P(-64.5, 12.55, 66.0), P(-71, 12.7, 71.5)], .175, (.13, .55, .75))
    # cables des capteurs avant
    for s_, th in ((1, 315), (-1, 225)):
        a = polaire(5.05, th); fil([pe(a[0], a[1], 4.1), pe(a[0] * 1.04, a[1] * 1.12, 5.0), pe(a[0] * .75, -7.35, 5.9), pe(s_ * .6, -7.62, 6.6), pe(-1.7, -7.55, 7.0), pe(-4.0, -7.2, 8.4), P(230, 9.3, 11.0), P(223, 9.62, 13.6)], .125, (.52,) if s_ > 0 else ())
    fil([pe(0, -9.05, 5.4), pe(-.1, -9.55, 5.6), pe(-1.2, -9.7, 6.5), pe(-3.0, -8.8, 8.3), P(236, 9.4, 11.8), P(226, 9.85, 16.0)], .09)
    fil([pe(-6.55, -3.75, 9.05), pe(-6.5, -4.5, 9.3), pe(-6.2, -5.4, 10.2), P(219, 9.35, 12.4), P(225, 9.8, 15.5)], .15, (.55,))
    # sondes T5 : deux fils fins et leurs cosses en haut a droite de la bride C
    for i, (t, col) in enumerate(((124, "rouge_vif"), (128, "vert_vif"), (134, "or_anodise"), (138, "or_anodise"))):
        a = P(t, 9.75, 24.75); q = q + (bloc(rect(.42, .30, .05), 0, .14, .02, "or_anodise") + ecrou(.13, tige_=.08, fin="or_anodise").T(tra(0, 0, .14))).T(repere(a, (*polaire(1, t), 0), (0, 0, 1))); q = q + tige(0, .42, .075, 8, col).T(repere(a, (-.5, .3, -.8)))
        fil([a, P(t - 3, 10.2, 26.0), P(t - 12, 10.5, 28.5), P(104, 10.6, 31.5)] if i < 2 else [a, P(t, 10.3, 23.6), P(t + 6, 10.3, 22.9), P(t + 12, 9.7, 23.2), P(t + 9, 9.55, 23.6)], .07, pas=.6, n=6)
    q = q + bloc(rect(1.6, 3.6, .1), 9.45, 9.55, .02, "noir_satin").T(radial(24.9, 131))
    # connecteurs principaux arriere (deux gros), connecteurs de branche
    for th, e, R0 in ((238.2, 58.8, 12.45), (231.2, 57.8, 12.8)):
        d = (.02, .05, 1); a = np.array(P(th, R0, e)); q = q + connecteur(.78, 1.9, "acier_usine", "gaine_noire", 22, .8).T(repere(a, d)) + bloc(rect(1.75, 1.75, .15), -.1, .02, .02, "acier_usine").T(repere(a, d)) + revolution([(-1.1, 0), (-1.1, .60), (-.95, .68), (0, .68)], 22, "acier_usine").T(repere(a, d))
    for th, R, e, d in ((147, 9.2, 47.8, (0, -.5, -1)), (207, 9.4, 45.2, (0, 0, -1))):
        q = q + connecteur(.30, 1.5, "inox", "gaine_noire", 14, .7).T(repere(P(th, R, e + 1.4), (0, 0, 1)))
    q = q + connecteur(.42, 1.7, "inox", "gaine_noire", 16, .8).T(repere(P(163, 8.95, 50.4), (0, 1, 0)))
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


def boitier_allumage():
    """Boitier d'allumage haute energie, deux sorties."""
    p = bloc(rect(5.9, 3.3, .10), 0, 3.2, .06, "noir_satin").T(repere(pe(3.2, -15.9, 78.2), (0, 1, 0), (0, 0, -1)))
    for x in (2.4, 4.0):
        p = p + (six_pans(.75, .5, fin="inox") + revolution([(.5, .28), (1.4, .28), (1.4, 0)], 14, "inox") + revolution([(1.35, .24), (2.1, .2), (2.1, 0)], 12, "gaine_noire")).T(repere(pe(x, -14.3, 75.25), (0, 0, 1)))
    return p + revolution([(0, .36), (.75, .36), (.75, 0)], 16, "inox").T(repere(pe(3.2, -14.3, 81.15), (0, 0, -1)))


def balais_degivrage():
    """Porte-balais du degivrage electrique des pales : quatre balais sur les deux pistes de cuivre de la bague collectrice."""
    th = 208; M = radial(0, th, 0); X = np.eye(4); u = np.array([*polaire(1, th), 0]); w = np.array([-u[1], u[0], 0]); X[:3, 0], X[:3, 1], X[:3, 2] = w, u, (0, 0, 1)     # x tangentiel, y radial, z vers le nez
    X[:3, 3] = (0, 0, A_E); p = bloc(rect(2.5, 1.35, .18, 0, 7.23), -1.05, .28, .06, "gaine_noire", bas=.05).T(X)
    for x in (-.62, .62):
        for y in (7.0, 7.46):
            p = p + boite((x - .19, x + .19), (y - .11, y + .11), (.25, .405), "cuivre", .02).T(X)
    p = p + aux(chc(.13), [(-1.02, 7.23), (1.02, 7.23), (0, 7.23)], .28).T(X)
    p = p + bloc(adouci([(-.95, 5.0), (.95, 5.0), (1.15, 6.4), (1.15, 7.7), (-1.15, 7.7), (-1.15, 6.4)], .2), -1.20, -1.05, .03, "alu_brut").T(X) + bloc(rect(1.9, .14, .03, 0, 5.07), -6.55, -1.10, .02, "alu_brut").T(X) + bloc(rect(1.9, .9, .15, 0, 5.45), -6.70, -6.56, .02, "alu_brut").T(X)
    p = p + aux(ecrou(.22), [(-.6, 5.6), (.6, 5.6)], 0).T(X @ tra(0, 0, -6.70) @ rot("X", 180)) + connecteur(.30, .9, "inox", "gaine_noire", 14, .6).T(X @ tra(.55, 7.2, -1.20) @ rot("X", 180))
    q = (X @ np.array([.55, 7.2, -3.0, 1]))[:3]; r_ = (X @ np.array([.75, 6.6, -5.4, 1]))[:3]; s = pol(8.6, 214, 9.4)
    return p + balaye(allege(souple([q, r_, s, pol(9.5, 221, 13.0)], .5), 6), .11, 8, "gaine_noire")
