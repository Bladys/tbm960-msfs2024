# -*- coding: utf-8 -*-
"""Colonne droite de N960JB, puis ecriture de postmod.json (pieces d'apres modification) et de postmod_texte.json"""
import sys, json, os, numpy as np
RV = json.load(open("postmod_cam.json")); sys.argv = ["postmod.py", "rien"]
if os.path.exists("postmod.json"): os.remove("postmod.json")
from postmod import *
json.dump(RV, open("postmod_cam.json", "w")); V, P, N = (np.array(RV[k]) for k in "VPN"); AP = EL.AP; MM = 25.4
def T2_(n): return pt("PFD 2, touche %d" % n) + np.array([0, 0, -.06])
tr = [(287.5, 632), (331.5, 631), (375.5, 630), (419.5, 628.5), (463, 627.5), (506, 626.5), (549, 625.5), (591.5, 624.5), (634.5, 623), (676.5, 621.5), (718.5, 620.5), (759.5, 619.5)]
A = [(T2_(i + 1), t, 1.2, "T%d" % (i + 1)) for i, t in enumerate(tr)] + [(vis("PFD 2", 0), (234, 237), 1.2, "hg"), (vis("PFD 2", 1), (810, 237.7), 1.2, "hd"), (vis("MFD", 1), (129, 236), 1.5, "M hd")]
c = cam("Q, colonne droite de N960JB", A, (1151, 647), 950., 200., 25., [(-12, 16, -132), (-10, 18, -136), (-14, 14, -130)], (-.3, 0, .3), (-.3, -.1, .1, .3)); RV["Q"] = list(map(float, c)); json.dump(RV, open("postmod_cam.json", "w"))
for h in (0, .3): dit("BACKUP droit h %.1f" % h, c, (898.3, 377.3), "colonne", h)
dit("BACKUP droit, base", c, (894, 376.7), "colonne")
for h in (.5, .65): dit("BARO droit h %.2f" % h, c, (913.3, 450), "colonne", h)
dit("fente SD haute", c, (825, 350), "ecran"); dit("fente SD basse", c, (822.3, 418.3), "ecran")
vh, vb = dit("vis haute", c, (886.7, 305.7), "colonne"), dit("vis basse", c, (949.3, 625.7), "colonne"); dit("sommet de la plaque", c, (890, 291.7), "colonne"); ci = dit("bord interieur, y 548", c, (847.3, 548), "colonne"); ce = dit("bord exterieur, le plus large", c, (968.3, 528), "colonne"); cb = dit("bord exterieur bas", c, (965, 628), "colonne")
quad("cadre BACKUP droit", c, [(865, 344.3), (923.3, 343.3), (933.3, 399), (862.7, 399)], "colonne"); quad("cadre BARO droit", c, [(860.7, 417.7), (943.3, 417), (953.3, 470), (859.3, 471.7)], "colonne")
O = []
def aj(nom, code, zone, xya, l, h_, plan_, sa, methode, inc, forme="", note="", marque="M"):
    d = dict(nom=nom, code=code, zone=zone, norme=AP, x=round(float(xya[0]), 2), y=round(float(xya[1]), 2), a=round(float(xya[2]), 2), largeur_mm=None if l is None else round(float(l), 1), hauteur_mm=None if h_ is None else round(float(h_), 1), forme=forme, plan=plan_, saillie_mm=sa, methode=methode, incertitude_mm=inc, marque=marque, note=note); O.append({k: v for k, v in d.items() if v not in (None, "")})
