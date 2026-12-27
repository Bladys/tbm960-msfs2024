# -*- coding: utf-8 -*-
"""Liste de tous les elements mesures du poste, dans le repere H (pouces), avec taille en mm, methode, incertitude et norme.
Chaque point est ramene au PIED de la piece, sur son plan ; la saillie supposee est donnee a part.
Ne recalcule aucun calage : lit grand2.json, duo2.json, plafond.json et les lectures deja faites."""
import json, os, io, contextlib
import numpy as np
from plans import CAMS, H, Pinv, plan, lit, w, TH, Y0, A0, T2
from mire import lu, CR
from duo import sur_plan, tri, rayon
with contextlib.redirect_stdout(io.StringIO()):
    import plans4 as P4, plans6 as P6
AV, AP, DE, OPT = "avant MOD70-0800-00", "après MOD70-0800-00", "les deux", "après MOD70-0800-00, seulement avec l'option ANCILL"
PHOTO = {"A": "A (F-HAHF en vol, AOPA)", "D": "D (F-WWRJ de face, Daher)", "E": "E (F-HAHF oblique, EBACE 2023)", "B": "B (F-HAHF, console de dessus, AOPA)", "F": "F (F-HAHF, cabine vers l'avant, EBACE 2023)"}
E = []; MM = 25.4
def ajoute(nom, code, zone, norme, xya, larg=None, haut=None, plan_=None, saillie=None, methode="", inc=None, forme="", note="", marque="M"):
    x, y, a = (round(float(v), 2) + 0. for v in xya)
    d = dict(nom=nom, code=code, zone=zone, norme=norme, x=x, y=y, a=a, largeur_mm=None if larg is None else round(float(larg), 1), hauteur_mm=None if haut is None else round(float(haut), 1), forme=forme, plan=plan_, saillie_mm=saillie, methode=methode, incertitude_mm=inc, marque=marque, note=note)
    E.append({k: v for k, v in d.items() if v not in (None, "")}); return E[-1]
def boite(nom, code, zone, norme, L, pl, h=0., saillie=None, inc=1.5, forme="", note="", marque="M"):
    """L : liste de (vue, (u0, v0, u1, v1)) ; plusieurs photos : moyenne, l'ecart est note"""
    C, T_ = [], []; n = plan(pl)[1]; im = []
    for c, (u0, v0, u1, v1) in L:
        uc, vc = (u0 + u1) / 2, (v0 + v1) / 2; g, d, t, f = (lit(c, *q, pl, h) for q in ((u0, vc), (u1, vc), (uc, v0), (uc, v1))); C.append(lit(c, uc, vc, pl, h) - h * n); T_.append((np.linalg.norm(g - d) * MM, np.linalg.norm(t - f) * MM)); im.append(CR[c][0])
    C = np.array(C); m = C.mean(0); s = np.mean(T_, 0); e = np.linalg.norm(C - m, axis=1).max() * MM if len(C) > 1 else None
    if e is not None: note = (note + " ; " if note else "") + "écart entre photos %.1f mm" % e
    return ajoute(nom, code, zone, norme, H(m)[0], s[0], s[1], pl, saillie, "photo " + " et ".join(sorted(set(im))) + ", contour lu puis projeté sur le plan « %s »" % pl, inc, forme, note, marque)
def point(nom, code, zone, norme, L, pl, h=0., larg=None, haut=None, saillie=None, inc=2., forme="", note="", marque="M"):
    n = plan(pl)[1]; C = np.array([lit(c, u, v, pl, h) - h * n for c, u, v in L]); m = C.mean(0); im = sorted({CR[c][0] for c, _, _ in L})
    if len(C) > 1: note = (note + " ; " if note else "") + "écart entre lectures %.1f mm" % (np.linalg.norm(C - m, axis=1).max() * MM)
    return ajoute(nom, code, zone, norme, H(m)[0], larg, haut, pl, saillie, "photo " + " et ".join(im) + ", point lu puis projeté sur le plan « %s »" % pl, inc, forme, note, marque)
def quad(nom, code, zone, norme, c, coins, pl, inc=2., forme="", note="", larg=None, haut=None, marque="M"):
    P = np.array([lit(c, u, v, pl) for u, v in coins]); L = lambda i, j: np.linalg.norm(P[i] - P[j]) * MM
    return ajoute(nom, code, zone, norme, H(P.mean(0))[0], larg or (L(0, 1) + L(3, 2)) / 2, haut or (L(0, 3) + L(1, 2)) / 2, pl, None, "photo %s, quatre coins projetés sur le plan « %s »" % (CR[c][0], pl), inc, forme, note, marque)
def dansP(nom, code, zone, norme, P, larg, haut, pl, methode, inc, forme="", note="", saillie=None, marque="M"): return ajoute(nom, code, zone, norme, H(P)[0], larg, haut, pl, saillie, methode, inc, forme, note, marque)
def tr(cd, a, ce, b):
    i, p = lu(cd, *a); j, q = lu(ce, *b); P, e = tri(CAMS[i], p, CAMS[j], q); return H(P)[0], e * MM

# ------------------------------------------------------------------ les plans, dans H
def droite_plan(p, n):
    """plan P (point, normale) -> point H, inclinaison sur la verticale (deg)"""
    q = H([p, np.asarray(p) + n]); m = q[1] - q[0]; return q[0], float(np.degrees(np.arctan2(m[1], -m[2])))
PLANS = {}
for nom, x, txt in (("ecran", 0, "face des trois écrans"), ("bandeau", 0, "bandeau haut : MD302, GMC 711, voyants"), ("colonne", 0, "colonnes gauche et droite"), ("bas", 0, "bas de planche : contrôleurs tactiles, platines")):
    p, n = plan(nom); q, inc = droite_plan(p, n); t = np.tan(np.radians(inc)); PLANS[nom] = dict(description=txt, point=[0., round(float(q[1]), 2), round(float(q[2]), 2)], inclinaison_deg=round(inc, 1), equation="a = %.2f + %.4f * (y - %.2f)" % (q[2], t, q[1]))
