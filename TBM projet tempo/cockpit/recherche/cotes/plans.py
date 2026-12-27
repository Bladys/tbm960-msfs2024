# -*- coding: utf-8 -*-
"""Plans de la planche dans le repere P (face des ecrans verticale) et passage au repere H du fuselage"""
import json, numpy as np
from duo import proj, sur_plan, rayon, tri
from mire import lu, CR
w = json.load(open("grand2.json")); CAMS = {k: np.array(w[k]) for k in "DEABF"}; TH = -w["t"][0]; C, S = np.cos(TH), np.sin(TH); Y0, A0 = 13.5 + w["t"][4], -113.26 + w["t"][5]
def H(P):
    """P -> H, symetrie imposee : dx = lacet = roulis = 0"""
    P = np.atleast_2d(np.asarray(P, float)); y, a = P[:, 1] - 13.5, P[:, 2] + 113.26; return np.stack([P[:, 0], Y0 + C * y - S * a, A0 + S * y + C * a], 1)
def Pinv(X):
    X = np.atleast_2d(np.asarray(X, float)); y, a = X[:, 1] - Y0, X[:, 2] - A0; return np.stack([X[:, 0], 13.5 + C * y + S * a, -113.26 - S * y + C * a], 1)
T2 = np.tan(w["gt"][4])
def plan(nom, h=0.):
    """point et normale (vers le pilote) ; h : hauteur au-dessus du plan, en pouces"""
    n = np.array([0, 0, -1.]) if nom != "bas" else np.array([0, np.sin(w["gt"][4]), -np.cos(w["gt"][4])])
    p = dict(bandeau=[0, 19, -114.67], ecran=[0, 13.5, -113.26], colonne=[0, 13.5, -113.20], bas=[0, w["gt"][2], w["gt"][3]])[nom]; return np.array(p) + h * n, n
def lit(crop, u, v, pl, h=0.):
    im, q = lu(crop, u, v); return sur_plan(CAMS[im], [q], *plan(pl, h))[0]
if __name__ == "__main__":
    print("inclinaison %.2f deg ; Y0 %.3f A0 %.3f ; plan du bas %.2f deg dans P, %.2f deg dans H" % (np.degrees(TH), Y0, A0, np.degrees(w["gt"][4]), np.degrees(w["gt"][4] + TH)))
    L = []
    def a(nom, crop, u, v, pl, h=0.): p = lit(crop, u, v, pl, h); q = H(p)[0]; print("%-26s %s h %.2f  P x %7.3f y %7.3f | H y %7.3f a %8.3f" % (nom, crop, h, p[0], p[1], q[1], q[2]))
    print("--- AFCS, photo A, touches (h .08)")
    for n, u, v in (("HDG", 261, 365), ("APR", 320, 366), ("NAV", 386, 366), ("FD", 459, 367), ("AP", 519, 368), ("YD", 578, 368), ("ALT", 652, 368), ("VS", 725, 369), ("FLC", 937, 370), ("AT", 549, 415), ("BC", 320, 461), ("BANK", 458, 462), ("XFR", 549, 462), ("VNV", 723, 463)): a(n, "a2", u, v, "bandeau", .08)
    for n, u, v in (("molette HDG", 262, 431), ("molette CRS1", 387, 431), ("molette ALT", 651, 433), ("molette SPD", 885, 432), ("molette CRS2", 1013, 435), ("molette BARO", 132, 438)): a(n, "a2", u, v, "bandeau", .6)
    a("roue DN/UP", "a2", 785, 417, "bandeau", .25); a("LVL", "a2", 555, 303, "bandeau", .1)
    for n, u in (("sep1", 429), ("sep2", 492), ("sep3", 612), ("sep4", 967)): a(n, "a2", u, 415, "bandeau", .0)
    for n, u, v in (("cadre BARO hg", 78, 392), ("cadre BARO bd", 192, 475), ("plaque HomeSafe hg", 220, 288), ("plaque HomeSafe bd", 440, 322)): a(n, "a2", u, v, "bandeau")
    print("--- bandeau gauche, photo A")
    for n, u, v in (("MASTER WARNING", 695, 269), ("MASTER CAUTION", 802, 269)): a(n, "a1", u, v, "bandeau", .15)
    for n, u, v in (("MD LCD g hg", 952, 148), ("MD LCD g bd", 1126, 287), ("MD LCD d hg", 1174, 150), ("MD LCD d bd", 1361, 286), ("MD capteur", 1146, 136)): a(n, "a1", u, v, "bandeau")
    a("MD molette", "a1", 1138, 297, "bandeau", .6)
    print("--- colonnes, photo A")
    for n, c, u, v, h in (("DISPLAY BACKUP g", "a1", 282, 585, .3), ("SEATS HTRS inter", "a1", 285, 728, .3), ("BARO g", "a1", 1490, 275, .6), ("DISPLAY BACKUP d", "a3", 1171, 597, .3), ("BARO d", "a3", 1185, 713, .6)): a(n, c, u, v, "colonne" if n != "BARO g" else "bandeau", h)
    print("--- vide-poches, photo A")
    for n, u, v in (("hg", 120, 118), ("bd", 863, 342)): a("vide-poches " + n, "a3", u, v, "bandeau")
    print("--- bas, photo A")
    for n, c, u, v, h in (("GTC1 bouton haut", "a2", 771, 1270, .5), ("GTC1 bouton bas", "a2", 770, 1478, .5), ("GTC1 touche 1", "a2", 771, 1338, .08), ("GTC1 touche 2", "a2", 771, 1380, .08), ("GTC1 touche 3", "a2", 771, 1421, .08), ("GTC1 capteur", "a2", 753, 1225, 0), ("GTC1 LCD hg", "a2", 317, 1240, 0), ("GTC1 LCD bd", "a2", 715, 1488, 0), ("DUMP", "a2", 72, 1263, .3), ("BLEED", "a2", 188, 1258, .3), ("CONTROL", "a2", 72, 1415, .5), ("TEMP", "a2", 170, 1415, .5), ("MICRO/MASK", "a1", 672, 1130, .3), ("INERT SEP", "a1", 369, 1338, .1), ("trou du tube gauche", "a1", 943, 1190, 0), ("CREW MUSIC SOURCE", "a3", 931, 1140, .3), ("CREW MUSIC prise", "a3", 983, 1140, .1), ("USB", "a3", 940, 1300, 0)): a(n, c, u, v, "bas", h)
