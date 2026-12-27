# -*- coding: utf-8 -*-
"""Place des pieces d'APRES modification : camera de l'image video V (V0XP a 2616 s), de la figure 7.3.6 du manuel (P) et du bandeau de N960JB (N).
Points d'appui : pieces communes aux deux normes, deja mesurees (elements.py)."""
import json, sys, numpy as np
from scipy.spatial.transform import Rotation as R
import elements as EL
from plans import H, Pinv, plan
from duo import proj, sur_plan
from grand import resection
E = {d["nom"]: d for d in EL.E}
def pt(nom): d = E[nom]; return Pinv([d["x"], d["y"], d["a"]])[0]
def haut(nom, pl, h): return pt(nom) + h * plan(pl)[1]
md = pt("MD302, cadre"); T2 = np.tan(EL.w["gt"][4]); gt = EL.w["gt"]
def bas(x, yp, h=0.): return np.array([x, yp, gt[3] + (yp - gt[2]) * T2]) + h * plan("bas")[1]
def mdv(sx, sy): return md + np.array([sx * 2.61, sy * 1.045, 0])
gd = EL.duo["t"]; EC = {"PFD 1": pt("PFD 1 (GDU 1250W gauche), cadre"), "MFD": pt("MFD (GDU 1250W milieu), cadre"), "PFD 2": pt("PFD 2 (GDU 1250W droit), cadre")}
def vis(e, q): return EC[e] + np.array([gd[q][0], gd[q][1], 0])      # 0 hg, 1 hd, 2 bd ou bg selon le signe
def visb(e, g): k = [q for q in (2, 3) if (gd[q][0] > 0) == g][0]; return vis(e, k)
def T(n, dy=.0): return pt("PFD 1, touche %d" % n) + np.array([0, dy, -.06])
def cam(nom, A, dim, f0, sf, sc, C0, yaws, pits):
    P3 = np.array([a[0] for a in A]); q = np.array([a[1] for a in A], float); sg = np.array([a[2] for a in A], float)
    x0s = [np.r_[c, R.from_euler("yx", [y, p]).as_rotvec()] for c in C0 for y in yaws for p in pits]
    # tri rapide : garder les departs dont l'erreur brute est la plus petite
    def brut(x0):
        with np.errstate(all="ignore"): e = np.linalg.norm(proj(np.r_[x0, f0, dim[0] / 2, dim[1] / 2, 0, 0], P3) - q, axis=1)
        return np.nanmedian(e)
    x0s = sorted(x0s, key=brut)[:10]; b = resection(P3, q, sg, f0, (dim[0] / 2, dim[1] / 2), x0s, sf, sc); e = np.linalg.norm(proj(b.x, P3) - q, axis=1)
    print("== %s : f %.0f centre (%.0f %.0f) k1 %.3f | oeil H %s | ecart moyen %.2f px, median %.2f, max %.2f" % (nom, b.x[6], b.x[7], b.x[8], b.x[9], np.round(H(b.x[:3])[0], 1), e.mean(), np.median(e), e.max())); print("   ", {a[3]: round(float(v), 1) for a, v in zip(A, e)}); return b.x