k1, k2 = P4.k1, P4.k2
PLANS["console, dessus"] = dict(description="dessus de la console", inclinaison_deg=round(float(np.degrees(np.arctan(k1[0]))), 1), equation="y = %.2f + %.4f * (a + 120)" % (k1[1] - 120 * k1[0], k1[0]), note="pente comptée depuis l'horizontale ; monte vers le nez")
PLANS["console, avant"] = dict(description="face avant inclinée de la console", inclinaison_deg=round(float(np.degrees(np.arctan(k2[0]))), 1), equation="y = %.2f + %.4f * (a + 116)" % (k2[1] - 116 * k2[0], k2[0]), note="pente comptée depuis l'horizontale")
PF = json.load(open("plafond.json")); V = PF["V"]
PLANS["panneau superieur"] = dict(description="tôle bombée ; s = distance le long de la tôle, vers l'arrière et le haut depuis le bas des cadres gravés ; ici x et s en POUCES (dans le tableau du chapitre 5, arc et s sont en mm)", inclinaison_deg=round(float(np.degrees(V[4])), 1), equation="y = %.3f - %.5f*x^2 + s*sin(%.1f°) ; a = %.3f - %.5f*x^2 - s*cos(%.1f°)" % (V[0], V[2], np.degrees(V[4]), V[1], V[3], np.degrees(V[4])), note="pente comptée depuis l'horizontale ; rayon de bombé environ %.0f in" % PF["R"])
PLANS["disjoncteurs, plaque"] = dict(description="plaque des rangées 1 à 8", inclinaison_deg=5.7, equation="droite haute x -22.55, y -2.1 ; droite basse x -21.75, y -10.5", note="inclinaison sur la verticale ; le bas rentre vers l'axe de l'avion ; normale (0,995 ; 0,099 ; 0)")
PLANS["disjoncteurs, bande"] = dict(description="bande supérieure (ESS BUS TIE et cinq disjoncteurs)", inclinaison_deg=36.2, equation="droite basse x -22,70 y -1,68 ; droite haute x -23,46 y -0,64", note="inclinaison sur la verticale ; normale (0,807 ; 0,590 ; 0)")

# ------------------------------------------------------------------ 1. ecrans
g, b = w["g"], w["b"]; Z1 = "1. Écrans"; duo = json.load(open("duo2.json")); FAIS = "calage commun de cinq photos (étalons Garmin et Mid-Continent)"
for u, nom, code, x, dy, da in (("L", "PFD 1 (GDU 1250W gauche), cadre", "GAU-009", g[0], g[2], g[4]), ("M", "MFD (GDU 1250W milieu), cadre", "CEN-029", 0., 0., 0.), ("R", "PFD 2 (GDU 1250W droit), cadre", "DRO-001", g[1], g[3], g[5])):
    dansP(nom, code, Z1, DE, [x, 13.5 + dy, -113.26 + da], 2 * b[0] * MM, 2 * b[1] * MM, "ecran", FAIS, 1., "rectangle", "cote de cadre MESURÉE : aucune cote officielle trouvée")
    court = {"L": "PFD 1", "M": "MFD", "R": "PFD 2"}[u]
    dansP(court + ", image allumée", code, Z1, DE, [x + .0, 13.5 + dy + .19, -113.26 + da], 261., 163.5, "ecran", "photo A (260,5 x 163,9 mm lus sur l'écran du milieu) ; 12,1 pouces de diagonale", 2., "rectangle", "image en retrait d'environ 5 mm du cadre [E]")
    t = duo["t"]
    for q, n in ((0, "haut gauche"), (1, "haut droite"), (2, "bas gauche"), (3, "bas droite")):
        s = {0: t[0], 1: t[1], 2: t[2], 3: t[3]}[q]; dansP(court + ", vis de cadre, " + n, code, Z1, DE, [x + s[0], 13.5 + dy + s[1], -113.26 + da], None, None, "ecran", FAIS, 1., "vis")
    for k in range(1, 13):
        dansP(court + ", touche %d" % k, {"L": "GAU-010", "M": "CEN-030", "R": "DRO-002"}[u], Z1, DE, [x + (6.5 - k) * g[6] + b[2], 13.5 + dy + g[7], -113.26 + da], 13.4, 9.7, "ecran", FAIS + " ; pas %.2f mm" % (g[6] * MM), 1., "touche à triangle blanc", "taille lue sur les touches 1 et 12 du milieu, photo A", 2.)
    dansP(court + ", languette GARMIN en haut du cadre", code, Z1, DE, [x, 17.50 + dy, -113.26 + da], 102., 12.4, "ecran", "photo A, écran du milieu", 2., "languette")
    for n, y in (("haute", 15.31), ("basse", 13.92)): dansP(court + ", fente de carte SD " + n, {"L": "GAU-011", "M": "CEN-031", "R": "DRO-003"}[u], Z1, DE, [x - 5.87, y + dy, -113.26 + da], 3.2, 26.8, "ecran", "photo A, écran du milieu", 2., "fente", "côté droit du cadre ; reporté sur les deux autres écrans [E]" if u != "M" else "côté droit du cadre")

