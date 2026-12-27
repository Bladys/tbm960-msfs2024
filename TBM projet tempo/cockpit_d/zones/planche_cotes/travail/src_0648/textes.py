# -*- coding: utf-8 -*-
"""textes.py : gravures (textes exacts de faits_commandes ch. 4), filets, pictogrammes et cellules des voyants de la zone. Places en mm sur la tole, lues sur les photos ramenees a plat."""
import math
import gravures as G, repere as R
from structure import vc

ENCRE = (58, 53, 49)                                     # lettres des voyants eteints


def lot(PLAN):
    g = G.Lot("planche_cotes"); B, C, D = PLAN["bas"], PLAN["colonne"], PLAN["fond"]; t = g.texte; b = lambda p, u, v, s, h, a="centre", e=.98: g.texte(p, u, v, s, h, a, "gras", etroit=e); tc = lambda p, u, v, s, h: g.texte(p, u, v, s, h, "centre", "gras", etroit=.945)      # tc : titres des colonnes, 1,3 a 1,5 fois plus d'encre que le maigre sur les photos E et V (travail/encre.py) ; CB LIGHT reste maigre (1,04). b : graisse des plaques DE ICE, train, pressurisation (comparee a la photo 03b)
    # ------------------------------------------------------------ colonne gauche
    g.trait(C, coins([(-519.5, 48.7), (-524.7, 48.7), (-533.4, 20.7), (-496.0, 20.7), (-496.0, 48.7), (-501.3, 48.7)], 2.2), .75); tc(C, -511.3, 50.9, "DISPLAY", 2.75); tc(C, -511.4, 46.0, "BACKUP", 2.75)
    g.trait(C, coins([(-522.3, 11.5), (-535.4, 11.5), (-542.6, -16.5), (-495.2, -16.5), (-495.2, 11.5), (-509.8, 11.5)], 2.2), .75); tc(C, -516.0, 11.5, "BARO", 2.85); t(C, -516.6, -13.7, "PUSH STD", 1.95)
    g.trait(C, coins([(-533.8, -26.3), (-545.0, -26.3), (-551.6, -47.0), (-551.6, -52.2), (-495.3, -52.2), (-495.3, -26.3), (-512.2, -26.3)], 2.2), .75); t(C, -523.2, -26.3, "CB LIGHT", 2.85); t(C, -523.4, -33.4, "OFF / ON", 1.95)
    g.trait(C, coins([(-537.0, -65.0), (-551.6, -65.0), (-551.6, -93.6), (-495.3, -93.6), (-495.3, -65.0), (-510.0, -65.0)], 2.2), .75); tc(C, -523.5, -62.6, "SEATS HTRS", 2.8); tc(C, -523.4, -67.5, "MASTER", 2.8); t(C, -523.6, -74.6, "OFF / ON", 1.95)
    # ------------------------------------------------------------ colonne droite
    g.trait(C, coins([(500.6, 48.2), (495.3, 48.2), (495.3, 19.6), (532.7, 19.6), (523.4, 48.2), (521.5, 48.2)], 2.2), .75); tc(C, 510.8, 50.2, "DISPLAY", 2.75); tc(C, 510.9, 45.4, "BACKUP", 2.75)
    g.trait(C, coins([(508.8, 9.9), (495.3, 9.9), (495.3, -18.0), (544.8, -18.0), (537.0, 9.9), (525.2, 9.9)], 2.2), .75); tc(C, 517.0, 9.9, "BARO", 2.85); t(C, 516.8, -14.8, "PUSH STD", 1.95)
    # ------------------------------------------------------------ plaque HOUR METER
    g.cadre(B, -525.2, 40.6, 28.6, 34.8, 2.0, .6, "ANCILL.", 2.75, "haut", 22.0, 0); t(B, -525.0, 54.4, "OFF / ON", 1.95)
    g.cadre(B, -465.0, 40.5, 82.0, 35.0, 2.0, .6, "HOUR METER", 2.9, "haut", 31.0, 0); t(B, -493.6, 49.3, "DISPLAY", 2.65)
    g.cadre(B, -404.8, 40.5, 28.6, 35.0, 2.0, .6, "MICRO", 2.75, "haut", 19.6, 0); t(B, -405.2, 54.3, "NORM / MASK", 1.9)
    # ------------------------------------------------------------ DE ICE SYSTEM
    g.cadre(B, -464.75, -24.25, 177.0, 78.0, 2.6, .7, None, 3.1, "haut", 35.4, -1.4); b(B, -466.2, 14.75, "DE ICE SYSTEM", 3.1)
    g.trait(B, coins([(-517.25, -14.0), (-517.25, 1.6), (-416.25, 1.6), (-416.25, -50.2), (-517.25, -50.2), (-517.25, -38.8)], 2.0), .7)
    for u, l1, l2 in ((-538.5, "ICE", "LIGHT"), (-494.2, "INERT", "SEP"), (-472.7, "AIRFRAME", "DE ICE"), (-450.9, "PROP", "DE ICE"), (-428.9, "WIND", "SHIELD"), (-400.3, "PITOT L/R &", "STALL HTR")): b(B, u, -5.2, l1, 3.05); b(B, u, -10.1, l2, 3.05)
    # ------------------------------------------------------------ frein de parc
    b(B, -319.7, -15.5, "OFF", 3.3); q = [dict(poly=[(-1.65, -1.55), (1.65, -1.55), (1.65, 1.55), (-1.65, 1.55)], couleur="blanc")]; g.dessin(B, -319.5, -20.7, q); g.dessin(B, -299.9, -41.3, q); g.dessin(B, -319.3, -41.4, effile(19.6, 5, 85, .9, 1.5)); b(B, -294.6, -41.2, "ON", 3.3); b(B, -288.8, -47.5, "PARK BRAKE", 3.6)      # tailles lues sur 03e et sur la photo E ; l'arc s'epaissit vers ON
    # ------------------------------------------------------------ train
    g.cadre(B, -228.9, -.4, 69.0, 90.8, 4.6, .9, None, 3.2, "haut", 34.4, .3); b(B, -228.6, 44.8, "LANDING GEAR", 3.2)
    for n, u, v in (("N", -239.4, 31.0), ("L", -248.6, 18.2), ("R", -230.4, 18.1)): g.dessin(B, u, v, [dict(texte=n, x=0, y=0, h=4.7, style="gras", couleur=ENCRE)], n=.42, nuit=False); g.cellule("TRAIN_" + n, 11.8, 11.8, "VERT", n, 4.7, "NOIR", rond=True)
    g.dessin(B, -239.4, 3.9, [dict(texte="GEAR UNSAFE", x=0, y=0, h=3.0, couleur=ENCRE)], n=.42, nuit=False); g.cellule("GEAR_UNSAFE", 26.4, 9.8, "ROUGE", "GEAR UNSAFE", 3.0, "BLANC", "normal")
    b(B, -238.5, -12.3, "CHECK", 2.9, "droite"); b(B, -238.5, -17.2, "DOWN", 2.9, "droite"); b(B, -238.5, -32.9, "LIGHT", 2.9, "droite"); b(B, -238.5, -37.8, "TEST", 2.9, "droite"); t(B, -203.0, 31.8, "UP", 2.9); t(B, -202.2, -32.8, "DN", 2.9)
    # ------------------------------------------------------------ pressurisation et air
    g.cadre(B, -153.0, 34.95, 71.2, 46.3, 2.4, .8, None, 3.0, "haut", 35.6, 0); b(B, -153.0, 57.9, "PRESSURIZATION", 3.05, "centre", .92); g.cadre(B, -153.0, -28.7, 71.2, 69.8, 2.4, .8, None, 3.05, "haut", 14.7, 0); b(B, -153.0, 6.2, "ECS", 3.05)
    b(B, -169.9, 48.6, "DUMP", 3.05); b(B, -131.9, 46.1, "BLEED", 3.05); t(B, -138.6, 34.8, "AUTO", 2.1, "droite"); t(B, -138.6, 20.9, "OFF / RST", 2.1, "droite")
    b(B, -169.8, -.2, "FAN", 3.05); b(B, -136.2, -.2, "TEMP", 3.05); u, v = -169.7, -17.4; g.arc(B, u, v, 10.4, 180, 480, .85); po = lambda a, r: (u + r * math.sin(math.radians(a)), v + r * math.cos(math.radians(a)))
    for a, r in ((180, 12.6), (249, 11.8), (304, 11.8), (358, 11.8), (411, 11.8), (480, 12.6)): g.trait(B, [po(a, 10.4), po(a, r)], .85)
    for x, y, h in ((-180.5, -10.6, 2.6), (-170.4, -4.3, 3.3), (-158.9, -9.0, 4.2), (-157.0, -24.9, 5.2)): g.dessin(B, x, y, helice(h))
    t(B, -183.7, -23.1, "AUTO", 2.15); t(B, -169.7, -31.4, "OFF", 2.5); u, v = -136.2, -18.0; r = 11.4
    for a0, a1, c, e0, e1 in ((-132, 2, (44, 142, 194), 3.1, .9), (135, -2, (178, 62, 74), 3.1, .9)): m = 20; g.trait(B, [(u + r * math.sin(math.radians(a)), v + r * math.cos(math.radians(a))) for a in [a0 + (a1 - a0) * i / m for i in range(m + 1)]], e0, "bleu" if a0 < 0 else "rose", ep_fin=e1)
    b(B, -169.3, -41.2, "CABIN CTRL", 2.8); g.dessin(B, -136.3, -40.7, pare_brise())
    for c, x in (("CEN_034", 60.3), ("CEN_038", 252.3)):
        for i, y in enumerate((9.7, -3.65, -17.0)): g.dessin(B, x, y, [dict(poly=[(-4.0, -.58), (4.0, -.58), (4.0, .58), (-4.0, .58)], couleur="blanc")], "%s_%02d" % (c, i + 1), n=1.86)
    # ------------------------------------------------------------ prise statique, RAM AIR
    for i, s in enumerate(("ALTERNATE", "STATIC", "SOURCE")): t(B, 283.6, -21.9 - 5.1 * i, s, 2.75)
    t(B, 283.6, -38.4, "PULL TO", 2.1); t(B, 283.6, -42.0, "ACTIVATE", 2.1)
    r = lambda s, x, y, h, st="normal": dict(texte=s, x=x, y=y, h=h, style=st, couleur="rouge"); g.dessin(B, 355.3, -55.6, [r("RAM AIR", .4, 5.0, 3.85), r("PULL TO", 3.6, -1.9, 2.75), r("OPEN", 3.6, -6.6, 2.75), dict(poly=[(-12.6, -7.6), (-12.6, -1.8), (-7.9, -4.7)], couleur="rouge")], n=.31, nuit=False)
    # ------------------------------------------------------------ prises de droite et du dessous
    g.cadre(B, 447.8, -31.8, 60.4, 32.4, 1.6, .7, None, 3, "haut", 13.6, -.2); g.dessin(B, 447.6, -15.6, pile(7.6, 4.4)); x, y = -303.8, -259.05; g.trait(D, coins([(x - .2, y - 4.75), (x - 25.7, y - 4.75), (x - 25.7, y + 4.75), (x + 25.7, y + 4.75), (x + 25.7, y - 4.75), (x + 19.0, y - 4.75)], 1.9), .55); g.dessin(D, -317.7, -259.1, pile(8.4, 4.6)); g.trait(D, [(-285.6, y + 3.5), (-285.6, y - 5.1)], .35)      # cadre de la prise USB [M, photos D et E]
    # ------------------------------------------------------------ faces lumineuses des poussoirs
    return g