def lire(c, uv, pl, h=0.): n = plan(pl)[1]; return sur_plan(c, [np.array(uv, float)], *plan(pl, h))[0] - h * n
def dit(nom, c, uv, pl, h=0.): p = lire(c, uv, pl, h); q = H(p)[0]; print("   %-34s x %6.2f y %6.2f a %8.2f" % (nom, *q)); return q
def quad(nom, c, L, pl): P = np.array([lire(c, u, pl) for u in L]); l = lambda i, j: np.linalg.norm(P[i] - P[j]) * 25.4; q = H(P.mean(0))[0]; print("   %-34s x %6.2f y %6.2f a %8.2f | larg %.1f / %.1f  haut %.1f / %.1f mm" % (nom, *q, l(0, 1), l(3, 2), l(0, 3), l(1, 2))); return q, (l(0, 1) + l(3, 2)) / 2, (l(0, 3) + l(1, 2)) / 2
RES = {}
if "V" in sys.argv[1:] or len(sys.argv) == 1:
    tv = [(285.7, 444), (317, 437.3), (346.8, 431.2), (374, 425.1), (399.2, 419.8), (423.2, 414.6), (445, 410.2), (465, 406), (484.5, 402), (502.5, 398), (519.5, 394.5), (535.5, 391)]
    A = [(T(i + 1, .07), t, 1.5, "T%d" % (i + 1)) for i, t in enumerate(tv)]
    A += [(visb("PFD 1", True), (249.3, 467.3), 1.2, "P1 bg"), (visb("PFD 1", False), (550.5, 383.5), 1.2, "P1 bd"), (vis("PFD 1", 1), (531, 136), 1.2, "P1 hd"), (vis("MFD", 0), (564.5, 145), 1.5, "M hg"), (vis("MFD", 1), (698.5, 176), 1.5, "M hd"), (vis("PFD 2", 0), (711.5, 179), 1.5, "P2 hg"),
          (mdv(1, -1), (476.2, 75.2), 1.2, "MD bg"), (mdv(-1, -1), (581.4, 109), 1.2, "MD bd"), (haut("MASTER WARNING", "bandeau", .2), (427.2, 31), 2, "WARN"), (haut("MASTER CAUTION", "bandeau", .2), (459, 42.4), 2, "CAUT"),
          (bas(14.75, 7.25), (403.2, 537.4), 1.2, "DEICE hd"), (bas(16.39, 6.75), (360.4, 580.2), 1.2, "DEICE int hd"), (haut("WIND SHIELD", "bas", .1), (358.6, 639), 1.5, "WIND"), (haut("PITOT L/R & STALL HTR", "bas", .2), (400.6, 619), 2.5, "PITOT")]
    c = cam("V, image video", A, (1146, 644), 900., 600., 25., [(24, 20, -130), (18, 20, -128), (28, 18, -128)], (-1.2, -.9, -.6, -.3, 0, .3, .6, .9, 1.2), (-.4, -.1, .2, .5)); RES["V"] = list(map(float, c))
    print("  colonne"); Z = {}
    for h in (0., .3): Z["backup", h] = dit("BACKUP, tete rouge, h %.1f" % h, c, (153.25, 192), "colonne", h)
    dit("BACKUP, base sombre", c, (146.3, 192.5), "colonne")
    for h in (.4, .5, .65, .8): dit("BARO, face, h %.2f" % h, c, (162, 268.3), "colonne", h)
    dit("BARO, base", c, (139.5, 269.5), "colonne"); dit("CB LIGHT", c, (133, 360.75), "colonne", .05); dit("SEATS HTRS", c, (139.8, 453.3), "colonne", .05)
    print("   diametre CB LIGHT %.1f mm (largeur) ; SEATS %.1f mm" % (np.linalg.norm(lire(c, (122.4, 360.75), "colonne") - lire(c, (143.5, 360.75), "colonne")) * 25.4, np.linalg.norm(lire(c, (129.3, 453.3), "colonne") - lire(c, (150.5, 453.3), "colonne")) * 25.4))
    print("   blanc CB LIGHT %.1f mm" % (np.linalg.norm(lire(c, (125.3, 360.75), "colonne") - lire(c, (140.8, 360.75), "colonne")) * 25.4))
    for n, uv in (("cadre BACKUP hd", (175.5, 161.75)), ("cadre BACKUP bd", (178.25, 220.75)), ("cadre BARO hd", (180.5, 241.75)), ("cadre BARO bd", (185, 301.25)), ("cadre BARO bg", (93, 304)), ("cadre CB hd", (186.25, 322.5)), ("cadre CB bd", (190.75, 378.75)), ("cadre CB bg", (72, 391.25)), ("plaque, coin bd", (205, 495)), ("plaque, coin bg", (75, 525)), ("plaque, bord droit", (198.75, 397.5)), ("vis bd", (188.3, 481)), ("vis bg", (90.7, 502.7))): dit(n, c, uv, "colonne")
    quad("cadre SEATS HTRS", c, [(74.3, 421.7), (192.7, 405.7), (197.3, 466), (80.7, 489.3)], "colonne")
    print("  bas"); quad("cadre ANCILL", c, [(118.3, 535), (175, 521), (195.7, 595), (139, 614)], "bas"); dit("ANCILL, garde", c, (167, 571.3), "bas", .3); dit("DISPLAY", c, (219, 550.7), "bas", .05); quad("cadre HOUR METER", c, [(185, 518.3), (320, 482.3), (337.7, 544), (205.7, 591)], "bas"); quad("compteur", c, [(244, 531.7), (311, 512.3), (316, 531), (249.3, 552.3)], "bas"); quad("cadre MICRO", c, [(326.7, 479), (365, 470), (381.3, 529), (344.5, 541.2)], "bas"); dit("MICRO, garde", c, (364.6, 511), "bas", .3)
    quad("platine HOUR METER", c, [(85, 531.7), (386, 459), (400.7, 536), (106.7, 636)], "bas")
    for n, uv in (("vis hg", (101.7, 549.3)), ("vis bg", (118.3, 611.7)), ("vis hd", (374.4, 474)), ("vis bd", (388.8, 518))): dit(n, c, uv, "bas")
json.dump(RES, open("postmod_cam.json", "w"))