# ------------------------------------------------------------------ 2. bandeau haut
Z2 = "2. Bandeau haut"; m, gm = w["m"], w["gm"]; B = "bandeau"
bh = [lit("y1", 900, 264, B), lit("y1", 1400, 265, B), lit("y2", 600, 268, B)]; bb = [lit("y1", 700, 430, B), lit("y1", 1400, 430, B), lit("y2", 600, 430, B)]; bg, bd = lit("y1", 385, 410, B), lit("y2", 1133, 410, B)
yh, yb = np.mean([p[1] for p in bh]), np.mean([p[1] for p in bb]); dansP("tôle du bandeau haut, partie visible sous la casquette", "", Z2, DE, [(bg[0] + bd[0]) / 2, (yh + yb) / 2, -114.67], (bg[0] - bd[0]) * MM, (yh - yb) * MM, B, "photo D, bords lus", 4., "bande cintrée en haut", "bord bas droit ; le haut suit la courbe de la casquette")
dansP("MD302, cadre", "GAU-007", Z2, DE, [m[0], m[1], m[2]], 139.7, 60.2, B, "taille officielle (plan Mid-Continent 6420302) ; place : " + FAIS, 1., "rectangle", "contrôle : cadre mesuré 139,3 x 60,1 mm", 8.4, "D")
for n, x0, x1, y0, y1 in (("gauche", 11.478, 9.605, 19.958, 18.445), ("droite", 9.005, 6.972, 19.953, 18.477)): dansP("MD302, dalle " + n, "GAU-007", Z2, DE, [(x0 + x1) / 2, (y0 + y1) / 2, m[2]], (x0 - x1) * MM, (y0 - y1) * MM, B, "photo A", 1.5, "rectangle", "taille officielle : 2,4 pouces en QVGA 4:3, donc 48,8 x 36,6 mm [D] ; prendre celle-ci")
point("MD302, molette", "GAU-008", Z2, DE, [("a1", 1138, 297)], B, .6, 15., 15., 15.2, 2., "bouton rond", "diamètre 15 mm lu sur le plan officiel [M]")
dansP("GMC 711 (commande du pilote automatique), cadre", "", Z2, DE, [gm[0], gm[1], gm[2]], 270.3, 43.2, B, "taille de fiche (Southeast Aerospace) ; place : " + FAIS, 1., "rectangle", marque="D")
K = .08; s1, s2 = "s1", "s2"
for n, code, c, bx in (("HDG", "CEN-008", s1, (479, 334, 584, 404)), ("APR", "CEN-009", s1, (649, 334, 754, 406)), ("NAV", "CEN-010", s1, (842, 336, 947, 408)), ("FD", "CEN-011", s1, (1050, 339, 1154, 410)), ("AP", "CEN-012", s1, (1231, 342, 1333, 411)), ("YD", "CEN-013", s1, (1400, 343, 1502, 413)), ("ALT", "CEN-014", s2, (213, 332, 315, 402)), ("VS", "CEN-015", s2, (416, 334, 518, 404)), ("FLC", "CEN-016", s2, (1009, 333, 1112, 407)), ("AT", "CEN-017", s1, (1316, 480, 1418, 552)), ("BC", "CEN-018", s1, (650, 610, 755, 681)), ("BANK", "CEN-019", s1, (1050, 612, 1155, 684)), ("XFR", "CEN-020", s1, (1315, 611, 1418, 685)), ("VNV", "CEN-021", s2, (412, 598, 514, 668))): boite("GMC 711, touche " + n, code, Z2, DE, [(c, bx)], B, K, 2., 1., "touche rectangulaire")
for n, code, c, bx, sa in (("HDG (PUSH SYNC)", "CEN-022", s1, (443, 465, 629, 642), 15.), ("CRS1 (PUSH DIR)", "CEN-023", s1, (805, 465, 990, 642), 15.), ("ALT SEL (PUSH SYNC)", "CEN-024", s2, (172, 457, 353, 625), 15.), ("SPD, couronne FMS / MAN et bouton", "CEN-025", s2, (772, 440, 990, 630), 19.), ("CRS2 (PUSH DIR)", "CEN-026", s2, (1183, 462, 1365, 637), 15.)): boite("GMC 711, molette " + n, code, Z2, DE, [(c, bx)], B, .1, sa, 1.5, "bouton rond", "saillie estimée")
boite("GMC 711, roue DN / UP", "CEN-028", Z2, DE, [(s2, (605, 375, 664, 632))], B, .3, 7.6, 1.5, "roue crantée"); boite("GMC 711, fente de la roue", "CEN-028", Z2, DE, [(s2, (585, 375, 685, 632))], B, 0., None, 1., "fente"); boite("GMC 711, cellule de lumière", "", Z2, DE, [(s1, (1083, 490, 1125, 532))], B, 0., None, 1., "rond")
for q, x in enumerate((1.956, 1.197, -.235, -4.481)): dansP("GMC 711, filet blanc vertical %d" % (q + 1), "", Z2, DE, [x, gm[1], gm[2]], .5, 38., B, "photo A ; épaisseur et hauteur estimées", 1., "filet")
for n, code, a_, d_ in (("MASTER WARNING", "GAU-005", (558, 308, 617, 351), (590, 369, 638, 407)), ("MASTER CAUTION", "GAU-006", (634, 308, 691, 351), (660, 369, 710, 407))): boite(n, code, Z2, DE, [("y3", a_), ("y1", d_)], B, .42, 10.7, 1.5, "poussoir lumineux rectangulaire", "saillie mesurée en croisant trois photos (écart 0,02 à 0,03 in)")
boite("logement vide à droite, cadre", "DRO-012", Z2, DE, [("y4", (470, 210, 1045, 381)), ("y2", (432, 269, 956, 428))], B, .1, 2.5, 1.5, "rectangle, coin haut droit coupé par la casquette"); boite("logement vide à droite, ouverture", "DRO-012", Z2, DE, [("y4", (484, 221, 1030, 368)), ("y2", (446, 285, 941, 415))], B, .1, None, 1.5, "rectangle")
boite("micro de l'enregistreur LDR (grille)", "CEN-005", Z2, DE, [(s1, (87, 205, 187, 302))], B, 0., None, 1.5, "sept trous", "même place sur N960JB, avion d'après modification")
boite("BARO pilote, bouton", "CEN-004", Z2, AV, [(s1, (70, 487, 257, 673))], B, .1, 15., 1.5, "bouton rond", "passe sur la colonne gauche après la modification"); boite("BARO pilote, cadre gravé", "CEN-004", Z2, AV, [(s1, (-20, 430, 340, 705))], B, 0., None, 2., "cadre")
boite("LVL", "CEN-003", Z2, AV, [(s1, (1297, 134, 1460, 238))], B, .1, 2.5, 1.5, "poussoir rectangulaire"); boite("étiquette d'usage de HomeSafe", "", Z2, AV, [(s1, (390, 125, 1045, 258))], B, 0., None, 1.5, "étiquette"); boite("plaque d'immatriculation", "CEN-007", Z2, AV, [(s2, (575, 95, 998, 265))], B, .1, 2.5, 1.5, "plaque")

