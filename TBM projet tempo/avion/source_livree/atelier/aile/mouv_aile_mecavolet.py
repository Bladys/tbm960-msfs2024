# -*- coding: utf-8 -*-
"""Mecanisme des volets : contours a plat des trois rails et des chariots (mm, dans le plan du rail : s vers l'arriere, h vers le haut depuis l'axe virtuel), et mouvement des groupes propres a ce module.
numpy seul : lu par pieces_aile_mecavolet.py (Blender) et par les controles (hors Blender)."""
import math
import numpy as np
import cotes_aile as G
RAD = math.pi / 180
sh = lambda R, ph: (R * math.sin(ph * RAD), R * math.cos(ph * RAD))                 # point au rayon R et a l'angle ph (deg depuis la verticale, + vers l'arriere)
arc = lambda R, a, b, pas=3.0: [sh(R, a + (b - a) * k / max(1, math.ceil(abs(b - a) / pas))) for k in range(max(1, math.ceil(abs(b - a) / pas)) + 1)]


def aire(C): x, y = np.asarray(C, float).T; return .5 * float(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)))


def coins(P, pas=30.0):
    """contour ferme : points (s, h) gardes tels quels, points (s, h, r) = coins arrondis au rayon r ; rendu dans le sens direct"""
    m = len(P); out = []; Q = [np.array(p[:2], float) for p in P]
    for i, p in enumerate(P):
        r = p[2] if len(p) > 2 else 0.0; a, b, c = Q[i - 1], Q[i], Q[(i + 1) % m]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lv < 1e-6: continue
        u, v = u / max(lu, 1e-9), v / lv; ang = math.acos(np.clip(u @ v, -1, 1))
        if r < .05 or ang > math.pi - .04: out.append(tuple(b)); continue
        d = min(r / math.tan(ang / 2), .49 * lu if len(P[i - 1]) > 2 else .98 * lu, .49 * lv if len(P[(i + 1) % m]) > 2 else .98 * lv); r = d * math.tan(ang / 2); w = u + v; w /= np.linalg.norm(w); o = b + w * r / math.sin(ang / 2); p0, p1 = b + u * d - o, b + v * d - o
        t0 = math.atan2(p0[1], p0[0]); dt = (math.atan2(p1[1], p1[0]) - t0 + math.pi) % (2 * math.pi) - math.pi; k = max(1, math.ceil(abs(dt) / RAD / pas)); out += [(o[0] + r * math.cos(t0 + dt * j / k), o[1] + r * math.sin(t0 + dt * j / k)) for j in range(k + 1)]
    R = [q for j, q in enumerate(out) if math.dist(q, out[j - 1]) > .02]; return R if aire(R) > 0 else R[::-1]


def rond(s, h, r, n=16, a0=0.0): return [(s + r * math.cos(2 * math.pi * k / n + a0), h + r * math.sin(2 * math.pi * k / n + a0)) for k in range(n)]


def oblong(R, e0, e1, a, b, pas=2.6, nb=7, re=None):
    """rainure en arc de cercle : du rayon R - e0 au rayon R + e1, centres des bouts aux angles a et b ; bouts en demi-cercle (demi-ellipse si re)"""
    m, l = R + (e1 - e0) / 2, (e0 + e1) / 2; rb = l if re is None else re; P = arc(R - e0, a, b, pas); c = np.array(sh(m, b)); u, t = np.array(sh(1, b)), np.array([math.cos(b * RAD), -math.sin(b * RAD)])
    P += [tuple(c - u * l * math.cos(q) + t * rb * math.sin(q)) for q in np.linspace(0, math.pi, nb + 2)[1:-1]]; P += arc(R + e1, b, a, pas); c = np.array(sh(m, a)); u, t = np.array(sh(1, a)), np.array([math.cos(a * RAD), -math.sin(a * RAD)])
    P += [tuple(c + u * l * math.cos(q) - t * rb * math.sin(q)) for q in np.linspace(0, math.pi, nb + 2)[1:-1]]; return P if aire(P) > 0 else P[::-1]