mV = "image de la vidéo V0XP (2616 s), caméra calculée sur 24 pièces communes, écart médian 1 px"; mN = "image de N960JB, caméra calculée sur le GMC 711 et le MD302, écart médian 1,2 px"; Z2, Z3, Z4 = EL.Z2, EL.Z3, EL.Z4
q = lambda cam_, uv, pl, h=0.: H(lire(cam_, uv, pl, h))[0]
def dist(cam_, a, b, pl): return np.linalg.norm(lire(cam_, a, pl) - lire(cam_, b, pl)) * MM
aj("LVL", "CEN-002", Z2, q(N, (555.5, 201), "bandeau", .1), 17, 17, "bandeau", 2.5, mN, 2., "poussoir carré", "prend la place de l'ancien BARO du pilote")
qp, lp, hp = quad("plaque", N, [(868.5, 60), (1011, 54), (1008, 108.5), (865, 111)], "bandeau"); aj("plaque d'immatriculation", "CEN-006", Z2, qp, lp, hp, "bandeau", 2.5, mN, 2., "plaque", "centrée sur l'avion, au-dessus du GMC 711")
qe, le, he = quad("etiquette", N, [(663.5, 75), (850, 65), (848.5, 108.5), (662, 114)], "bandeau"); aj("étiquette d'usage de HomeSafe", "", Z2, qe, le, he, "bandeau", None, mN, 2., "étiquette")
pb = [q(V, u, "colonne") for u in ((205, 495), (75, 525))]; g1 = q(V, (198.75, 397.5), "colonne")
aj("plaque de la colonne gauche", "", Z3, [20.6, 12.9, -113.19], 64, 184, "colonne", None, mV + " ; haut et bord oblique : photo D", 4., "trapèze à sommet arrondi", "de y 16,5 à y %.2f ; bord intérieur vertical à x %.2f ; bord extérieur oblique jusqu'à x 21,9 vers y 12, puis vertical ; largeur = celle du bas. Bas caché par le volant sur les photos d'avant modification" % (pb[0][1], g1[0])); O[-1]["norme"] = EL.DE
aj("BARO gauche, bouton", "GAU-002", Z3, q(V, (162, 268.3), "colonne", .65), 14, 14, "colonne", 16., mV, 3., "bouton rond PUSH STD")
def cadre(nom, code, hd, bd, bg):
    a, b, g = (q(V, u, "colonne") for u in (hd, bd, bg)); aj(nom, code, Z3, [(b[0] + g[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], (g[0] - b[0]) * MM, dist(V, hd, bd, "colonne"), "colonne", None, mV, 3., "trapèze", "largeur = celle du bas")
cadre("cadre gravé BARO gauche", "GAU-002", (180.5, 241.75), (185, 301.25), (93, 304)); cadre("cadre gravé CB LIGHT (colonne)", "GAU-012", (186.25, 322.5), (190.75, 378.75), (72, 391.25)); O[-1]["norme"] = EL.OPT
aj("CB LIGHT, poussoir (colonne, avions à option ANCILL)", "GAU-012", Z3, q(V, (133, 360.75), "colonne", .05), 9.9, 9.9, "colonne", 1.5, mV, 3., "poussoir rond lumineux", "partie blanche de 7,3 mm ; sans ANCILL, cette place reste vide"); O[-1]["norme"] = EL.OPT
aj("SEATS HTRS MASTER, poussoir", "GAU-003", Z3, q(V, (139.8, 453.3), "colonne", .05), 10.1, 10.1, "colonne", 1.5, mV, 3., "poussoir rond lumineux", "la figure 7.3.6 du manuel le met à la même place, à 5 mm près")
qs, ls, hs = quad("cadre SEATS", V, [(74.3, 421.7), (192.7, 405.7), (197.3, 466), (80.7, 489.3)], "colonne"); aj("cadre gravé SEATS HTRS MASTER", "GAU-003", Z3, qs, ls, hs, "colonne", None, mV, 3., "cadre")
for n, u in (("intérieure", (188.3, 481)), ("extérieure", (90.7, 502.7))): aj("vis basse " + n + " de la colonne gauche", "", Z3, q(V, u, "colonne"), None, None, "colonne", None, mV, 3., "vis")
aj("vis basse de la colonne droite", "", Z3, vb, None, None, "colonne", None, "image de N960JB, caméra calculée sur le PFD 2", 3., "vis")
aj("plaque de la colonne droite", "", Z3, [-20.6, 12.9, -113.19], 64, 184, "colonne", None, "image de N960JB, caméra calculée sur le PFD 2", 4., "trapèze à sommet arrondi", "bord intérieur vertical à x %.2f ; bord extérieur au plus large x %.2f à y %.1f ; bas caché par le volant, pris comme à gauche [E]" % (ci[0], ce[0], ce[1])); O[-1]["norme"] = EL.DE
qa, la, ha = quad("cadre ANCILL", V, [(118.3, 535), (175, 521), (195.7, 595), (139, 614)], "bas"); aj("cadre gravé de la case basse gauche (CB LIGHT ou ANCILL)", "GAU-012", Z4, qa, la, ha, "bas", None, mV, 3., "cadre")
aj("ANCILL, garde basculante (option)", "", Z4, q(V, (167, 571.3), "bas", .3), dist(V, (250, 530), (362, 500), "bas") / 3, None, "bas", 8., mV, 4., "garde basculante", "même pièce que MICRO / MASK")
O[-1].update(norme=EL.OPT, largeur_mm=22.0, hauteur_mm=28.0, note="même case que CB LIGHT du bas : jamais les deux ; même pièce que MICRO / MASK ; taille reprise de celle-ci")
d1, d2 = q(P, (318.75, 517.5), "bas", .05), q(P, (347, 520), "bas", .05); ref = q(V, (219, 550.7), "bas", .05); cb = d1 + (ref - d2)
aj("CB LIGHT, poussoir (case basse gauche, avions sans ANCILL)", "GAU-012", Z4, cb, 10, 10, "bas", 1.5, "figure 7.3.6 du manuel, placée par rapport au poussoir DISPLAY", 4., "poussoir rond lumineux", "cas de la figure du manuel : c'est celui à construire ; seulement SANS option ANCILL (même case que la garde ANCILL)")
aj("HOUR METER, poussoir DISPLAY", "GAU-014", Z4, ref, 10, 10, "bas", 1.5, mV, 3., "poussoir rond lumineux")
qh, lh, hh = quad("cadre HOUR", V, [(185, 518.3), (320, 482.3), (337.7, 544), (205.7, 591)], "bas"); aj("cadre gravé HOUR METER", "GAU-015", Z4, qh, lh, hh, "bas", None, mV, 3., "cadre")
qc, lc, hc = quad("compteur", V, [(244, 531.7), (311, 512.3), (316, 531), (249.3, 552.3)], "bas"); aj("compteur horaire, fenêtre claire", "GAU-015", Z4, qc, lc, hc, "bas", None, mV, 3., "rectangle", "l'aspect du compteur varie d'un avion à l'autre ; avant modification : façade de 48 × 24 mm au même centre")
qm, lm, hm = quad("cadre MICRO", V, [(326.7, 479), (365, 470), (381.3, 529), (344.5, 541.2)], "bas"); aj("cadre gravé MICRO", "GAU-016", Z4, qm, lm, hm, "bas", None, mV, 3., "cadre")
aj("MICRO / MASK, garde basculante", "GAU-017", Z4, q(V, (364.6, 511), "bas", .3), 23.6, 25.5, "bas", 8., mV, 4., "garde basculante", "taille reprise de la mesure d'avant modification")
aj("MICRO / MASK, poussoir", "GAU-016", Z4, q(V, (364.6, 511), "bas", .3), 17, 17, "bas", 7.6, mV, 4., "poussoir carré", "sous la garde ; taille reprise des poussoirs voisins")
json.dump(O, open("postmod.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); G = {(d["nom"]): d for d in O}
f = lambda v, n=2: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−"); k = lambda n: "(%s ; %s)" % (f(G[n]["x"]), f(G[n]["y"]))
T = ["**Ce qui change après MOD70-0800-00 (avion à construire).** Places mesurées sur deux avions d'après modification : une vidéo de 2025 et N960JB. Coordonnées (x ; y) dans H.", "",
 "| pièce | avant | après |", "|---|---|---|",
 "| BARO du pilote | bandeau haut (5,48 ; 18,75) | colonne gauche %s |" % k("BARO gauche, bouton"), "| LVL | au-dessus du GMC 711 (0,46 ; 20,37), 17 × 11 mm | ancienne place du BARO %s, carré de 17 mm |" % k("LVL"), "| Plaque d'immatriculation | (−2,90 ; 20,39) | centrée %s, même taille |" % k("plaque d'immatriculation"), "| Étiquette HomeSafe | (3,18 ; 20,33) | %s, même taille |" % k("étiquette d'usage de HomeSafe"),
 "| SEATS HTRS MASTER | inverseur en colonne (20,32 ; 13,04) | poussoir lumineux %s |" % k("SEATS HTRS MASTER, poussoir"), "| CB LIGHT | inverseur, case basse gauche (20,79 ; 8,02) | poussoir lumineux, case basse gauche %s |" % k("CB LIGHT, poussoir (case basse gauche, avions sans ANCILL)"), "| CREW MUSIC | platine droite | supprimé |", "",
 "Option ANCILL (avion de la vidéo) : le poussoir ANCILL sous garde prend la case basse gauche, et CB LIGHT monte en colonne %s. La figure 7.3.6 du manuel n'a pas ANCILL : construire sans." % k("CB LIGHT, poussoir (colonne, avions à option ANCILL)"), "", "Restent en place : DISPLAY BACKUP (écart 2 mm au plus), micro de bord (0,7 mm), voyants MASTER, colonne droite, DE ICE, PRESSURIZATION, ECS, GMC 711, panneau supérieur (voir chapitre 9)."]
json.dump(T, open("postmod_texte.json", "w", encoding="utf-8"), ensure_ascii=False); print(len(O), "pieces d'apres modification")
for d in O: print("%-60s x %6.2f y %6.2f a %8.2f  %s x %s" % (d["nom"][:60], d["x"], d["y"], d["a"], d.get("largeur_mm"), d.get("hauteur_mm")))