def effile(R, a0, a1, e0, e1, n=16):
    """Arc de rayon R centre sur l'origine, angles comptes depuis le haut vers la droite, epaisseur de e0 a e1."""
    A = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]; E = [(e0 + (e1 - e0) * k / n) / 2 for k in range(n + 1)]; d = [((R + e) * math.sin(x), (R + e) * math.cos(x)) for x, e in zip(A, E)] + [((R - e) * math.sin(x), (R - e) * math.cos(x)) for x, e in reversed(list(zip(A, E)))]
    return [dict(poly=[(d[k], d[k + 1], d[2 * n + 1 - k - 1], d[2 * n + 1 - k])[j] for j in range(4)], couleur="blanc") for k in range(n)]


def coins(P, r, k=3):
    """Ligne ouverte aux angles arrondis."""
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        ax, ay, cx, cy = a[0] - b[0], a[1] - b[1], c[0] - b[0], c[1] - b[1]; la, lc = math.hypot(ax, ay), math.hypot(cx, cy); q = min(r, la * .45, lc * .45); p0, p1 = (b[0] + ax / la * q, b[1] + ay / la * q), (b[0] + cx / lc * q, b[1] + cy / lc * q); out += [tuple((1 - s) ** 2 * p0[i] + 2 * s * (1 - s) * b[i] + s * s * p1[i] for i in (0, 1)) for s in [j / k for j in range(k + 1)]]
    return out + [P[-1]]