# ================================================================== rail interieur, d'apres la figure 7.2.5 C redressee (gabarit) ; poches sur la face vers le bout d'aile (t = +7), fond a t = -3
EP = G.EP_RAIL / 2                                                                  # demi-epaisseur 7 mm
DG = G.L_GLISSIERE / 2                                                              # demi-largeur de la glissiere 12 mm
RG = 11.8                                                                           # rayon des galets : 0,2 mm de jeu de chaque cote (Ø 23,6 pour une glissiere de 24)
FOND_I, FOND_E = -3.0, 3.0                                                          # t du fond des poches : ame de 4 mm
GLISSE = dict(I=(-11.5, 41.5), E=(-9.8, 43.2), C=(-6.4, 31.4))                      # centres des bouts de la glissiere (deg)
R_C = 272.0                                                                         # rayon du rail central [E] : 260 dans les cotes communes, « interpole, jamais mesure » ; a 260 le bout du rail percerait le carenage mobile
RI = dict(
    contour=coins([(-322, 425, 13), (-277, 362.5, 9), (-229, 358.4, 3), (-214, 350.3, 6), (-7, 317), (207, 282.6, 9), (303, 297), (311, 299.4), (317.2, 303.4), (321.8, 309), (324.6, 316), (325.4, 323.4), (324.4, 331), (321.6, 338)] + arc(470, 42.3, 12.6, 3.0)
                  + [(-60, 494), (-200, 531), (-318, 561.8, 8), (-329, 549, 11), (-316, 530, 9), (-152, 445.5, 9), (-151, 412, 9), (-165, 402.5, 9), (-256, 402, 30)], 16),
    glissiere=oblong(438, DG, DG, *GLISSE["I"], nb=11), bande=oblong(438, DG + 12.5, DG + 12.5, *GLISSE["I"], nb=10, re=24.0),
    poches=dict(
        bras_haut=coins([(-293, 541.5, 3.5), (-107, 448.8, 5)] + arc(465.5, -11.8, -.4, 3.8) + [(3, 473.8, 3), (-60, 487.4), (-79, 492.4, 5), (-82.5, 477, 8), (-94, 472.5, 9), (-105.5, 478.5, 8), (-108.5, 500.3, 5), (-198, 524), (-200.5, 512.5, 8), (-212, 508.6, 9), (-223.6, 514.5, 8), (-227, 531.7, 5), (-293, 549, 3.5)]),
        gousset=coins([(-146, 411, 6), (-124, 413.5, 6), (-116, 424, 6), (-116, 443, 6), (-146, 458, 6)]),
        ame=coins([(-80, 336.8, 8), (197.5, 292.1, 7)] + [(*sh(411, 28.7), 6)] + arc(411, 26.5, -8.6, 3.0) + [(*sh(411, -11.2), 7)]),
        bras_bas=coins([(-206, 356.8, 6), (-147, 347.2, 6), (-147, 393, 6), (-206, 394.5, 6)]), devant=coins([(-121, 343.2, 6), (-87.5, 337.8, 6), (-87.5, 400.5, 6), (-121, 401, 6)]),
        arriere=coins([(209.5, 291.4, 5), (271, 300.2, 5)] + arc(410, 40.2, 33.0, 3.6) + [(*sh(410, 30.7), 5)])),
    trous=[("oreille", -309, 552, 5.5), ("oreille", -293.5, 401, 5.5), ("allege", 60, 364, 25), ("allege", -9, 375, 25), ("moyen", 150, 363, 8), ("moyen", 172, 347, 8), ("moyen", 128, 334, 8), ("moyen", 150, 318, 8),
           ("petit", -212, 517.5, 4), ("petit", -94, 484, 4), ("petit", -134, 354, 3.2), ("support", -249, 374.5, 11)])
SUPPORT_I = dict(centre=(-249.0, 374.5), l=48.6, h=31.0, trous=[(-265.7, 382.5), (-232.3, 382.5), (-265.7, 366.5), (-232.3, 366.5)])      # patte a quatre boulons de la fourche (33,4 x 16 mm, comme les trous du rail externe)
# ================================================================== rail exterieur, d'apres la vraie piece photographiee ; poches vers le fuselage (t = -7), fond a t = +3
def _bande_e(a, b):
    """bande nue autour de la glissiere : 4 mm dessous, 5,3 puis 10 mm dessus"""
    P = oblong(270, DG + 4, DG + 5.3, a, b, nb=10, re=17.0); return [tuple(np.array(p) * (1 + (4.7 / 287.3 if math.hypot(*p) > 280 else 0) * min(1, max(0, (math.degrees(math.atan2(*p)) - 2) / 8)))) for p in P]


RE = dict(
    contour=coins([(-215.6, 209.6), (-208, 206.0), (-200, 204.8), (-62, 191.6), (110, 157.2), (132, 153.2, 9), (197, 166), (208.6, 171), (216, 179), (219.3, 189), (217, 199.5)] + arc(296, 44.6, 3.6, 3.4)
                  + [(-83, 316), (-150, 333), (-203, 346.6, 7), (-219.4, 344, 9), (-219.4, 327.4, 9), (-203, 324.8, 12), (-98.5, 290.5, 10), (-109, 233.6, 10), (-191.5, 256, 10), (-199, 226.8, 5), (-212, 226.8, 6), (-218.8, 218, 6)], 16),
    glissiere=oblong(270, DG, DG, *GLISSE["E"], pas=3.0, nb=11), bande=_bande_e(*GLISSE["E"]),
    poches=dict(
        a=coins([(-196, 327.4, 5), (-166, 317.6, 5), (-166, 331.2, 5), (-196, 338.8, 5)]), b=coins([(-150, 313.4, 5), (-88, 293.4, 5), (-88, 309.6, 5), (-150, 326.6, 5)]),
        c=coins([(-69, 288, 4)] + arc(290, -11.8, -2.6, 3.0) + [(-4.0, 296.0, 3.5), (-60, 307.6, 5), (-69, 300, 5)]),
        ame=coins([(-57.5, 194.4, 7), (108, 161.3), (124, 158.6, 7), (141.8, 198.2, 3.5)] + arc(251.4, 32.7, -8.2, 3.2) + [(-48.5, 246, 6)]),
        arriere=coins([(142.4, 164.9, 5), (177, 172.6, 5), (178.6, 178.6, 3)] + arc(251.4, 42.6, 38.1, 2.6) + [(151.8, 203.6, 4)]),
        d1=coins([(-186, 206.6, 6), (-169.6, 205, 6), (-163.6, 242.6, 6), (-178.4, 246, 6)]), d2=coins([(-152.5, 203.8, 6), (-124.0, 201.6, 6), (-122.6, 229.6, 7), (-146.5, 236, 6)]),
        d3=coins([(-116.6, 201.2, 4.5), (-105.8, 200.2, 4.5), (-106.4, 213, 5), (-103.4, 225.4, 4), (-115.6, 228.4, 5)]), d4=coins([(-84.6, 198.2, 5), (-65.8, 196.6, 5), (-64.6, 221, 5), (-71.4, 229, 5), (-84.6, 226, 5)])),
    trous=[("oreille", -209, 336, 4.5), ("oreille", -208, 216, 4.5), ("palier", -78, 252, 14.0), ("allege", -18, 217, 24), ("allege", 52, 207, 24), ("moyen", 106, 217, 7.5), ("moyen", 128, 204, 7.5), ("moyen", 86, 184, 7.5), ("moyen", 108, 172, 7.5),
           ("petit", 69, 177, 2.2), ("petit", -159, 325, 3.4), ("petit", -78.5, 305, 3.4), ("petit", -79.5, 281, 3.4), ("petit", -99, 233.5, 2.6), ("petit", -58.6, 230.5, 2.6), ("bague", -95, 209, 3.2),
           ("support", -186.8, 244, 2.6), ("support", -155, 234.4, 2.6), ("support", -191.3, 229, 2.6), ("support", -159.6, 219.4, 2.6)])
