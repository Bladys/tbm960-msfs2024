# -*- coding: utf-8 -*-
"""textes.py : gravures et voyants de la zone, poses avec socle/gravures.py. Textes exacts de faits_commandes ; places relevees sur les photos 01a, 01c, 04a, 04c."""
import math
import numpy as np
import gravures as GR, matieres as MA, repere as R
import bandeau as BA, ecrans as EC

IMMATRICULATION = "N530VX"                             # a changer ici : immatriculation gravee sur la plaque CEN_006
C_HS = (240, 104, 62); GRIS_P = (186, 187, 184)


def pictogramme():
    """Main du pilote, avion de face et piste, dans un cercle (releve sur 04c) ; mm autour du milieu du cercle."""
    k = 14.8 / 850.0; q = lambda L: [((x - 505) * k, (500 - y) * k) for x, y in L]; c = GRIS_P; n = tuple(int(x) for x in MA.F["planche"][0])
    sect = lambda a0, a1: dict(poly=[(r * k * math.cos(math.radians(a)), r * k * math.sin(math.radians(a))) for r, A in ((424, np.linspace(a0, a1, 60)), (362, np.linspace(a1, a0, 60))) for a in A], couleur=c); T = [sect(155, 230.5), sect(309, 478.5)]; noir = lambda L, ep: dict(ligne=q(L), ep=ep * k, couleur=n)
    T += [dict(poly=q([(142, 300), (175, 245), (222, 192), (280, 148), (304, 158), (250, 335)]), couleur=c), dict(poly=q([(316, 165), (330, 170), (276, 350), (262, 344)]), couleur=c), dict(poly=q([(346, 177), (360, 182), (306, 358), (292, 354)]), couleur=c)]
    T += [dict(poly=q([(376, 188), (425, 205), (440, 225), (520, 250), (572, 275), (585, 300), (590, 440), (560, 475), (505, 503), (470, 480), (432, 455), (412, 400), (400, 365), (385, 352), (370, 378), (330, 364)]), couleur=c), dict(cercle=(*q([(357, 350)])[0], 11 * k), couleur=n), dict(poly=q([(520, 335), (545, 365), (552, 408), (512, 452), (478, 412), (476, 372), (497, 350)]), couleur=n)]
    T += [dict(poly=q([(588, 285), (604, 310), (632, 325), (634, 355), (622, 375), (626, 405), (598, 458), (590, 445), (606, 400), (598, 345)]), couleur=c), noir([(586, 280), (598, 340), (606, 400), (594, 452)], 7)]
    T += [dict(poly=q([(166, 572), (180, 546), (196, 568), (440, 592), (452, 525), (480, 508), (530, 508), (556, 525), (570, 592), (812, 568), (822, 546), (846, 572), (838, 594), (560, 625), (505, 638), (450, 625), (172, 584)]), couleur=c), dict(cercle=(*q([(505, 570)])[0], 62 * k), couleur=c), noir([(480, 532), (500, 526)], 13), noir([(512, 526), (532, 532)], 13)]
    T += [dict(ligne=q([(376, 540), (448, 548)]), ep=13 * k, couleur=c), dict(ligne=q([(632, 540), (562, 548)]), ep=13 * k, couleur=c)] + [dict(poly=q([(x - 17, 618), (x + 17, 618), (x + 17, 668), (x - 17, 668)]), couleur=c) for x in (364, 645)] + [noir([(x - 4, 622), (x - 4, 640)], 7) for x in (364, 645)] + [dict(ligne=q([(505, 635), (505, 700)]), ep=22 * k, couleur=c)]
    p = [(x, y) for x, y in [(248, 850), (300, 810), (385, 757), (630, 757), (712, 806), (758, 852)]]; a = [(505 + 425 * math.cos(math.radians(t)), 500 + 425 * math.sin(math.radians(t))) for t in np.linspace(54, 126, 13)]
    return T + [dict(poly=q(p + a), couleur=c)] + [dict(poly=q(z), couleur=n) for z in ([(499, 752), (511, 752), (512, 768), (498, 768)], [(494, 784), (516, 784), (518, 806), (492, 806)], [(488, 828), (522, 828), (524, 866), (486, 866)], [(483, 900), (527, 900), (530, 935), (480, 935)])]


