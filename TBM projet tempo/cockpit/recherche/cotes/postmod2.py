# -*- coding: utf-8 -*-
import sys, json, numpy as np
sys.argv = ["postmod.py", "rien"]
RV = json.load(open("postmod_cam.json"))
from postmod import *
from plans import CAMS, lu, CR
from duo import tri, rayon
json.dump(RV, open("postmod_cam.json", "w")); cV = np.array(RV["V"])
print("== voyants MASTER, trois photos")
for nom, uv, L in (("MASTER WARNING", (427.2, 31), [("y3", (558, 308, 617, 351)), ("y1", (590, 369, 638, 407))]), ("MASTER CAUTION", (459, 42.4), [("y3", (634, 308, 691, 351)), ("y1", (660, 369, 710, 407))])):
    for cr, (u0, v0, u1, v1) in L:
        im, q = lu(cr, (u0 + u1) / 2, (v0 + v1) / 2); p, e = tri(CAMS[im], q, cV, np.array(uv)); h = H(p)[0]; pied = plan("bandeau")[0]; print("  ", nom, "V x", im, np.round(h, 2), "ecart %.2f in ; saillie %.2f in" % (e, pied[2] - p[2]))
# --- figure 7.3.6 du manuel
A = [(T(n, .07), t, 1., "T%d" % n) for n, t in ((1, (395.75, 485.75)), (2, (415, 487.25)), (3, (434.25, 488.5)), (4, (453.5, 489.5)), (5, (473.75, 490.5)), (8, (540, 495)), (9, (562.5, 495.75)), (10, (586.75, 497)))]
A += [(bas(10.42, 8.36), (566.25, 536.25), 1.2, "LG hg"), (bas(10.41, 4.98), (546.25, 636.25), 1.5, "LG bg"), (haut("INERT SEP", "bas", .1), (322.5, 585), 1.5, "INERT"), (haut("touche sans gravure à gauche d'INERT SEP", "bas", .1), (303.75, 582.5), 1.5, "touche"), (haut("AIRFRAME DE ICE", "bas", .1), (343.75, 588), 1.2, "AIRF"), (mdv(1, 1), (526.2, 171.3), 1.5, "MD hg"), (mdv(1, -1), (525.4, 234.5), 1.5, "MD bg")]
c = cam("P, figure 7.3.6", A, (649, 933), 900., 900., 150., [(14, 24, -138), (8, 24, -136), (18, 26, -140), (12, 26, -150)], (-.6, -.3, 0, .3, .6), (-.4, -.15, .1, .35)); RV["P"] = list(map(float, c))
for h in (0, .3): dit("BACKUP, tete rouge h %.1f" % h, c, (344.5, 352), "colonne", h)
for h in (.5, .65): dit("BARO, face h %.2f" % h, c, (332, 385.75), "colonne", h)
dit("SEATS HTRS", c, (329, 466.25), "colonne", .05)
quad("cadre BACKUP", c, [(338.25, 337.5), (362, 337.5), (359.25, 364), (330, 364)], "colonne"); quad("cadre BARO", c, [(327, 374), (358.75, 375), (356.25, 403.75), (315.75, 403.75)], "colonne"); quad("cadre SEATS", c, [(308, 444.5), (353.75, 445.5), (351.75, 475.5), (306.25, 473.25)], "colonne")
for n, uv in (("plaque, haut", (352.5, 308.75)), ("plaque, coin bg", (303, 491)), ("plaque, coin bd", (352.5, 492.5))): dit(n, c, uv, "colonne")
dit("CB LIGHT, poussoir", c, (318.75, 517.5), "bas", .05); quad("cadre CB LIGHT", c, [(312, 503), (336.75, 503), (327.5, 533.75), (305, 532.5)], "bas"); dit("DISPLAY", c, (347, 520), "bas", .05); quad("cadre HOUR METER", c, [(343.75, 506.25), (405, 510.5), (398.75, 540), (335, 533.75)], "bas"); dit("MICRO, garde", c, (422.5, 523.75), "bas", .3)
# --- bandeau de N960JB
k = lambda n: haut("GMC 711, touche " + n, "bandeau", .08)
A = [(k(n), t, 1.2, n) for n, t in (("HDG", (657.5, 143.5)), ("APR", (701.5, 144)), ("NAV", (755, 143)), ("FD", (816, 141.5)), ("AP", (870, 141)), ("YD", (924, 141)), ("ALT", (996, 140.5)), ("VS", (1070, 140)), ("AT", (894, 183)), ("BC", (697, 221)), ("BANK", (809.5, 223.5)), ("XFR", (891.5, 225)), ("VNV", (1061.5, 230.5)))]
gm = pt("GMC 711 (commande du pilote automatique), cadre"); A += [(gm + [5.32, .85, 0], (605, 125), 1.5, "GMC hg"), (gm + [5.32, -.85, 0], (602.5, 240), 1.5, "GMC bg"), (mdv(1, 1), (252, 102), 1.5, "MD hg"), (mdv(-1, 1), (499.5, 97), 1.5, "MD hd"), (mdv(1, -1), (249, 218), 1.5, "MD bg"), (mdv(-1, -1), (495, 228.5), 1.5, "MD bd"), (vis("PFD 1", 1), (504, 269), 2, "P1 hd"), (vis("PFD 1", 0), (69, 263), 2, "P1 hg"), (vis("MFD", 0), (598, 275), 2, "M hg")]
c = cam("N, N960JB", A, (1151, 647), 900., 600., 25., [(8, 22, -132), (12, 24, -136), (4, 20, -130), (8, 20, -140)], (-.6, -.3, 0, .3, .6), (-.4, -.15, .1, .35)); RV["N"] = list(map(float, c))
for h in (0, .1, .2): dit("LVL, face h %.1f" % h, c, (555.5, 201), "bandeau", h)
quad("LVL, face", c, [(537.5, 179), (575, 179), (574, 222.5), (535, 222.5)], "bandeau"); dit("micro, 7 trous", c, (560.5, 117.5), "bandeau"); quad("plaque d'immatriculation", c, [(868.5, 60), (1011, 54), (1008, 108.5), (865, 111)], "bandeau"); quad("etiquette HomeSafe", c, [(663.5, 75), (850, 65), (848.5, 108.5), (662, 114)], "bandeau")
dit("MASTER WARNING h .5", c, (138, 190), "bandeau", .5); dit("MASTER CAUTION h .5", c, (184, 191), "bandeau", .5)
json.dump(RV, open("postmod_cam.json", "w"))