# ------------------------------------------------------------------ 3. colonnes
Z3 = "3. Colonnes"; C_ = "colonne"
point("DISPLAY BACKUP gauche", "GAU-001", Z3, DE, [("a1", 282, 585), ("x5", 474, 393)], C_, .3, 11., 11., 7.6, 3., "poussoir rond rouge", "diamètre estimé d'après le cadre"); quad("cadre gravé DISPLAY BACKUP gauche", "GAU-001", Z3, DE, "x5", [(425, 322), (555, 322), (555, 444), (392, 444)], C_, 4., "trapèze")
point("SEATS HTRS MASTER, inverseur", "GAU-004", Z3, AV, [("a1", 285, 728), ("e1", 440, 745)], C_, .3, None, None, 12., 5., "petit levier noir ON / OFF"); quad("cadre gravé SEATS HTRS MASTER", "GAU-004", Z3, AV, "x5", [(370, 489), (555, 489), (555, 632), (331, 632)], C_, 4., "trapèze")
point("vis haute de la colonne gauche", "", Z3, DE, [("x5", 508, 234)], C_, 0., None, None, None, 4., "vis"); point("vis haute de la colonne droite", "", Z3, DE, [("x6", 173, 245)], C_, 0., None, None, None, 4., "vis")
point("DISPLAY BACKUP droit", "DRO-004", Z3, DE, [("a3", 1171, 597), ("x6", 205, 400)], C_, .3, 11., 11., 7.6, 3., "poussoir rond rouge", "diamètre estimé d'après le cadre"); quad("cadre gravé DISPLAY BACKUP droit", "DRO-004", Z3, DE, "x6", [(125, 330), (250, 330), (288, 454), (125, 454)], C_, 4., "trapèze")
point("BARO droit", "DRO-005", Z3, DE, [("a3", 1185, 713), ("x6", 256, 562)], C_, .65, 15., 15., 16., 4., "bouton rond PUSH STD", "diamètre repris du BARO pilote"); quad("cadre gravé BARO droit", "DRO-005", Z3, DE, "x6", [(125, 498), (310, 498), (340, 621), (125, 621)], C_, 4., "trapèze")

# ------------------------------------------------------------------ 4. bas de planche
Z4 = "4. Bas de planche"; gt = w["gt"]; S = "bas"
for i, (n, x, ce, ch, ct, cb) in enumerate((("GTC 585 gauche", gt[0], "CEN-032", "CEN-033", "CEN-034", "CEN-035"), ("GTC 585 droit", gt[1], "CEN-036", "CEN-037", "CEN-038", "CEN-039"))):
    dansP(n + ", cadre", ce, Z4, DE, [x, gt[2], gt[3]], 187.5, 113.5, S, "taille de fiche (Southeast Aerospace) ; place : " + FAIS, 1.5, "rectangle", "contrôle : hauteur lue 116 mm, soit 2 % de plus que la fiche", marque="D")
    dx = x - gt[0]; rep = "" if i == 0 else "reporté du contrôleur gauche"
    def loc(xp, yp): return [xp + dx, yp, gt[3] + (yp - gt[2]) * T2]
    dansP(n + ", dalle tactile", ce, Z4, DE, loc((3.535 - 1.668) / 2, (8.180 + 5.236) / 2), (3.535 + 1.668) * MM, (8.180 - 5.236) / np.cos(gt[4]) * MM, S, "photo A", 2., "rectangle", rep)
    for nn, code, yy, l, h_, sa, f in (("bouton haut (double, rond)", ch, 7.945, 18.7, 17.0, 14., "bouton rond"), ("touche 1", ct, 7.083 + .025, 14.2, 10.1, 2., "touche"), ("touche 2", ct, 6.580 + .025, 14.2, 10.4, 2., "touche"), ("touche 3", ct, 6.078 + .025, 14.2, 10.0, 2., "touche"), ("bouton bas (rond)", cb, 5.396, 14.0, 13.2, 12., "bouton rond"), ("cellule de lumière", "", 8.427, 6.6, 6.6, None, "rond")): dansP(n + ", " + nn, code, Z4, DE, loc(-2.385 if "cellule" not in nn else -2.13, yy), l, h_, S, "photo A", 1.5, f, rep, sa)