SUPPORT_E = dict(centre=(-173.1, 231.7), incl=-17.0, l=48.6, h=31.0, trous=[(-186.8, 244), (-155, 234.4), (-191.3, 229), (-159.6, 219.4)])
# ================================================================== rail central, d'apres les photos de l'aile droite et de l'aile gauche : boucle a glissiere, ame basse a poche allongee, V de deux jambes a poche triangulaire, bossage a boulon, pied avant
RC = dict(
    contour=coins([(-250, 281, 6), (-196, 246.5, 60), (-104, 231.5, 60), (0, 224.4, 60), (90, 219.6, 40)] + [tuple(np.array(sh(R_C, 31.4)) + 18.5 * np.array([math.cos(q * RAD), math.sin(q * RAD)])) for q in (-100, -74, -48, -22, 6, 32, 58.6)]
                  + arc(R_C + 18.5, 28.4, -13.6, 3.4) + [(-88, 286, 12), (-104, 293.5, 5), (-134, 294.2, 4), (-138, 290.6, 6), (-196, 290.0, 6), (-203, 294.6, 4), (-250, 294.6, 4)]),
    glissiere=oblong(R_C, DG, DG, *GLISSE["C"], pas=3.0), bande=oblong(R_C, DG + 4.0, DG + 4.0, *GLISSE["C"], pas=3.0),
    poches=dict(v=coins([(-222, 271.6, 5), (-186, 252, 30), (-126, 241.6, 9), (-140, 280.5, 9), (-222, 281, 3.4)]), gousset=coins([(-108, 239.6, 8), (-62, 233.6, 8), (-45, 246.5, 7), (-89, 266, 12), (-104, 262.5, 9)]),
                basse=coins([(-22, 230.2, 6), (60, 223.2, 5)] + arc(R_C - 20.0, 13.4, -3.6, 3.4) + [(-22, 243.6, 6)])),
    trous=[("boulon", -118, 279, 6.5), ("oreille", -236, 287.5, 4.2)])


# ================================================================== chariots : reperes locaux du volet au repos (mm) ; les points sont releves sur les photos des deux faces, cales sur les deux axes de galets
def _cale(P, a0, b0, a1, b1):
    """similitude qui porte les pixels a0, b0 sur les points a1, b1 (mm), h vers le bas dans l'image ; le rayon d'un coin (troisieme nombre) suit l'echelle"""
    a0, b0, a1, b1 = (complex(*q) for q in (a0, b0, a1, b1)); k = (b1 - a1) / (b0 - a0); return [((a1 + k * (complex(*p[:2]) - a0)).real, (a1 + k * (complex(*p[:2]) - a0)).imag, *[r * abs(k) for r in p[2:]]) for p in P]


def _apx(x, y, r, a, b, n): return [(x + r * math.cos((a + (b - a) * i / n) * RAD), y + r * math.sin((a + (b - a) * i / n) * RAD)) for i in range(n + 1)]      # arc en pixels, angles dans le sens des aiguilles


