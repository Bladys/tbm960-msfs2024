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
        bras_haut=coins([(-293, 541.5, 3.5), (-107, 448.8, 5)] + arc(465.5, -11.8, -.4, 3.8) + [(3, 473.8, 3), (-60, 487.4), (-79, 492.4, 5), (-82.5, 477, 8), (-94, 472.5, 9), (-105.5, 478.5, 8), (-108.5, 500.3, 5), (-198, 524), (-200.5, 512, 8), (-212, 506, 9), (-224, 512, 8), (-227, 531.7, 5), (-293, 549, 3.5)]),
        gousset=coins([(-146, 411, 6), (-124, 413.5, 6), (-116, 424, 6), (-116, 443, 6), (-146, 458, 6)]),
        ame=coins([(-80, 336.8, 8), (197.5, 292.1, 7)] + [(*sh(411, 28.7), 6)] + arc(411, 26.5, -8.6, 3.0) + [(*sh(411, -11.2), 7)]),
        bras_bas=coins([(-206, 356.8, 6), (-147, 347.2, 6), (-147, 393, 6), (-206, 394.5, 6)]), devant=coins([(-121, 343.2, 6), (-87.5, 337.8, 6), (-87.5, 400.5, 6), (-121, 401, 6)]),
        arriere=coins([(209.5, 291.4, 5), (271, 300.2, 5)] + arc(410, 40.2, 33.0, 3.6) + [(*sh(410, 30.7), 5)])),
    trous=[("oreille", -309, 552, 5.5), ("oreille", -296, 399, 5.5), ("allege", 60, 364, 25), ("allege", -9, 375, 25), ("moyen", 150, 363, 8), ("moyen", 172, 347, 8), ("moyen", 128, 334, 8), ("moyen", 150, 318, 8),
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
        c=coins([(-69, 288, 4)] + arc(290, -11.8, -1.6, 3.4) + [(3, 294.6, 2.4), (-60, 307.6, 5), (-69, 300, 5)]),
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
    glissiere=oblong(R_C, DG, DG, *GLISSE["C"], pas=3.0), bande=oblong(R_C, DG + 5.5, DG + 5.5, *GLISSE["C"], pas=3.0),
    poches=dict(v=coins([(-222, 272.4, 7), (-186, 252, 30), (-126, 241.6, 9), (-140, 280.5, 9), (-222, 281, 5)]), gousset=coins([(-108, 239.6, 8), (-62, 233.6, 8)] + arc(R_C - 19.5, -8.6, -8.5) + [(-46, 246, 8), (-89, 266, 12), (-104, 262.5, 9)]),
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