A4 = "s4"
quad("platine PRESSURIZATION et ECS", "", Z4, DE, "x2", [(1308, 138), (1549, 138), (1540, 573), (1288, 573)], S, 2., "rectangle", "79 x 128 mm lus dans la photo A")
boite("cadre gravé PRESSURIZATION", "", Z4, DE, [(A4, (124, 84, 644, 427))], S, 0., None, 1.5, "cadre"); boite("cadre gravé ECS", "", Z4, DE, [(A4, (108, 463, 632, 984))], S, 0., None, 1.5, "cadre")
boite("DUMP, garde rouge", "CEN-041", Z4, DE, [(A4, (175, 185, 333, 387))], S, .35, 9., 1.5, "garde basculante"); boite("DUMP, poussoir", "CEN-040", Z4, DE, [(A4, (197, 243, 312, 362))], S, .3, 7.6, 1.5, "poussoir carré"); boite("BLEED, fente du levier", "CEN-042", Z4, DE, [(A4, (505, 255, 563, 362))], S, 0., None, 1.5, "fente", "levier à bout blanc, saillie environ 18 mm [E]")
boite("bouton FAN (CONTROL avant la modification), arc gravé", "CEN-043", Z4, DE, [(A4, (177, 561, 327, 714))], S, 0., 13., 1.5, "arc et bouton rond de 11,3 mm", "gravure et fonction changent avec la modification ; place supposée la même"); boite("bouton TEMP, arc gravé", "CEN-044", Z4, DE, [(A4, (402, 556, 586, 744))], S, 0., 13., 1.5, "arc bleu et rouge, bouton rond de 11 mm")
boite("poussoir CABIN CTRL (CREW avant la modification)", "CEN-045", Z4, DE, [(A4, (204, 846, 282, 926))], S, .05, 1.5, 1.5, "poussoir rond lumineux"); boite("poussoir de désembuage", "CEN-046", Z4, DE, [(A4, (448, 850, 526, 930))], S, .05, 1.5, 1.5, "poussoir rond lumineux")
X1 = "x1"
quad("platine HOUR METER / MICRO", "", Z4, DE, X1, [(50, 84), (1143, 205), (1180, 428), (92, 368)], S, 2., "rectangle"); quad("platine DE ICE SYSTEM", "", Z4, DE, X1, [(88, 370), (1183, 433), (1268, 885), (160, 950)], S, 2., "rectangle")
quad("cadre gravé CB LIGHT", "GAU-013", Z4, AV, X1, [(181, 140), (380, 158), (411, 357), (210, 345)], S, 2., "cadre", "après la modification, cette case reçoit un poussoir (CB LIGHT ou ANCILL selon l'avion)"); point("CB LIGHT, inverseur", "GAU-013", Z4, AV, [("e2", 390, 285)], S, .4, None, None, 12., 4., "petit levier noir ON / OFF")
quad("cadre gravé HOUR METER", "GAU-015", Z4, AV, X1, [(455, 170), (892, 215), (921, 391), (488, 362)], S, 2., "cadre"); quad("compteur horaire, façade", "GAU-015", Z4, AV, X1, [(590, 207), (866, 236), (890, 372), (615, 350)], S, 1.5, "rectangle", "48 x 24 mm : format DIN courant de compteur encastré"); quad("compteur horaire, fenêtre", "GAU-015", Z4, AV, X1, [(668, 266), (806, 281), (816, 317), (672, 303)], S, 1.5, "rectangle"); point("HOUR METER, poussoir DISPLAY", "GAU-014", Z4, AV, [("e2", 634, 298)], S, .05, 10., 10., 1.5, 2., "poussoir rond lumineux", "diamètre repris du poussoir ICE LIGHT")
quad("MICRO / MASK, garde", "GAU-017", Z4, AV, X1, [(960, 228), (1070, 232), (1097, 367), (976, 360)], S, 2.5, "garde basculante transparente"); point("MICRO / MASK, poussoir", "GAU-016", Z4, AV, [("a1", 672, 1130), ("e2", 1180, 325)], S, .3, 17., 17., 7.6, 3., "poussoir carré", "taille reprise des poussoirs carrés voisins")
quad("ICE LIGHT, poussoir", "GAU-018", Z4, DE, X1, [(225, 635), (303, 635), (303, 703), (225, 703)], S, 2., "poussoir rond lumineux"); quad("touche sans gravure à gauche d'INERT SEP", "GAU-019", Z4, DE, X1, [(345, 612), (482, 612), (496, 712), (362, 730)], S, 2., "poussoir carré lumineux"); quad("INERT SEP", "GAU-020", Z4, DE, X1, [(502, 612), (632, 612), (643, 712), (516, 728)], S, 2., "poussoir carré lumineux")
for n, code, u in (("AIRFRAME DE ICE", "GAU-021", 820), ("PROP DE ICE", "GAU-022", 963), ("WIND SHIELD", "GAU-023", 1098)): point(n, code, Z4, DE, [("e2", u, 740)], S, .1, 10.5, 10.5, 2.5, 2., "poussoir rond lumineux", "diamètre repris du poussoir ICE LIGHT")
quad("PITOT L/R & STALL HTR", "GAU-024", Z4, DE, X1, [(1048, 618), (1152, 618), (1163, 716), (1062, 722)], S, 2., "poussoir carré lumineux")
quad("platine du volant gauche et du frein de parc", "", Z4, DE, "x2", [(729, 142), (1066, 142), (1034, 570), (686, 570)], S, 2., "rectangle"); point("trou du tube de volant gauche, centre", "VOL-001", Z4, DE, [("a1", 943, 1190)], S, 0., 58., 58., None, 4., "trou rond", "diamètre estimé d'après le tube")
quad("platine LANDING GEAR", "", Z4, DE, "x2", [(1071, 195), (1298, 195), (1282, 507), (1048, 507)], S, 2., "rectangle à cadre gravé")
quad("platine du volant droit et de la prise statique", "", Z4, DE, "x3", [(611, 128), (941, 127), (977, 511), (637, 511)], S, 2.5, "rectangle"); point("trou du tube de volant droit, centre", "VOL-012", Z4, DE, [("x3", 757, 230)], S, 0., 58., 58., None, 4., "trou rond", "diamètre estimé d'après le tube")
quad("platine droite (prises)", "", Z4, DE, "x3", [(943, 127), (1310, 127), (1468, 511), (980, 511)], S, 3., "trapèze", "largeur 131 mm en haut, 168 mm en bas"); quad("cadre gravé CREW MUSIC", "DRO-013", Z4, AV, "x4", [(452, 275), (781, 280), (787, 456), (457, 451)], S, 2., "cadre"); point("CREW MUSIC, bouton", "DRO-013", Z4, AV, [("x4", 628, 388)], S, .55, None, None, 14., 3., "bouton rond"); point("CREW MUSIC, prise ronde", "DRO-014", Z4, AV, [("x4", 718, 386)], S, .05, None, None, None, 2., "prise jack")
point("prise USB droite", "DRO-009", Z4, DE, [("a3", 940, 1300), ("x4", 645, 662)], S, 0., None, None, None, 3., "prise USB double")
json_plus = dict(bas_haut=[-113.57, 9.05], bas_bas=[-115.70, 4.35])

# ------------------------------------------------------------------ 5. pieces en saillie, triangulees
Z5 = "5. Pièces en saillie (triangulées)"
def libre(nom, code, norme, xya, l, h_, methode, inc, forme="", note="", saillie=None): return ajoute(nom, code, Z5, norme, xya, l, h_, None, saillie, methode, inc, forme, note)
q, e = tr("x2", (985, 606), "u1", (437, 412)); q1, _ = tr("x2", (1035, 618), "u1", (580, 437)); q2, _ = tr("x2", (870, 612), "u1", (165, 465)); libre("prise USB gauche, cadre blanc", "GAU-035", DE, (q1 + q2) / 2, np.linalg.norm(q1 - q2) * MM, 13., "photos D et E croisées", 3., "cadre sous la planche", "port à x %.2f y %.2f a %.2f" % tuple(q))
q, e = tr("m3", (938, 893), "u1", (225, 640)); libre("prise casque ronde (type LEMO) sous la planche, côté pilote", "GAU-036", DE, q, 18., 18., "photos D et E croisées", 3., "embase ronde")
for s_, n, code in ((1, "gauche", "GAU-034"), (-1, "droite", "DRO-011")): libre("bouche d'air ronde " + n, code, DE, [s_ * 22.40, 5.37, -118.53], 68., 68., "photos D et E croisées (droite) ; gauche par symétrie", 5., "rotule orientable", "bague extérieure 68 mm, ouverture 50 mm ; vue en biais, hauteur lue 61 mm")
libre("levier de train, boule", "GAU-029", DE, [8.31, 6.02, -116.07], 26., 26., "photos A et E croisées", 5., "disque noir à jante blanche", "diamètre lu en hauteur dans la photo E ; position train SORTI (bas) ; fente du levier : x 8,35, de y 8,0 (UP) à 5,6 (DN)")
libre("frein de parc, axe du bouton", "GAU-033", DE, [12.57, 5.31, -115.16], 25., 38., "photos D et E", 6., "barrette tournante", "bout de la barrette en saillie d'environ 33 mm ; OFF en haut, ON à droite")
libre("prise statique de secours, dôme du bouton", "DRO-006", DE, [-12.44, 5.52, -116.36], 25., 25., "photos D et E croisées", 5., "tirette", "tête en saillie d'environ 30 mm sur la platine")
libre("EMERGENCY RAM AIR, poignée", "DRO-007", DE, [-12.89, 2.34, -114.31], 25.3, 25.3, "photos A et D croisées", 3., "poignée carrée à bouton rond de 18,5 mm", "sous le bord de la planche")
Z6 = "6. Volants (au neutre)"
for sgn, cote, code in ((1, "gauche", "VOL-001"), (-1, "droit", "VOL-012")):
    xa = 12.57 if sgn > 0 else -12.50
    ajoute("volant %s, écusson TBM" % cote, code, Z6, DE, [xa, 8.62, -120.18], 89., 40., None, None, "photos D et E croisées", 4., "ovale", "extension totale du volant : 322 mm de large, 184 mm de haut")
