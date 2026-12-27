# -*- coding: utf-8 -*-
"""25/12 : quincaillerie accordee a l'assise plus etroite ; pieces accrochees au lieu de flotter ; boucles de reglage allegees."""
import os
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/"
def patch(nom, L):
    t = open(R + nom, encoding="utf8").read()
    for a, b in L: assert t.count(a) == 1, (nom, t.count(a), a[:80]); t = t.replace(a, b)
    open(R + nom + ".neuf", "w", encoding="utf8", newline="\n").write(t); os.replace(R + nom + ".neuf", R + nom); print(nom)
patch("quincaillerie.py", [
 ("x0, x1, z0, z1, y0, y1 = -210.0, 195.0, -104.0, 285.0, -318.0, -206.5", "x0, x1, z0, z1, y0, y1 = -BAC, BAC, -104.0, 285.0, -318.0, -206.5"),
 ("def jupe():", "BAC = 188.0                                               # demi-largeur du bac : en retrait sous le cuir, comme sur le vrai siege\n\n\ndef jupe():"),
 ("c = [(-97, -206), (-8, -206), (-9, -190), (-34, -166)]", "c = [(-97, -234), (-14, -234), (-8, -228), (-9, -190), (-34, -166)]"),
 ("return q.T(tra(212.4, 0, 0)) if cote > 0 else q.T(tra(-217.4, 0, 0))", "return q.T(tra(212.4, 0, 0)) if cote > 0 else q.T(tra(-217.4, 0, 0))\n\n\ndef patte_flasque(cote):\n    \"\"\"Cale d'acier entre le bac et la plaque : la plaque est vraiment portee.\"\"\"\n    b = caisson(BAC - .3, 212.6, -88, -22, -230, -213, 1.5, .8, 2, \"alu_anodise_noir\"); return b if cote > 0 else b.T(tra(-(BAC + 212.3), 0, 0))"),
 ("O.append(boite(2 * h, 7.0, 0, 3.4, 1.0, .7, fin=fin).T(tra(0, 13.4, 2.6))); O.append(boite(2 * h, 5.0, 0, 2.4, 1.0, .5, fin=fin).T(tra(0, -17.4, 1.0))); O.append(boite(25, patte, 0, 1.8, 2.5, .4, fin=\"sangle\").T(rot(\"X\", -2.0)).T(tra(0, 18 + patte / 2, 4.2)))",
  "r = lambda a, b: [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)]; O.append(plaque(r(2 * h, 7.0), 3.4, .8, fin).T(tra(0, 13.4, 2.6))); O.append(plaque(r(2 * h, 5.0), 2.4, .6, fin).T(tra(0, -17.4, 1.0))); O.append(plaque([(-12.5, -patte / 2), (12.5, -patte / 2), (12.5, patte / 2 - 3), (9.5, patte / 2), (-9.5, patte / 2), (-12.5, patte / 2 - 3)], 1.8, .4, \"sangle\").T(rot(\"X\", -2.0)).T(tra(0, 18 + patte / 2, 4.2)))"),
])
patch("construire.py", [
 ("for c in (1, -1): asi.piece(Q.flasque(c), None, \"flasque\", .7);", "for c in (1, -1): asi.piece(Q.patte_flasque(c), None, \"cale\", .4); asi.piece(Q.flasque(c), None, \"flasque\", .7);"),
 ("for nom, o, ang in ((\"SIE_003_01\", (-215.2, -262, 170), 12), (\"SIE_004_01\", (-225.2, -182, 26), 30)):", "for nom, o, ang in ((\"SIE_003_01\", O_HAUTEUR, 12), (\"SIE_004_01\", O_DOSSIER, 30)):"),
 ("pied=-5.0 if \"003\" in nom else -8.1", "pied=-(-O_HAUTEUR[0] - Q.BAC + .2) if \"003\" in nom else -8.0"),
 ("def siege():", "O_HAUTEUR, O_DOSSIER = (-203.2, -262, 170), (-225.2, -200, -24)      # pivots des leviers : sur le bac, et sur la plaque du dossier\n\n\ndef siege():"),
])
t = open(R + "mouvements.py", encoding="utf8").read(); t = t.replace("(-215.2, -262, 170)", "O_HAUTEUR").replace("(-225.2, -182, 26)", "O_DOSSIER"); open(R + "mouvements.py", "w", encoding="utf8", newline="\n").write(t)