GAL = {k: [sh(r, math.degrees(math.atan2(*q))) for q in L] for k, r, L in (("I", 438.0, G.RAIL_INTERNE["galets"][0]), ("E", 270.0, G.RAIL_EXTERNE["galets"][0]))}; GAL["C"] = [sh(R_C, G.RAIL_CENTRAL["galets"][0])]      # centres des galets, volet rentre
ECR = {k: G.RAILS[k].sht(G.ecrou(G.RAILS[k], 0.0)) for k in "IE"}                    # centre de l'ecrou, volet rentre (s, h, t)
_ci = lambda P: _cale(P, (339, 647), (997, 628), *GAL["I"])                          # photo 2148564 (face volet du chariot interieur)
_ce = lambda P: _cale(P, (333, 738), (1008, 712), *GAL["E"])                         # photo 2148581 (face rail du chariot exterieur)
CHARIOT_I = dict(contour=coins(_ci([(62, 482, 28), (321, 121, 26), (514, 121, 24), (700, 289), (760, 329), (830, 361), (900, 377), (1000, 380), (1052, 371)] + _apx(1097, 408, 43, -100, 38, 5) + [(1114, 472), (1108, 522), (1109, 577), (1116, 627), (1130, 657)] + _apx(1135, 722, 46, -62, 90, 5) + [(700, 773), (290, 765, 30)]), 20),
                 boulons=_ci([(120, 475), (675, 398), (684, 717), (1095, 410), (1133, 718)]), bloc=_ci([(347, 163), (500, 160), (353, 388), (508, 384)]))
CHARIOT_E = dict(contour=coins(_ce(_apx(207, 592, 68, 138, 212, 4) + [(346, 226)] + _apx(395, 158, 52, 165, 270, 4) + _apx(637, 160, 52, 270, 378, 4) + [(800, 262), (1062, 454)] + _apx(1040, 516, 62, -52, 22, 3) + [(1085, 575), (1080, 607), (1087, 648), (1105, 690)] + _apx(1082, 758, 52, -22, 90, 4) + [(480, 804), (420, 806)] + _apx(335, 740, 84, 66, 172, 4) + [(244, 708)]), 20),
                 boulons=_ce([(208, 592), (800, 340), (1040, 515)]), bloc=_ce([(398, 160), (640, 162), (384, 510), (626, 517)]))
T_AME, T_FACE = 27.0, 30.0                                                          # |t| de l'ame des chariots : face vers le rail, face vers le volet (27 dans la fiche : la vis de 16 mm, dans le plan t = 17,5, descend a 25,5 ; ame de 3 mm derriere elle)

# ================================================================== verins : distances le long de la vis depuis le pivot (mm)
VERIN = dict(I=dict(r_vis=8.0, r_tube=9.2, r_nez=8.85, collier=(104.0, 117.0, 10.2), bout_tube=160.0, fil=(150.0, 441.0), bout=(436.0, 454.0), nut=(-25.5, 17.0)),
             E=dict(r_vis=6.3, r_tube=8.4, r_nez=7.6, collier=(119.0, 126.5, 10.2), bout_tube=138.0, fil=(130.0, 304.0), bout=(300.0, 312.0), nut=(-16.0, 13.6)))      # nut : ce que l'ecrou occupe le long de la vis, de part et d'autre de ses tourillons

# ================================================================== carenages : face exterieure des six demi-coques (mm, repere du rail)
QUILLES = dict(                                                                      # quille mobile abaissee de 7 mm au plus sous le bout des rails (tolerance des cotes : 12 mm)
    I=[(0, 262.5), (150, 261.5), (225, 265), (300, 271.5), (336, 277.3), (392.5, 382)], C=[(0, 210.5), (70, 208.6), (140, 207.2), (220, 215), (317, 232), (363, 316)], E=[(0, 151), (70, 148.2), (132, 146.6), (200, 150), (262, 157), (308, 236)])
QUILLES_FIXES = dict(                                                                # [M] vrai TBM 960 F-HAHF (photo EB237554, camera calee a 3,6 mm pres sur les trois carenages mobiles), nez E confirme sur N883CA ; I cache par la trappe en avant de s = -210 : nez des cotes, courbe [E] a l'image des deux autres
    I=[(-390, 352), (-374, 336), (-350, 318), (-310, 299), (-265, 283.5), (-210, 272.5), (-154, 267.5), (-78, 264), (-10, 262.5)],
    C=[(-341, 297), (-333, 286), (-317, 270.5), (-302, 259.5), (-268, 245.5), (-233, 235.5), (-197, 227.5), (-160, 220.5), (-62, 211), (-10, 210.6)],
    E=[(-311, 236), (-299, 222), (-275, 209.5), (-257, 201.5), (-237, 194), (-216, 186.5), (-178, 177.5), (-147, 171), (-112, 164), (-64, 155.5), (-10, 151.5)])
SECTION = dict(                                                                      # demi-largeurs (-1 : cote fuselage, 1 : cote bout d'aile) et profondeur, de la base a la quille
    C=[(-1, 0), (-.945, .06), (-.86, .2), (-.775, .42), (-.70, .62), (-.56, .81), (-.32, .95), (0, 1.0), (.32, .95), (.56, .81), (.70, .62), (.775, .42), (.86, .2), (.945, .06), (1, 0)],
    I=[(-1, 0), (-.95, .06), (-.885, .2), (-.82, .42), (-.75, .64), (-.65, .83), (-.47, .95), (-.14, .99), (.20, 1.0), (.52, .97), (.76, .865), (.89, .68), (.94, .45), (.957, .2), (.972, .06), (1, 0)],
    E=[(-1, 0), (-.94, .07), (-.86, .22), (-.76, .42), (-.62, .615), (-.38, .803), (-.02, .945), (.34, .995), (.58, 1.0), (.80, .955), (.93, .84), (.985, .66), (1.0, .42), (1.0, .2), (1.0, 0)])