for n, code, xya, inc in (("bouton AP / TRIM DISC", "VOL-003", (17.95, 11.97, -119.90), 14.), ("CWS", "VOL-004", (17.63, 11.16, -120.50), 15.), ("bout du bouton de trim", "VOL-002", (16.66, 12.64, -119.93), 9.), ("bouton CHECK / Stormscope", "VOL-007", (8.71, 12.94, -119.04), 17.), ("IDENT", "VOL-009", (7.45, 12.74, -120.05), 19.), ("TIMER", "VOL-010", (7.69, 11.86, -120.61), 18.), ("bas de la corne gauche", "VOL-001", (17.04, 6.62, -121.02), 14.)): ajoute("volant gauche, " + n, code, Z6, DE, xya, None, None, None, None, "photos D et E croisées (les deux volants n'étaient pas dans la même position)", inc, "", "à reprendre sur le volant modélisé")

# ------------------------------------------------------------------ 6. console
Z7 = "7. Console centrale"; g4 = P4.g
def cons(nom, code, L, pl, l=None, h_=None, forme="", note="", sa=None, inc=2., hh=0.):
    P = np.array([g4(c, u, v, pl, hh) for c, u, v in L]); m_ = P.mean(0); im = sorted({CR[c][0] for c, _, _ in L})
    if len(P) > 1: note = (note + " ; " if note else "") + "écart entre photos %.1f mm" % (np.linalg.norm(P - m_, axis=1).max() * MM)
    return ajoute(nom, code, Z7, DE, m_, l, h_, "console, " + pl.replace("avant", "avant"), sa, "photo " + " et ".join(im) + ", projeté sur la console", inc, forme, note)
ajoute("console, plaque du dessus", "", Z7, DE, [0., 2.23, -120.1], 203., 172., "console, dessus", None, "photos B et D", 3., "", "de l'avant (pli a -116,8) à la lèvre arrière (a -123,5) ; largeur 203 mm")
ajoute("console, face avant inclinée", "", Z7, DE, [0., 3.48, -116.28], 202., 44., "console, avant", None, "photo D", 3., "", "du pli (y 2,8) au bas de la planche (y 4,2)")
cons("GND FEATHER, poussoir quadrillé", "CON-008", [("s7", 575, 194)], "avant", 23., 22., "poussoir carré sous garde", "", 5.); cons("GND FEATHER, texte", "CON-008", [("s7", 573, 116)], "avant", forme="gravure")
h0, h1 = g4("s7", 344, 184, "avant"), (g4("s8", 183, 617, "dessus") + g4("s7", 291, 632, "dessus")) / 2
ajoute("roue du compensateur de profondeur, fente", "CON-006", Z7, DE, (h0 + h1) / 2, 14., np.linalg.norm(h0 - h1) * MM, "console, dessus", None, "photos B et D", 3., "fente d'où sort la roue", "de (y %.2f, a %.2f) à (y %.2f, a %.2f)" % (h0[1], h0[2], h1[1], h1[2]))
cons("repère NOSE DOWN", "CON-006", [("s8", 317, 341), ("s7", 405, 399)], "dessus", forme="gravure"); cons("repère NOSE UP", "CON-006", [("s8", 294, 484), ("s7", 392, 519)], "dessus", forme="gravure")
cons("AILERON TRIM, cadre blanc", "CON-007", [("s8", 322, 765), ("s7", 431, 760)], "dessus", 40., 24., "cadre arrondi", "", None); cons("AILERON TRIM, basculeur", "CON-007", [("s8", 321, 770), ("s7", 430, 765)], "dessus", 34., 17., "basculeur horizontal", "ouverture", 5.)
P_ = [g4("s8", *q, "dessus", .15) for q in ((530, 275), (903, 292), (858, 893), (463, 880))]; ajoute("plaque de la manette (bande en relief)", "CON-001", Z7, DE, np.mean(P_, 0), np.linalg.norm(P_[0] - P_[1]) * MM, np.linalg.norm(P_[0] - P_[3]) * MM, "console, dessus", 3.8, "photo B", 2., "trapèze", "en relief d'environ 4 mm")
P_ = [g4("s8", *q, "dessus", .15) for q in ((620, 293), (808, 300), (662, 891))]; ajoute("fente de la manette", "CON-001", Z7, DE, (P_[0] + P_[1] + 2 * P_[2]) / 4, np.linalg.norm(P_[0] - P_[1]) * MM, np.linalg.norm((P_[0] + P_[1]) / 2 - P_[2]) * MM, "console, dessus", None, "photo B", 2., "fente à deux lèvres de tissu", "du haut a %.2f au fond a %.2f" % ((P_[0][2] + P_[1][2]) / 2, P_[2][2]))
for n, c1, c2 in (("MAX, trait gauche", ("s8", 574, 310), None), ("MAX, trait droit", ("s8", 843, 318), None), ("IDLE, trait gauche", ("s8", 543, 508), ("s7", 619, 515)), ("IDLE, trait droit", ("s8", 825, 517), ("s7", 858, 517)), ("REV, trait gauche", ("s8", 520, 776), ("s7", 612, 754)), ("REV, trait droit", ("s8", 810, 786), ("s7", 864, 757))): cons("manette, repère " + n, "CON-001", [c for c in (c1, c2) if c], "dessus", forme="gravure", hh=.15)
cons("tige de la manette au ras de la plaque (manette au ralenti ou en arrière)", "CON-001", [("s7", 737, 640)], "dessus", forme="tige", note="photo D, moteur coupé", hh=.15)
for n, p1_, p2_ in (("UP", ("s8", 1028, 576), ("s7", 1023, 579)), ("TO", ("s8", 1026, 650), ("s7", 1028, 642)), ("LDG", ("s8", 1023, 727), ("s7", 1034, 709))): cons("volets, repère " + n, "CON-005", [p1_, p2_], "dessus", forme="gravure et cran", note="course du levier : 36 mm de UP à LDG" if n == "UP" else "")
ajoute("sélecteur de réservoir, bague", "CON-010", Z7, DE, [.04, -2.77, -123.85], 101., 113., None, None, "photos D et F, face arrière prise à a -123,85", 6., "disque", "bouton de 76 x 82 mm au centre")
ajoute("trappe sous le sélecteur", "", Z7, DE, [-.18, -5.83, -123.85], 88., 35., None, None, "photo F", 8., "rectangle")