def helice(h):
    """Ventilateur a quatre pales en virgule."""
    L = []
    for i in range(4):
        a = math.pi / 2 * i; c, s = math.cos(a), math.sin(a); pale = [(0, 0), (.10, .20), (.06, .42), (-.04, .52), (.16, .56), (.38, .47), (.44, .30), (.36, .16), (.20, .07)]; L.append(dict(poly=[(h * (x * c - y * s), h * (x * s + y * c)) for x, y in pale], couleur="blanc"))
    return L + [dict(cercle=(0, 0, h * .09), couleur="blanc")]


def pile(l, h):
    """Batterie avec un eclair (prise USB de charge)."""
    a, b = l / 2, h / 2; return [dict(ligne=[(-a, -b), (a, -b), (a, b), (-a, b)], ep=.5, boucle=True, couleur="blanc"), dict(poly=[(a + .25, -b * .4), (a + 1.0, -b * .4), (a + 1.0, b * .4), (a + .25, b * .4)], couleur="blanc"), dict(poly=[(.35 * b, .85 * b), (-.55 * b, -.12 * b), (-.05 * b, -.12 * b), (-.35 * b, -.85 * b), (.55 * b, .12 * b), (.05 * b, .12 * b)], couleur="blanc")]


def pare_brise():
    """Desembuage : pare-brise large en haut, trois ondes qui sortent par le bas (photo A)."""
    arc = [(3.35 * math.sin(math.radians(a)) / math.sin(math.radians(62)), 1.25 + 1.1 * (math.cos(math.radians(a)) - math.cos(math.radians(62))) / (1 - math.cos(math.radians(62)))) for a in range(-62, 63, 12)] + [(3.35, 1.25)]
    onde = lambda x: [(x + .26 * math.sin(2 * math.pi * k / 10), -2.35 + 3.2 * k / 10) for k in range(11)]; return [dict(ligne=[(-1.65, -2.2)] + arc + [(1.65, -2.2)], ep=.5, couleur="blanc")] + [dict(ligne=onde(x), ep=.42, couleur="blanc") for x in (-.95, 0, .95)]