FLANC_E = 7.5                                                                        # [M] F-HAHF : bord haut du flanc exterieur du carenage mobile E, sous la peau du volet (mm) ; la plaque de bout du volet le recouvre et descend plus bas (VOLET._lame)
JOINT = dict(fixe=-10.0, mobile=0.0)                                                 # joint droit de 10 mm entre les deux moities
N_SECTION = 32                                                                       # segments d'une section, moitie de chaque cote de la quille
# poupe fermee : les deux flancs convergent jusqu'a une arete arrondie (rayon 4 a 6 mm) dans le plan t = ARETE. [M] a +-5 mm : N2PD vu de l'arriere (vis, contours, arete), convergence et pli de N961PG et XO125 vus d'en bas (pli adouci a 45 mm de l'arete, 30 mm en E cote fuselage)
ARETE = dict(I=13.0, C=-9.0, E=-15.0); R_ARETE = dict(I=6.0, C=4.0, E=5.0)
LARGEURS = dict(                                                                     # (distance d en avant du bord arriere, demi-largeur depuis l'arete) : cote fuselage, cote bout d'aile. I cote fuselage : plus plein, le bout du rail passe la
    C=([(45, 10.5), (55, 11.5), (75, 13.3), (155, 20.3), (240, 27.8), (320, 33.2), (356, 35.0)], [(45, 16.0), (55, 17.9), (75, 21.0), (155, 33.0), (240, 45.7), (320, 55.8), (356, 59.0)]),
    I=([(30, 27.0), (45, 32.0), (85, 37.5), (200, 43.0), (320, 45.0)], [(45, 17.5), (55, 19.3), (75, 22.0), (155, 31.0), (240, 38.4), (320, 42.3), (380, 43.0)]),
    E=([(30, 11.0), (40, 12.6), (75, 17.0), (155, 27.8), (240, 38.7), (293, 45.0)], [(45, 25.0), (62, 32.0), (90, 37.0), (320, 37.0)]))
POUPE = dict(C=(.5, .5, 0.0), I=(.3, .55, 8.0), E=(.4, .4, 0.0))                      # section au ras de l'arete : amincissement vers le bas du cote fuselage, du cote bout d'aile, et devers de l'arete vers le fuselage (mm, en bas) [M] N2PD : la facette claire de l'arete passe de 11,5 a 4,6 mm (C), de 16 a 9 (E), de 14 a presque rien (I)
FACETTE = dict(C=(5.7, 2.4), I=(7.0, -2.6), E=(8.0, 4.5))                              # [M] N2PD : l'arete est une facette tournee vers l'arriere, demi-largeur en haut et en bas (mm) : 11,5 -> 4,6 mm (C), 16 -> 9 (E), 14 -> 0 aux sept dixiemes de la hauteur (I)
D_MOBILE = dict(I=(0, .6, 2.2, 4.4, None, 28, 40, 50, 65, 85, 115, 160, 220), C=(0, .5, 1.9, 3.8, 14, None, 40, 50, 65, 85, 115, 160, 220), E=(0, .6, 2.4, 4.8, 13, None, 38, 48, 58, 70, 92, 112, 160)); D_DROIT = 110.0
PHI_FIXE = (0, 2.2, 4.7, 7.5, 11, 15.6, 22.4, 31.6, 42, 53, 65, 77, 90)              # stations de la moitie fixe : u = 1 - cos(phi), resserrees vers le nez


def _lin(P, s):
    """ligne douce par les points (s, h) : interpolation cubique monotone par morceaux"""
    P = np.array(P, float); x, y = P[:, 0], P[:, 1]; d = np.diff(y) / np.diff(x); m = np.r_[d[0], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0), d[-1]]; s = np.asarray(s, float); i = np.clip(np.searchsorted(x, s) - 1, 0, len(x) - 2); l = x[i + 1] - x[i]; u = (s - x[i]) / l
    return (1 + 2 * u) * (1 - u) ** 2 * y[i] + u * (1 - u) ** 2 * l * m[i] + u * u * (3 - 2 * u) * y[i + 1] + u * u * (u - 1) * l * m[i + 1]


def _plans(k):
    o = np.array(G.RAILS[k].pt(0, 0, 0)); return o, *[np.array(G.RAILS[k].pt(*e)) - o for e in np.eye(3)]


def h_peau(k, s, t, face="b"):
    """hauteur h (mm) de la peau exterieure au point (s, t) du repere du rail"""
    o, es, eh, et = _plans(k); s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); h = np.full(s.shape, 300.0); f = G.y_haut if face == "h" else G.y_bas
    for _ in range(14): P = o + s[..., None] * es + h[..., None] * eh + t[..., None] * et; h = h + (np.asarray(f(P[..., 0].ravel(), P[..., 2].ravel())).reshape(s.shape) - P[..., 1]) / G.H_VOLET[1] * 25.4
    return h


