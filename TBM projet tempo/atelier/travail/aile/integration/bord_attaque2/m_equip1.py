import math
M = [
 # --- cotes communes
 ('AX_Y = -4.26; RECUL = .45; CABRE = 2.3 * RAD; ROULIS = 7.5 * RAD; Z_JOINT = -.5      # RECUL [M] EBACE 554, N694PB : le bord d\'attaque est à 2,2 in derrière les vis, 2,8 avec G.RADAR["vis"] ; AX_Y [M] F-HEGM -4,26',
  'AX_Y = -4.26; CABRE = 2.3 * RAD; ROULIS = 7.5 * RAD; Z_JOINT = -.5      # AX_Y [M] F-HEGM -4,26 ; le plan des vis RD["vis"] est à 2,2 in devant le bord d\'attaque [M] EBACE 554, N694PB'),
 ('OR = np.array([X0, AX_Y, RD["vis"] - RECUL])', 'OR = np.array([X0, AX_Y, RD["vis"]])'),
 # --- radome : anneaux a rotation egale
 ('_b = np.r_[np.linspace(0, .80, 7), np.linspace(.80, 1, 5)[1:]] * PI / 2; _bf =',
  '_b = np.r_[np.arctan(11.1 / RR * np.tan(np.linspace(0, PI / 2, 25)[:-1])), PI / 2]; _bf ='),
 ('# --- radome : génératrice (abscisse curviligne depuis le plan des vis)',
  '# --- radome : génératrice (abscisse curviligne depuis le plan des vis) ; 24 anneaux entre lesquels la pente tourne chaque fois de 3,75 deg : serrés au nez, larges au raccord, la silhouette ne montre aucun pan'),
 ('rang = [q for q in np.interp(_b, _bf, _gs[1:]) if q < V_BANDE[1] - .5]; rang = np.array(sorted(rang + [(a + b) / 2 for a, b in zip(rang[:-1], rang[1:])] + [2.5])); V =',
  'rang = np.array([2.5] + [q for q in np.interp(_b, _bf, _gs[1:]) if q < V_BANDE[1] - .3]); V ='),
 ('R = revolution(prof, 48, "antenne_noire", fins=fins, ang0=0.0).T(MR); rub, pts = bandes()', 'R = revolution(prof, 64, "antenne_noire", fins=fins, ang0=0.0).T(MR); rub, pts = bandes()'),
 # --- pitot
 ('# la cote a est le PIED du mât (milieu de l\'embase), pas son bord avant : la fiche dit « mast base, a -166,2 » (TBM 940 et 960, estimé) et N850BN met le milieu de l\'embase 3,45 in devant la fente du volet, soit a -165,9 [M] à .4 in près',
  '# la cote a est le PIED du mât (milieu de l\'embase), pas son bord avant. Place [M] : silhouette du pitot posée sur trois photos calées, D-FBNV (x 149,2 ; a -166,0), RIAT 700A (149,7 ; -166,5), N850BN (149,5 ; -164,7), pour un tube à 90 mm sous la peau.\n    # Hauteurs [M] F-HAHF 2022 et N961PG, à l\'échelle du tube de .625 in : mât peint .90 in, vis à .65 in, axe du tube à 3,6 in ; l\'embase dépasse le mât de .8 in devant et derrière [P] F-HAHF'),
 ('prof = float(PI_["sous_peau"]); D = Decale(x, a, "b"); z1 = 1.05      # le mât peint descend à 1,05 in, le tube coudé continue',
  'prof = float(PI_["sous_peau"]); D = Decale(x, a, "b"); z1 = .90      # le mât peint descend à .90 in, le tube coudé continue'),
 ('ovale = F.adouci([(1.36, -.40), (1.36, .40), (.55, .68), (-.75, .60), (-1.45, .16), (-1.45, -.16), (-.75, -.60), (.55, -.68)], [.35, .35, .8, .9, .12, .12, .9, .8], 24)',
  'ovale = F.adouci([(1.88, -.26), (1.88, .26), (.60, .68), (-.80, .60), (-1.80, .20), (-1.80, -.20), (-.80, -.60), (.60, -.68)], [.24, .24, .9, .9, .18, .18, .9, .9], 24)'),
 ('L.append(F.repere((sx, sy * (e - .004), .74), (de, sy, 0), (0, 0, 1)))', 'L.append(F.repere((sx, sy * (e - .004), z1 - .25), (de, sy, 0), (0, 0, 1)))'),
 ('D.reperes([(1.10, .0), (-.98, .28), (-.98, -.28)], .05)])', 'D.reperes([(1.58, .0), (-1.52, .0)], .05)])'),
 ('r = PI_["d"] / 2; tip = .9575 + 3.5; \n    tb, dos = tube_pitot(prof, r, tip);', 'r = PI_["d"] / 2; tip = PI_["bout"] - a\n    tb, dos = tube_pitot(prof, r, tip, z0=z1 - .15);'),
 ('ref="[O] quatre vis du mât ; [E] trois vis d\'embase"', 'ref="[O] quatre vis du mât ; [E] deux vis d\'embase"'),
 # --- sonde, mise a l'air libre, ferrure : cotes communes
 ('H_SONDE = float(mm(25.0))                                                      # [M] F-HAHF EBACE 651, caméra calée : 15 px à 15,3 px/in ; la cote commune (42 mm) comptait aussi le reflet dans la peau brillante\n\n\ndef sonde():\n    o = G.OAT; x, a, r, h = o["x"], o["a"], o["d"] / 2, H_SONDE;',
  'def sonde():      # hauteur G.OAT["h"] : 25 mm [M] F-HAHF EBACE 651, caméra calée, 15 px à 15,3 px/in ; le reste de la tache est le reflet dans la peau brillante\n    o = G.OAT; x, a, r, h = o["x"], o["a"], o["d"] / 2, float(o["h"]);'),
 ('EVENT = dict(x=206.0, a=(-150.4, -154.4), h=1.02)                              # [M] N850BN (carte', '# G.MISE_A_L_AIR [M] N850BN (carte'),
 ('m_ = G.MISE_A_L_AIR; af, ar = EVENT["a"]; L = af - ar; w, h = float(m_["l"]) / 2, EVENT["h"]; D = Decale(EVENT["x"], af, "b");', 'm_ = G.MISE_A_L_AIR; af, ar = m_["a"]; L = af - ar; w, h = float(m_["l"]) / 2, float(m_["h"]); D = Decale(m_["x"], af, "b");'),
 ('for a, cotes in ((-150.95, (1, -1)), (-153.30, (1, -1))): Mv += [pose(EVENT["x"] + 1.12 * q, a, "b", .005) for q in cotes]', 'for a in (af - .55, ar + 1.10): Mv += [pose(m_["x"] + 1.12 * q, a, "b", .005) for q in (1, -1)]'),
 ('FERRURE = dict(x=170.7, a=-163.4, l=1.50, h=1.33, trou=.39)                      # [M] place', '# G.AMARRAGE [M] place'),
 ('d\'où les 45 mm et le trou allongé de la cote commune\n', 'd\'où les 45 mm et le trou allongé des fiches. Peinte comme l\'aile [M] D-FBNV (ferrure blanche sous une aile blanche), N850BN, N961PG\n'),
 ('m_ = FERRURE; x, a, l, h = m_["x"], m_["a"], m_["l"], m_["h"]; D = Decale(x, a, "b");', 'm_ = G.AMARRAGE; x, a, l, h = m_["x"], m_["a"], float(m_["l"]), float(m_["h"]); D = Decale(x, a, "b");'),
 ('-.125, .125, .035, "acier_nu", bas=.035, trous=[cercle(0, h - l / 2, m_["trou"], 20)]).T(Mp)', '-.125, .125, .035, "fuselage_ext", bas=.035, trous=[cercle(0, h - l / 2, float(m_["trou"]) / 2, 20)]).T(Mp)'),
 # --- purges
 ('''    """robinets de purge : cuvette sombre, bride à huit vis, joint torique, poussoir à deux plats et fente en croix [O] dessin du manuel, pièce TB1052050001"""
    L = []
    for i, (x, a) in enumerate(G.PURGES):
        M = pose(x, a, "b"); D = Decale(x, a, "b"); cuv = T.moulure(PEAU, D(cercle(0, 0, 1.16, 26)), [(.12, -.04), (.10, .012), (-.14, .016)], "anodise_noir"); br = revolution([(-.05, 1.06), (.026, 1.04), (.030, .64), (.018, .40)], 26, "alu_noir_fond"); jo = revolution([(.02, .580), (.066, .545), (.02, .49)], 20, "joint_noir")
        t = [(.52 * math.cos(q), max(-.40, min(.40, .52 * math.sin(q)))) for q in np.linspace(0, 2 * PI, 20, endpoint=False)]; po = tete([(.95 * x_, .95 * y_) for x_, y_ in t], croix(.27, .045, 45), .105, .07, "bronze", "interieur_noir", flancs=[(t, .080), (t, -.01)]); vis = T.seme(revolution([(.02, .088), (.046, .070), (.036, 0)], 6, "visserie", seuil=60), [tra(.835 * math.cos(q), .835 * math.sin(q), 0) for q in np.radians(np.arange(8) * 45 + 22.5)])
''',
  '''    """robinets de purge : bride sombre à fleur, à huit vis, et tête ronde de laiton à deux méplats, percée au centre, qui dépasse de 7 mm [O] dessin du manuel p. 790, pièce TB1052050001 ; [M] photo Daher des portes : tête .56 de la bride, flanc de .26 à .29 in"""
    L = []; q = np.radians(np.linspace(-58.5, 58.5, 12)); t = [(.61 * math.cos(v), .61 * math.sin(v)) for v in np.r_[q, q + PI]]
    for i, (x, a) in enumerate(G.PURGES):
        M = pose(x, a, "b"); br = revolution([(-.05, 1.10), (.014, 1.10), (.028, 1.07), (.032, .52)], 40, "alu_noir_fond"); po = lisse(tete([(.92 * x_, .92 * y_) for x_, y_ in t], cercle(0, 0, .13, 12), .300, .09, "bronze", "interieur_noir", flancs=[(t, .255), (t, .02)]), 25)
        vis = T.seme(revolution([(.022, .092), (.046, .074), (.036, 0)], 10, "acier_sombre", seuil=60), [tra(.86 * math.cos(q), .86 * math.sin(q), 0) for q in np.radians(np.arange(8) * 45 + 22.5)])
'''),
 ('dict(p=garde_sens(cuv + (br + jo + po).T(M)), nom="EQ_PURGE_" + n, ouvert=1, libelle="Purge de carburant " + mot + " : bride, joint torique et poussoir de laiton", ref="[O] manuel ; [M] place ; [E] épaisseurs"',
  'dict(p=garde_sens((br + po).T(M)), nom="EQ_PURGE_" + n, ouvert=1, libelle="Purge de carburant " + mot + " : bride sombre et tête de laiton à deux méplats", ref="[O] manuel ; [M] place, tête et saillie"'),
 # --- etiquettes sans preuve
 ('''    e("eq_amarrage", FERRURE["x"] + 1.36, FERRURE["a"], "b", (0, 0, 1), 1.9, 1.15, "Repère du point d'amarrage et de levage", "[R] marquage au catalogue ; [E] dessin"); e("eq_purge_ext", G.PURGES[0][0], G.PURGES[0][1] + 1.95, "b", (-1, 0, 0), 1.9, .55, "Repère de la purge de carburant extérieure", "[E] texte", image="eq_purge"); e("eq_purge_int", G.PURGES[1][0], G.PURGES[1][1] + 1.95, "b", (-1, 0, 0), 1.9, .55, "Repère de la purge de carburant d'emplanture", "[E] texte", image="eq_purge")
    e("eq_pitot", G.PITOT["x"] - 1.9, G.PITOT["a"], "b", (0, 0, 1), 2.2, .60, "Avertissement près du pitot chauffant", "[E] texte")
''',
  '''    # rien sous l'aile : le manuel (§ 2.9, trente-trois plaquettes) n'y cite aucun marquage, et N850BN (14 px/in), D-FBNV et N961PG n'en montrent ni aux purges, ni au pitot, ni à la ferrure ; la flèche rouge de la ferrure n'est vue que sur un 700A militaire
'''),
]