# ------------------------------------------------------------------ 7. panneau superieur
Z8 = "8. Panneau supérieur"; O = PF["O"]
TX = {"TEST": ("SUP-001", 10.3, 10.3, "poussoir rond", 1.5), "OFF/TAXI/LDG base": ("SUP-002", 16., 16., "rotacteur à barrette", 18.), "PULSE": ("SUP-003", 15.3, 21.3, "basculeur", 6.), "NAV": ("SUP-004", 15.3, 21.5, "basculeur", 6.), "STROBE": ("SUP-005", 15.3, 21.4, "basculeur", 6.), "PANEL base": ("SUP-006", 16., 16., "bouton rond gradué", 18.), "CABIN": ("SUP-007", 15.3, 21.4, "basculeur", 6.), "ACCESS": ("SUP-008", 15.3, 21.4, "basculeur", 6.),
  "GEN RESET MAIN": ("SUP-009", 9.8, 10., "poussoir rond", 1.5), "GEN RESET ST-BY": ("SUP-010", 9.8, 10., "poussoir rond", 1.5), "fente crash bar g": ("SUP-011", 9.2, 29.4, "fente du bras de la barre de coupure", None), "fente crash bar d": ("SUP-011", 9.2, 29.4, "fente du bras de la barre de coupure", None), "SOURCE ecrou": ("SUP-012", 15.6, 14.7, "inverseur à levier, écrou", 25.), "GENERATOR ecrou": ("SUP-013", 15.6, 14.7, "inverseur à levier, écrou", 25.),
  "ENGINE MODE garde": ("SUP-015", 13.8, 32.4, "garde rouge", 10.), "IGNITION": ("SUP-016", 10., 10., "poussoir rond lumineux", 1.5), "AUX BP ecrou": ("SUP-017", 15.6, 15.2, "inverseur à levier, écrou", 18.), "FUEL SEL": ("SUP-018", 10., 10., "poussoir rond lumineux", 1.5), "SHIFT": ("SUP-019", 10., 10., "poussoir rond lumineux", 1.5), "STARTER ecrou": ("SUP-020", 15.2, 14.7, "inverseur à levier, écrou", 18.), "AP/TRIMS ecrou": ("SUP-021", 15.6, 15.4, "inverseur à levier verrouillé, écrou", 20.),
  "ELT bascule": ("SUP-022", 11.3, 15.9, "basculeur", 6.), "ELT voyant": ("SUP-023", 5., 5., "voyant rond", 1.), "ELT vis hg": ("SUP-022", None, None, "vis", None), "ELT vis hd": ("SUP-022", None, None, "vis", None), "ELT vis bg": ("SUP-022", None, None, "vis", None), "ELT vis bd": ("SUP-022", None, None, "vis", None)}
NOMP = {"OFF/TAXI/LDG base": "EXT LIGHTS, rotacteur LDG / TAXI / OFF", "PULSE": "EXT LIGHTS, PULSE", "NAV": "EXT LIGHTS, NAV", "STROBE": "EXT LIGHTS, STROBE", "PANEL base": "INT LIGHTS, PANEL", "CABIN": "INT LIGHTS, CABIN", "ACCESS": "INT LIGHTS, ACCESS", "GEN RESET MAIN": "GENERATOR RESET MAIN", "GEN RESET ST-BY": "GENERATOR RESET ST-BY", "fente crash bar g": "barre de coupure (crash lever), fente gauche", "fente crash bar d": "barre de coupure (crash lever), fente droite", "SOURCE ecrou": "SOURCE", "GENERATOR ecrou": "GENERATOR", "ENGINE MODE garde": "ENGINE MODE, garde", "AUX BP ecrou": "AUX BP", "STARTER ecrou": "STARTER", "AP/TRIMS ecrou": "AP / TRIMS", "ELT bascule": "ELT, basculeur", "ELT voyant": "ELT, voyant", "ELT vis hg": "ELT, vis haut gauche", "ELT vis hd": "ELT, vis haut droite", "ELT vis bg": "ELT, vis bas gauche", "ELT vis bd": "ELT, vis bas droite"}
R_ = PF["R"]; arc = lambda x: R_ * np.arcsin(x / R_)
for k, (code, l, h_, f, sa) in TX.items():
    x, s, p = O[k]; d = ajoute(NOMP.get(k, k), code, Z8, DE, p, l, h_, "panneau superieur", sa, "photo D, coupée par la surface bombée calée sur D et F et sur la plaquette ARTEX", 4., f); d["arc_mm"] = round(float(MM * arc(x)), 1); d["s_mm"] = round(MM * s, 1)
ajoute("ELT, plaquette ARTEX", "SUP-022", Z8, DE, np.mean([O["ELT vis " + q][2] for q in ("hg", "hd", "bg", "bd")], 0), 33., 51., "panneau superieur", 1.1, "taille officielle ACR/ARTEX (figure 16) ; place : photo D", 4., "plaquette vissée", "contrôle : 34 x 53 mm lus", "D")
BORDS = dict(x_cadres=[9.90, 6.31, 3.17, -2.08, -7.31, -8.69, -10.45], arc_cadres_mm=[257.1, 161.5, 80.8, -53.0, -187.7, -224.4, -271.9], blocs=["EXT LIGHTS", "INT LIGHTS", "ELECTRIC POWER", "ENGINE / FUEL", "AP/TRIMS", "ELT"], s_cadres_mm=[0., 59.4], s_tole_mm=[-3.4, 60.8], arc_tole_mm=[280.5, -284.7])

