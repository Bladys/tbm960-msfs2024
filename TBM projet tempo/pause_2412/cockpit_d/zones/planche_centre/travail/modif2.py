import os, re
S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src/"
def change(f, L):
    t = open(S + f, encoding="utf-8").read()
    for a, b in L:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    open(S + f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(S + f + ".neuf", S + f); print(f, len(L), "changements")

change("ecrans.py", [("lisse(c[:i + 1], 8 if H else 2)", "lisse(c[:i + 1], 8 if H else 4)"), ("courbe lisse par les points releves, 2 pas par intervalle en bas, 8 en haut", "courbe lisse par les points releves, 4 pas par intervalle en bas, 8 en haut")])
change("construit.py", [
# usure plus faible : l'avion copie est neuf
('((86, 87, 89), .18), .20, ("grain", .32, .010), "touche grise', '((86, 87, 89), .10), .20, ("grain", .32, .010), "touche grise'),
('((92, 92, 95), .18), .18, ("grain", .26, .010), "platine', '((92, 92, 95), .10), .18, ("grain", .26, .010), "platine'),
('((88, 88, 90), .18), .18, ("grain", .30, .008), "touche du GMC', '((88, 88, 90), .10), .18, ("grain", .30, .008), "touche du GMC'),
('((92, 92, 95), .24), .18, ("grain", .30, .006), "bouton du GMC', '((92, 92, 95), .10), .18, ("grain", .30, .006), "bouton du GMC'),
('((78, 78, 80), .22), .25, ("grain", .30, .010), "molette', '((78, 78, 80), .10), .25, ("grain", .30, .010), "molette'),
('((112, 112, 116), .30), .16, ("grain", .22, .004), "cadre noir', '((112, 112, 116), .10), .16, ("grain", .22, .004), "cadre noir'),
('MA.ajoute("bague_lvl", (112, 113, 116), .42, .4, .04, .05, ((140, 140, 142), .2), .15, None, "cadre gris du bouton LVL")',
 'MA.ajoute("collerette", (40, 41, 44), .17, 0, .03, .04, ((70, 70, 72), .05), .06, None, "bourrelet brillant au pied des boutons du GMC")\nMA.ajoute("bague_lvl", (124, 125, 128), .40, .3, .04, .05, ((140, 140, 142), .1), .12, None, "liseret clair du bouton LVL")\nMA.ajoute("touche_lvl", (40, 41, 44), .38, 0, .04, .05, ((70, 70, 72), .05), .10, None, "face grise du bouton LVL")'),
('"alarme_ambre", "alarme_ambre_bord"}', '"alarme_ambre", "alarme_ambre_bord", "collerette", "touche_lvl"}'),
# trou de la tole sous l'embase de LVL
('ca(BA.LV[0], BA.LV[1], 17, 17)]', 'ca(BA.LV[0], BA.LV[1], 18, 18, .55)]'),
# finesse des textures : plus de points sur les petites pieces, un peu moins sur la structure
('fixe("PLANCHE_STRUCTURE", EC.structure, E.M())', 'fixe("PLANCHE_STRUCTURE", EC.structure, E.M(), .8)'),
('fixe("CEN_GMC711", BA.gmc, B.M()); fixe("CEN_006", BA.plaquettes, B.M())', 'fixe("CEN_GMC711", BA.gmc, B.M(), 1.15); fixe("CEN_006", BA.plaquettes, B.M(), 1.3); lum = P.Famille("anneaux", {}, {}, {"BLANC": BA.anneaux_lum()}); lum.pose("CEN_GMC711", B.M(), noms={"LUM_BLANC": "CEN_GMC711_LUM"})'),
('noms={"LUM_BLANC": n + "_LUM"})["MOBILE"]', 'noms={"LUM_BLANC": n + "_LUM"}, densite=1.4)["MOBILE"]'),
('.pose(n, B.M(BA.X_(x), BA.V_(y), BA.ZG)); pousse(n, B, BA.X_(x), BA.V_(y), {"relâché": 0, "poussé": -.9})\n', '.pose(n, B.M(BA.X_(x), BA.V_(y), BA.ZG), densite=1.25); pousse(n, B, BA.X_(x), BA.V_(y), {"relâché": 0, "poussé": -.9})\n'),
('.pose("CEN_025", M); pousse("CEN_025"', '.pose("CEN_025", M, densite=1.25); pousse("CEN_025"'),
('.pose("CEN_027", M)\n', '.pose("CEN_027", M, densite=1.25)\n'),
('.pose("CEN_028", B.M(u, v_, za))', '.pose("CEN_028", B.M(u, v_, za), densite=1.2)'),
('fixe("GAU_007", BA.md302, B.M(u, v_));', 'fixe("GAU_007", BA.md302, B.M(u, v_), 1.25);'),
('.pose("GAU_008", B.M(u, v_ - 20.9, BA.MD[4]));', '.pose("GAU_008", B.M(u, v_ - 20.9, BA.MD[4]), densite=1.3);'),
('B.M(BA.MW[0][1], BA.MW[0][2]))\n', 'B.M(BA.MW[0][1], BA.MW[0][2]), 1.25)\n'),
('.pose(n, B.M(u, v_), noms={"LUM_" + c: n + "_LUM"});', '.pose(n, B.M(u, v_), noms={"LUM_" + c: n + "_LUM"}, densite=1.25);'),
('fixe("CEN_002_FIXE", BA.lvl_cadre, B.M(u, v_));', 'fixe("CEN_002_FIXE", BA.lvl_cadre, B.M(u, v_), 1.3);'),
('{"CYAN": face_lum(9.0, 4.4, 2.5 + .05, 0, 2.9)}).pose("CEN_002", B.M(u, v_), cellule={"CYAN": "LVL"}, noms={"LUM_CYAN": "CEN_002_LUM"});', '{"CYAN": BA.lvl_lettres()}).pose("CEN_002", B.M(u, v_), noms={"LUM_CYAN": "CEN_002_LUM"}, densite=1.4);'),
('fixe("CEN_001_FIXE", BA.plaque_hs, HS.M());', 'fixe("CEN_001_FIXE", BA.plaque_hs, HS.M(), 1.15);'),
('.pose("CEN_001", HS.M(), noms={"LUM_ORANGE": "CEN_001_LUM"});', '.pose("CEN_001", HS.M(), noms={"LUM_ORANGE": "CEN_001_LUM"}, densite=1.3);'),
('famille("touche_gdu", touche_gdu, "MOBILE", T(TOUCH))', 'famille("touche_gdu", touche_gdu, "MOBILE", T(TOUCH)); DT = 1.35'),
('to.pose("%s_%02d" % (t, i + 1), E.M(cx + x, EC.YT))', 'to.pose("%s_%02d" % (t, i + 1), E.M(cx + x, EC.YT), densite=DT)'),
('g = TX.lot(E, B, HS); g.cellule("LVL", 9.0, 4.4, "NOIR", "LVL", 3.1, "CYAN", "gras"); g.ecrit()', 'g = TX.lot(E, B, HS); g.ecrit()'),
('"CEN_002_LUM": "lettres LVL : éclairage du poste de nuit et mode Level engagé",', '"CEN_002_LUM": "lettres LVL : éclairage du poste de nuit et mode Level engagé", "CEN_GMC711_LUM": "anneaux au pied des boutons du GMC et de la molette : même éclairage que les gravures, environ 750 nits (0,15 fois la matière)",'),
])
change("textes.py", [
('    # touches : le texte suit la touche\n', '    x, y, *_ = BA.BOUTONS["CEN_025"]; a = math.radians(-BA.ANGLE_SPD); g.trait(B, [(X(x) + r * math.sin(a), V(y) + r * math.cos(a)) for r in (7.7, 11.6)], 1.15, noeud="CEN_027", n=BA.ZG + 2.65 + .06)      # index de la couronne, livree sur FMS\n    # touches : le texte suit la touche\n'),
('g.arc(HS, 0, 0, 11.5, -111, 111, 1.25, couleur="orange", n=.05); L = "HOMESAFE"', 'g.trait(HS, [(11.5 * math.sin(a), 11.5 * math.cos(a)) for a in np.radians(np.linspace(-111, 111, 49))], 1.25, couleur="orange", n=.05); L = "HOMESAFE"'),
])