def s_bf(k):
    """abscisse s du bord de fuite du volet dans le plan du rail"""
    s, x = 300.0, G.RAILS[k].x
    for _ in range(12): q = G.RAILS[k].pt(s, float(h_peau(k, s, 0.0)), 0); s += (float(q[2]) - float(G.a_bf(float(q[0])))) * 25.4
    return s


def _s_levre(k):
    """abscisse s de la levre d'intrados de l'aile dans le plan du rail"""
    s = -110.0
    for _ in range(8): s += (float(G.RAILS[k].pt(s, 300, 0)[2]) - float(G.LEVRE_B(np.array([G.RAILS[k].x]))[0])) * 25.4
    return s


def _section(k):
    """section lissee, coupee en N_SECTION segments a pas de rotation presque egal : (a, b) du bord fuselage a la quille (b = 1) puis au bord bout d'aile"""
    D = G.CARENAGES[k]; w, p = (D["t"][1] - D["t"][0]) / 2, D["prof"]; Q = np.array(SECTION[k]) * (w, p); E = np.r_[2 * Q[:1] - Q[1:2], Q, 2 * Q[-1:] - Q[-2:-1]]; L = []; u = np.linspace(0, 1, 40, endpoint=False)[:, None]
    for i in range(1, len(E) - 2):      # Catmull-Rom centripete
        a, b, c, d = E[i - 1:i + 3]; t0 = 0.0; t1 = t0 + math.dist(a, b) ** .5; t2 = t1 + math.dist(b, c) ** .5; t3 = t2 + math.dist(c, d) ** .5; t = t1 + (t2 - t1) * u; A1, A2, A3 = (t1 - t) / t1 * a + t / t1 * b, (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c, (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
        B1, B2 = (t2 - t) / t2 * A1 + t / t2 * A2, (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3; L.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    X = np.concatenate(L + [Q[-1:]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; n = 900; g = np.linspace(0, l[-1], n + 1); X = np.stack([np.interp(g, l, X[:, i]) for i in (0, 1)], 1); r = int(9.0 / (l[-1] / n)); z = np.arange(-r, r + 1) / r; z = (1 - z * z) ** 2; z /= z.sum()
    X = np.stack([np.convolve(np.r_[2 * X[0, i] - X[r:0:-1, i], X[:, i], 2 * X[-1, i] - X[-2:-r - 2:-1, i]], z, "valid") for i in (0, 1)], 1); X[:, 1] *= p / X[:, 1].max(); X[0], X[-1] = Q[0], Q[-1]; j = int(np.argmax(X[:, 1])); R = []      # lissage sur 9 mm : aucun meplat entre les points releves
    for A, m in ((X[:j + 1], N_SECTION // 2 - 2), (X[j:], N_SECTION // 2 - 2)):
        d = np.diff(A, axis=0); l = np.linalg.norm(d, axis=1); f = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); c = np.r_[0, np.cumsum(.72 * np.abs(np.gradient(f)) / np.abs(np.gradient(f)).sum() + .28 * l / l.sum())]; g = np.linspace(0, c[-1], m + 1); R.append(np.stack([np.interp(g, c, A[:, i]) for i in (0, 1)], 1))
    S = []      # deux niveaux de plus pres de la base : arrondi du coin haut de la poupe et petite levre
    for A, sg in ((R[0] / (w, p), 1), (R[1][::-1] / (w, p), -1)): z = np.array([q for q in (.035, .095, .165, .24) if np.abs(A[:, 1] - q).min() > .02][:2]); S.append(np.concatenate([A[:1], np.stack([np.interp(z, A[:, 1], A[:, 0]), z], 1), A[1:]])); S[-1] = S[-1][np.argsort(S[-1][:, 1], kind="stable")][::sg]
    return np.concatenate([S[0], S[1][1:]])


SECTIONS = {k: _section(k) for k in "ICE"}


def demi_largeur(k, cote, d):
    """distance (mm) entre l'arete de la poupe et le flanc (cote 0 : fuselage, 1 : bout d'aile), a la distance d en avant du bord arriere : quart de rond, droite tangente, puis la courbe relevee"""
    T = LARGEURS[k][cote]; d = np.asarray(d, float); r = R_ARETE[k]; x, y = T[0][0] - r, T[0][1]; f = math.atan2(y, x) + math.acos(r / math.hypot(x, y)); xt, yt = r + r * math.cos(f), r * math.sin(f)
    return np.where(d < xt, np.sqrt(np.clip(r * r - (r - d) ** 2, 0, None)), np.where(d < T[0][0], yt + (d - xt) * (y - yt) / (T[0][0] - xt), _lin(T, np.minimum(d, T[-1][0]))))


def _bord_arriere(k):
    """bord arriere de la moitie mobile dans le plan du rail : s en fonction de la profondeur b (0 base, 1 quille) ; droit et oblique, coin haut et coin bas arrondis"""
    Q = QUILLES[k]; (se, he), (sh_, hh) = Q[-2], Q[-1]; b = np.linspace(0, 1, 401); s = se + (1 - b) * (sh_ - se) - (15 * np.clip(1 - b / .22, 0, 1) ** 2 if k == "E" else (7 if k == "C" else 3) * np.clip(1 - b / .09, 0, 1) ** 2)      # [M] F-HAHF : coin haut vif en C, rayon 11 mm en E
    u, v = np.array([sh_ - se, hh - he]) / math.dist((se, he), (sh_, hh)), np.array([Q[-3][0] - se, Q[-3][1] - he]) / math.dist(Q[-3], (se, he)); q = math.acos(float(u @ v)) / 2; r = 9.0; l = r / math.tan(q); o = np.array([se, he]) + (u + v) / np.linalg.norm(u + v) * r / math.sin(q); a0, a1 = (math.atan2(*(np.array([se, he]) + e * l - o)[::-1]) for e in (u, v)); a1 = a0 + (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; A = o + r * np.stack([np.cos(np.linspace(a0, a1, 60)), np.sin(np.linspace(a0, a1, 60))], 1)      # [M] coin bas : rayon 8 a 10 mm
    P = (hh - he) * (1 - b); y = A[:, 1] - A[-1, 1]; z = P < y[0]; s[z] = np.interp(P[z], y[::-1], A[::-1, 0]); return b, s


def stations(k):
    """distances d (mm) en avant du bord arriere, de l'arete au joint ; la station None est celle ou le bord de fuite du volet passe, a 4 mm pres"""
    b, s = _bord_arriere(k); d0 = float(s[0]) - s_bf(k) + 4; return np.array([d0 if d is None else d for d in D_MOBILE[k]]), d0


def coque(k, moitie):
    """points (stations du nez vers l'arriere, section, 3) de la face exterieure, en mm dans le repere du rail ; j = 0 : base cote fuselage"""
    D = G.CARENAGES[k]; t0, t1 = D["t"]; S = SECTIONS[k]; a, b = S.T; tm, w = (t0 + t1) / 2, (t1 - t0) / 2; m = len(a); jq = N_SECTION // 2
    if moitie == "fixe":
        Q = QUILLES_FIXES[k]; s0, s1 = Q[0][0], JOINT["fixe"] + dict(I=1.0, C=1.0, E=3.0)[k]; u = 1 - np.cos(np.radians(PHI_FIXE)); s = np.repeat((s0 + (s1 - s0) * u)[:, None], m, 1); f = np.sqrt(np.clip(1 - (1 - u) ** (2.6 if k == "C" else 2), 0, 1)); bout = dict(I=20.0, C=3.0, E=8.0)[k]; g = f * dict(I=1.3, C=1.0, E=1.7)[k]; g = g / (1 + g ** 9) ** (1 / 9) if k != "C" else g; g = g / g[-1]      # plan : [M] vraie piece du carenage central et XO125, plus plein qu'une ellipse
        tl, tr = bout + (t0 - bout) * (np.minimum(1, 1.07 * f) if k == "E" else f), bout + (t1 - bout) * g; t = tl[:, None] + (tr - tl)[:, None] * (a[None] + 1) / 2
        q = _lin([(s0, 0.0)] + [(x, float(h_peau(k, x, tm)) - y) for x, y in Q[1:]] + [(s1 + 1, float(h_peau(k, s1, tm)) - Q[-1][1])], s[:, 0])[:, None]
        hb = h_peau(k, s, t); lv = _s_levre(k); h = hb - (.8 if k == "E" else .4) - 1.9 * np.clip((s - lv) / 30, 0, 1) * (1 - b[None]) - b[None] * q      # derriere la levre de l'aile, 2,3 mm de jeu sous le nez du volet, qui glisse la
        return np.stack([s, h, t], -1)
    Q = QUILLES[k]; (se, he), (sh_, hh) = Q[-2], Q[-1]; dd, d0 = stations(k); B, F = _bord_arriere(k); bs = (b[:jq + 1] + b[::-1][:jq + 1]) / 2; bs = np.r_[bs, bs[::-1][1:]]; L = []; te = s_bf(k); f0, f1 = FACETTE[k]; FAC = lambda b_, x: np.clip(f0 + (f1 - f0) * b_, 0, None) * np.interp(x, [0, .6, 2.2, 4.4, 14, 34, 60], [0, .84, 1.0, 1.06, 1.1, .9, 0]) * np.sqrt(np.clip(1 - (np.clip(b_ - .9, 0, 1) / .1) ** 2, 0, 1))
    for d in np.r_[dd, 1e9]:
        z = np.clip(1 - d / 100, 0, 1) ** 2; bb = b * (1 - z) + bs * z; aa = np.r_[np.interp(bb[:jq], b[:jq + 1], a[:jq + 1]), a[jq], np.interp(-bb[jq + 1:], -b[jq:], a[jq:])]; fin = np.interp(bb, B, F); v = 0 if d <= D_DROIT else (d - D_DROIT) / (float(F[0]) - D_DROIT)
        s = fin - d if d <= D_DROIT else (fin - D_DROIT) * max(0.0, 1 - v); dl = fin - s if d < 1e8 else 0 * s + 1e3; z = np.clip((dl - 50) / 90, 0, 1); dw = np.minimum(dl + (float(F[0]) - fin) * z * z * (3 - 2 * z), 999); tl, tr = ARETE[k] - demi_largeur(k, 0, dw), ARETE[k] + demi_largeur(k, 1, dw); t = (tl + tr) / 2 + aa * (tr - tl) / 2
        q0, q1, dv = POUPE[k]; z = np.clip(1 - dl / 70, 0, 1); z = z * z * (3 - 2 * z); prof = 1 - 8.0 / ((hh - he) * 1.05); v = np.sqrt(np.clip(1 - (np.clip(bb - prof, 0, 1) / (1 - prof)) ** 2, 0, 1)); cote = np.sign(np.arange(m) - jq); v = v * (1 - np.where(cote < 0, q0, q1) * bb ** 1.3); t = np.where(np.minimum(dl, 999) < 70, (tl + tr) / 2 + (aa * (1 - z) + 0 * v) * (tr - tl) / 2 + cote * np.maximum(v * z * (tr - tl) / 2, z * FAC(bb, dl)) - dv * bb * z, t)      # vers l'arete la section devient une lame a bas rond, fermee par la facette
        if k == "E": t = np.where((aa >= .98) & (dl >= 90), tr, np.minimum(t, tr))
        hb = h_peau(k, np.minimum(s, te - 4), t); g = np.clip((s - te + 4) / (sh_ - te + 4), 0, 1); hb = hb * (1 - g) + hh * g; kq = _lin(list(Q[:-1]) + [(sh_, he + (he - Q[-3][1]) / (se - Q[-3][0]) * (sh_ - se))], s)
        if k == "E": hb = hb - np.where(np.arange(m) > jq, FLANC_E * np.clip((dl - 92) / 20, 0, 1), 0)
        h = hb - .4 - bb * (hb - kq)
        if k == "I": h -= 1.5 * np.clip((s - 300) / 35, 0, 1) * (1 - bb) ** 8      # pres du bord de fuite la levre touchait la peau du volet
        L.append(np.stack([s, h, t], -1))
    return np.array(L[::-1])


def flanc(k, cote, s):
    """t (mm) du bord haut de la moitie mobile, cote fuselage (0) ou bout d'aile (1), a l'abscisse s : la peau d'intrados du volet s'arrete au-dessus de cette ligne"""
    P = coque(k, "mobile")[:, 0 if cote == 0 else -1]; return np.interp(s, P[:, 0], P[:, 2])


# ================================================================== groupes et mouvement
U = G.U_VOLET
C3 = {k + str(i + 1): G.RAILS[k].pt(*GAL[k][i], 0.0) for k in "IE" for i in (0, 1)}; C3["C"] = G.RAIL_C.pt(*GAL["C"][0], 0.0)
R3 = dict(I1=438.0, I2=438.0, E1=270.0, E2=270.0, C=R_C)
A_I, A_E = G.arbre(G.RAIL_I), G.arbre(G.RAIL_E)
GROUPES = {"GALET_" + k: dict(anim="volet", parent="VOLET", origine=tuple(c)) for k, c in C3.items()}
GROUPES.update({"BIELLE_%d" % i: dict(anim="volet", parent="AILE", origine=tuple(G.BIELLES[i][0])) for i in range(5)})
GROUPES.update(ARBRE_I=dict(anim="volet", parent="VERIN_VOLET_I", origine=tuple(A_I)), ARBRE_E=dict(anim="volet", parent="VERIN_VOLET_E", origine=tuple(A_E)))


def tour_galet(k, d): return d * (R3[k] / RG + 1.0)                                  # degres autour de l'axe du galet, dans le repere du volet : roule sans glisser sur la paroi haute de la glissiere


def pose(M, e):
    """matrices absolues des groupes du module"""
    d = G.VOLET_MAX * e["volet"]; n = 360.0 * G.tours(d); P = {}
    for k, c in C3.items(): P["GALET_" + k] = M["VOLET"] @ G.matrice(c, c + U, tour_galet(k, d))
    ai, ae = G.applique(M["VERIN_VOLET_I"], A_I), G.applique(M["VERIN_VOLET_E"], A_E)      # les boitiers pivotent un peu : les bouts des bielles suivent
    for i, (p, q) in enumerate(G.BIELLES):
        p1, q1 = ai if i == 1 else p, ai if i == 0 else (ae if i == 4 else q); fixe, mob, m1 = (q, p, p1) if i == 1 else (p, q, q1); P["BIELLE_%d" % i] = (G.vise(fixe, mob, fixe, m1) if i in (0, 1, 4) else np.eye(4)) @ G.matrice(p, q, n)
    P["ARBRE_I"] = M["VERIN_VOLET_I"] @ G.matrice(A_I, A_I + U, n); P["ARBRE_E"] = M["VERIN_VOLET_E"] @ G.matrice(A_E, A_E + U, n); return P


def vis_au_volet(k, n=17):
    """axe de la vis dans le repere du volet au repos, a n etats de 0 a 1 : [(origine, direction, distance pivot-ecrou)] en mm (s, h) ; degage les chariots et sert aux controles"""
    r = G.RAILS[k]; p = np.array(r.sht(G.pivot(r)))[:2]; L = []
    for e in np.linspace(0, 1, n):
        d = G.VOLET_MAX * e; u = np.array(r.sht(G.ecrou(r, d)))[:2] - p; l = float(np.linalg.norm(u)); c, s = math.cos(d * RAD), math.sin(d * RAD); R = np.array([[c, -s], [s, c]]); L.append((R @ p, R @ u / l, l))
    return L