# ------------------------------------------------------------------ 8. disjoncteurs
Z9 = "9. Panneau de disjoncteurs"
ajoute("plaque des disjoncteurs", "", Z9, DE, [-22.10, -6.33, -119.4], 196., 213., "disjoncteurs, plaque", None, "photos D et E croisées", 5., "rectangle", "largeur = sens avant arrière, de a -115,5 à -123,3 ; hauteur le long de la plaque, de y -2,1 à -10,5")
ajoute("bande supérieure", "", Z9, DE, [-23.08, -1.16, -119.4], 200., 33., "disjoncteurs, bande", None, "photos D et E croisées", 5., "bande", "inclinée de 36° sur la verticale, de a -115,4 à -123,3")
q1, q2 = np.array([-22.70, -1.68, -119.]), np.array([-23.46, -.64, -119.]); w2 = (q2 - q1) / np.linalg.norm(q2 - q1); mm_ = np.cross(w2, [0, 0, -1.]); mm_ = mm_ if mm_[0] > 0 else -mm_
for nom, code, uv, hh in (("ESS BUS TIE, garde", "DIS-002", (230, 325), .6), ("AP SERVOS", "DIS-003", (400, 415), .35), ("FLAPS", "DIS-004", (518, 435), .35), ("AIL TRIM", "DIS-005", (640, 460), .35), ("RUD TRIM", "DIS-006", (765, 485), .35), ("LDG GEAR", "DIS-007", (895, 497), .35)): p = P6.surplan("c2", uv, q1 + hh * mm_, mm_) - hh * mm_; ajoute("bande, " + nom, code, Z9, DE, p, 11., 11., "disjoncteurs, bande", 9., "photo E, projeté sur la bande", 4., "poussoir de disjoncteur" if "garde" not in nom else "garde rouge", "taille supposée [E]")
COL = np.array([-116.59, -117.24, -117.94, -118.63, -119.33, -120.05, -120.76, -121.45, -122.13, -122.82]); n0 = 9; tt = {1: .74, 2: 1.75, 3: 2.75, 4: 3.76, 5: 4.77, 6: 5.77, 7: 6.76, 8: 7.82}
PAS_COL = float(np.polyfit(np.arange(10), COL, 1)[0]); PAS_RG = float(np.polyfit(list(tt), list(tt.values()), 1)[0])
for r in tt:
    pres = range(10) if r < 6 else range(1, 10)
    for c in pres:
        s_ = -119. - COL[c]; p = P6.p1 + s_ * P6.u + tt[r] * P6.v; k = {1: 9, 2: 19, 3: 29, 4: 39, 5: 49, 6: 59, 7: 68, 8: 77}[r] + (c if r < 6 else c - 1); lu_ = any(abs(-119. - P6.st("c2", uv)[0] - COL[c]) < .3 for uv in P6.R[r])
        ajoute("rangée %d, colonne %d" % (r, c + 1), "DIS-%03d" % k, Z9, DE, p, 11., 11., "disjoncteurs, plaque", 9., "photo E ; grille ajustée (pas %.1f x %.1f mm)" % (abs(PAS_COL) * MM, PAS_RG * MM), 3. if lu_ else 5., "poussoir de disjoncteur", "diamètre supposé [E] : trou de panneau 7/16 in du Klixon 7274" if lu_ else "poussoir non lu à cette place : position déduite de la grille")
ajoute("extincteur, manomètre", "DIV-004", Z9, DE, [-21.5, -1.0, -125.5], 85., 340., None, None, "bras officiel 170,11 in (liste du TBM 940) et photo E", 15., "bouteille rouge", "x et y repris du modèle actuel [E]", marque="E")

# ------------------------------------------------------------------ 9. casquette, HomeSafe
Z10 = "10. Casquette"
for x, y, a_ in ((21.2, 17.65, -118.1), (20.7, 18.31, -118.75), (19.9, 18.95, -119.35), (18.7, 19.38, -119.5), (17.2, 19.72, -119.6), (15.8, 20.08, -119.6), (14.5, 20.62, -119.8), (13.2, 21.30, -119.9), (11.6, 21.75, -119.8), (9.4, 21.94, -119.6), (6.5, 21.99, -119.5), (4.2, 22.02, -119.45), (0., 22.03, -119.45)):
    for s_ in ((1, -1) if x else (1,)): ajoute(("lèvre de la casquette, x %+.1f" % (s_ * x)).replace(".", ",").replace("-", "−").replace("+0,0", "0"), "", Z10, DE, [s_ * x, y, a_], None, None, None, None, "photos D avec A et E, silhouette croisée ; moyenne des deux côtés", 6., "point de courbe")
X = {k: H(v)[0] for k, v in w["pts"].items()}; SDP = w["sdp"]
for k, n, l in (("hs_anneau", "HomeSafe, anneau du bouton", 26.), ("hs_icone", "HomeSafe, pictogramme", 20.), ("hs_visg", "HomeSafe, vis gauche", None), ("hs_visd", "HomeSafe, vis droite", None)):
    if k in X: ajoute(n, "CEN-001", Z10, DE, X[k], l, l, None, None, "photos A, D, E et F croisées ; diamètre estimé" if l else "photos croisées", 4., "bouton rond" if "anneau" in n else "")
LIBRES = {k: dict(x=round(float(X[k][0]), 2), y=round(float(X[k][1]), 2), a=round(float(X[k][2]), 2), sigma_formel_in=[round(float(v), 3) for v in SDP[k]]) for k in X}
if os.path.exists("postmod.json"):
    for d in json.load(open("postmod.json", encoding="utf-8")): E.append(d)
if __name__ == "__main__":
    for k, v in PLANS.items(): print(k, v)
    z = None
    for d in E:
        if d["zone"] != z: z = d["zone"]; print("#", z)
        print("%-62s %-8s %-6s x %7.2f y %6.2f a %8.2f  %s x %s mm +/-%s | %s" % (d["nom"][:62], d.get("code", ""), d["norme"][:5], d["x"], d["y"], d["a"], d.get("largeur_mm"), d.get("hauteur_mm"), d.get("incertitude_mm"), d.get("note", "")[:90]))
    print(len(E), "elements ; pas colonnes %.3f in, pas rangees %.3f in" % (PAS_COL, PAS_RG)); print({k: (v["x"], v["y"], v["a"]) for k, v in LIBRES.items()})