def lot(E, B, HS):
    g = GR.Lot("planche_centre"); X, V = BA.X_, BA.V_; n = BA.ZG + .06; t = lambda x, v, s, h, **k: g.texte(B, -x, v, s, h, style="gras", n=n, **k)
    # GMC 711 : legendes de la platine (x en mm vers la gauche de l'avion, comme mes releves)
    for x, v, s in ((100.2, 5.3, "HDG"), (62.2, 5.3, "CRS1"), (-18.0, 5.3, "ALT SEL"), (-127.0, 5.3, "CRS2"), (-84.6, 13.4, "SPD"), (-77.3, 7.4, "FMS"), (-91.7, 7.4, "MAN"), (-67.4, 10.0, "DN"), (-67.4, -15.9, "UP")): t(x, v, s, 3.1 if s not in ("FMS", "MAN", "DN", "UP") else 2.9)
    for x, s in ((100.2, "PUSH SYNC"), (62.2, "PUSH DIR"), (-18.0, "PUSH SYNC"), (-84.6, "PUSH IAS-MACH"), (-127.0, "PUSH DIR")): t(x, -19.3, s, 1.95)
    for x in (49.9, 30.3, -5.9, -113.7): g.trait(B, [(-x, 17.0), (-x, -21.6)], .75, n=n)
    g.dessin(B, 67.4, -3.0, [dict(poly=q_, couleur="blanc") for q_ in ([(-1.5, 8.0), (1.5, 8.0), (0, 10.4)], [(-1.5, -8.0), (1.5, -8.0), (0, -10.4)], [(-.275, -8.2), (.275, -8.2), (.275, 8.2), (-.275, 8.2)])], n=n)      # fleche double, d'une seule maille
    x, y, *_ = BA.BOUTONS["CEN_025"]; a = math.radians(-BA.ANGLE_SPD); g.trait(B, [(X(x) + r * math.sin(a), V(y) + r * math.cos(a)) for r in (7.7, 11.6)], 1.15, noeud="CEN_027", n=BA.ZG + 2.65 + .06)      # index de la couronne, livree sur FMS
    # touches : le texte suit la touche
    for c, (s, x, y) in BA.TOUCHES.items():
        u, v = X(x), V(y); z = BA.ZG + BA.HT + .06; cadre = s in ("AP", "YD", "AT"); g.texte(B, u, v, s, 2.5 if not cadre else 2.35, style="gras", noeud=c, n=z, etroit=.95)
        if cadre: g.cadre(B, u, v, 7.6, 4.6, .3, .38, noeud=c, n=z, coins=1)
    # ecrans : triangles des douze touches
    for (cx, t_) in ((-EC.CX, "GAU_010"), (0.0, "CEN_030"), (EC.CX, "DRO_002")):
        for i, x in enumerate(EC.XT): g.dessin(E, cx + x, EC.YT + 1.2, [dict(poly=[(-1.9, -1.15), (1.9, -1.15), (0, 1.15)], couleur="blanc")], noeud="%s_%02d" % (t_, i + 1), n=3.2 + .06)
    # MD302 : logo de la molette ; alarmes : mots sombres sur le verre
    u, v = BA.MD[0], BA.MD[1] - 20.9; g.dessin(B, u, v, [dict(poly=[(4.6 * math.cos(a), 3.1 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], couleur="blanc"), dict(poly=[(-3.1, -1.5), (-2.2, 1.55), (-1.25, 1.55), (-.15, -.1), (1.15, 1.55), (2.2, 1.55), (3.1, -1.5), (2.2, -1.5), (1.55, .45), (-.05, -1.5), (-1.55, .45), (-2.2, -1.5)], couleur="noir")], noeud="GAU_008", tourne=33, n=BA.MD[4] + BA.ZMD + 16.3 + .07, nuit=False)
    for (c, u, v), s, q in zip(BA.MW, ("MASTER\nWARNING", "MASTER\nCAUTION"), ([74, 4, 18], [92, 34, 8])): g.texte(B, u, v, s, 2.55, style="gras", couleur=q, nuit=False, noeud=c, n=BA.SM + .10, interligne=1.55)
    # plaquettes
    u, v, l, h = BA.ETIQ; z = .4 + .06; hc = 3.0; x0 = u - l / 2 + 2.75; P = 4.75
    for s, st, a, li in (("USE OF", "large", 0, 1), ("HOMESAFE", "large_gras", 5.5873, 1), ("FUNCTION", "large", 13.9, 1), ("RESTRICTED TO SITUATIONS", "large", 0, 0), ("OF", "large", 0, -1), ("PILOT INCAPACITATION", "large_gras", 2.3275, -1)): g.texte(B, x0 + a * hc, v + li * P, s, hc, "gauche", st, nuit=False, n=z)
    u, v, l, h = BA.IMMAT; g.texte(B, u, v, IMMATRICULATION, 6.95, style="italique_gras", etroit=1.11, nuit=False, n=BA.HI + .06)
    # HOMESAFE
    g.trait(HS, [(11.5 * math.sin(a), 11.5 * math.cos(a)) for a in np.radians(np.linspace(-111, 111, 49))], 1.25, couleur="orange", n=.05); L = "HOMESAFE"; w = [.827, .891, .954, .764, .764, .827, .7, .764]; s = np.cumsum([0] + w); tot = s[-1]; T = []
    for i, c in enumerate(L): a = math.radians(270 - 62 + 124 * (s[i] + w[i] / 2) / tot); T.append(dict(texte=c, x=11.95 * math.cos(a), y=11.95 * math.sin(a), h=3.05, style="gras", couleur=C_HS, tourne=math.degrees(a) - 270))
    g.dessin(HS, 0, 0, T, n=.09); g.texte(HS, -21.5, -2.7, "PRESS\nAND\nHOLD", 2.15, couleur="orange", interligne=1.58, n=.05); g.dessin(HS, 24.8, -3.4, pictogramme(), n=.05); return g
