# -*- coding: utf-8 -*-
"""quatrieme passe sur le coffre et la prise : feutre plus fin, fente du bas de porte, barre plus ronde, housse froissee et cousue, cables et etiquettes, faces cachees."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:160]); t = t.replace(a, b)


# ---- cadre : la premiere aile repart sous la tole ; elle s'arretait a la fente et l'on voyait le primaire vert de la structure
rem("COTE_E = [.05, .032,", "COTE_E = [.30, .032,")
# ---- feutre
rem('FEUTRE = dict(atlas="T", densite=.35, detail="MOQUETTE")', 'FEUTRE = dict(atlas="T", densite=.6, detail="MOQUETTE") ')
rem('"[E] place", (-5, 4, 0), ouvert=1, **FEUTRE))', '"[E] place", (-5, 4, 0), densite=.3, ouvert=1))')
# ---- barre de remorquage
rem('(X(18.6), .69), (X(18.6), 0)], 24, "rouge_peint"', '(X(18.6), .69), (X(18.6), 0)], 32, "rouge_peint"'); rem('(X(10.3), .78), (X(10.3), 0)], 20, "rouge_peint")', '(X(10.3), .78), (X(10.3), 0)], 24, "rouge_peint")')
rem('(X(20.78), .92), (X(20.78), .85)], 22, "plastique_blanc", ferme=True)', '(X(20.78), .92), (X(20.78), .85)], 32, "plastique_blanc")'); rem('(X(10.38), .90), (X(10.38), .77)], 20, "inox_poli", ferme=True)', '(X(10.38), .90), (X(10.38), .77)], 24, "inox_poli")')
rem('(1.82, .435), (1.88, .38), (1.88, .12)], 22, "caoutchouc_noir", ferme=True)', '(1.82, .435), (1.88, .38), (1.88, .12)], 26, "caoutchouc_noir")')
rem('(23.48, y - 2.67, a + .02)], .045, 6, "inox", .6)', '(23.48, y - 2.67, a + .02)], .045, 6, "inox", .34)')
rem('(.42, r + .08), (.42, r - .02)], 18, "caoutchouc_noir", ferme=True)', '(.42, r + .08), (.42, r - .02)], 20, "caoutchouc_noir")'); rem('bloc(rect(.80, 1.10, .1, pas=60), -.03, A_AV - a - r - .04, .04, "alu_brut")', 'bloc(rect(.80, 1.10, .1, pas=90), -.03, A_AV - a - r - .04, .04, "alu_brut")')
rem('    L.append(d_(barre + s, "SOUTE_BARRE_TUBE"', '    s = oriente(barre + s); s.sens = True; L.append(d_(s, "SOUTE_BARRE_TUBE"'); rem('cordelettes et brides", "[M] LVY1 longueur, diamètre, bague, goupilles ; [E] brides", (0, 0, -8)))', 'cordelettes et brides", "[M] LVY1 longueur, diamètre, bague, goupilles ; [E] brides", (0, 0, -8), ouvert=1))')
# ---- housse : plis de vinyle a crete etroite, froncis au pied, tension depuis la pointe, rang de couture
rem('''        t = np.clip((-1.2 - y) / 6.0, 0, 1);''', '''        cr = lambda s: (1 - np.abs(np.sin(PI * s))) ** 1.6; pied_ = np.clip((-3.0 - y) / 2.8, 0, 1); d = np.hypot(y - .1, a + 86.0); te = np.arctan2(.1 - y, a + 86.0)      # crete etroite, creux large
        r = r + .085 * pied_ * cr((a + .12 * y + .22 * np.sin(.9 * y)) / .92) + .075 * np.exp(-d / 3.4) * np.clip((d - .5) / 1.0, 0, 1) * cr(2.3 * te) + .045 * cr((.80 * a + .60 * y + .35 * np.sin(.8 * y)) / 1.75) + .040 * cr((-.42 * a + .91 * y + .30 * np.sin(.9 * a)) / 2.05)
        t = np.clip((-1.2 - y) / 6.0, 0, 1);''')
i = t.index('    return [d_(soude(c.coule(c.union(h, g2, r=.12)'); j = t.index("\n", i)
t = t[:i] + '''    o = soude(c.coule(c.union(h, g2, r=.12), (-9.23, yb - .37, -87.04), (1.0, 3.4, -75.9), "SOUTE_HOUSSES", 2500, "rouge_vif", pas=.125, directions=[(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]), 38.0); s = Piece()
    for P in ([(77.30, -7.2), (77.40, -4.4), (77.95, -2.2), (78.75, -.72), (80.3, -.20), (82.1, .20), (83.8, .14), (85.35, -.42)], [(85.35, -.42), (85.08, -2.6), (84.78, -4.9), (84.62, -7.2)]): s += RB.ruban(*RB.sur_maillage(o, np.array(souple([(.9, y, -a) for a, y in P], .34)), dehors=(1, 0, 0)), "couture_sombre", leve=.012)
    return [d_(o, "SOUTE_HOUSSES", FU, "Housses rouges en vinyle, rangées debout sur la bosse du plancher", "[M] LVY1 contour, coin pointu, grand pli ; [E] dos, profondeur et seconde housse", (0, 6, 0), densite=D_CUIR, detail="CUIR"), d_(s, "SOUTE_HOUSSES_COUTURE", FU, "Couture du bord de la housse rouge", "[E]", (0, 6, 0), atlas="U", ouvert=1)]''' + t[j:]
# ---- coffret electrique : cables des trois connecteurs, avec leur manchon de reperage
rem('''    p += tige(0, 3.24, .11, 10, "soute_kaki")''', '''    for c, d, Q in (((13.05, 9.18, -80.76), (.39, .57, -.72), [(12.55, 8.52, -80.02), (11.8, 8.36, -79.7), (10.6, 8.34, -79.9)]), ((12.95, 9.06, -83.68), (.73, .68, -.08), [(12.2, 8.46, -83.62), (11.4, 8.34, -83.5), (10.2, 8.33, -83.2)]), ((12.95, 8.91, -85.50), (.87, .15, -.46), [(12.05, 8.66, -84.98), (11.3, 8.42, -84.6), (10.2, 8.33, -84.2)])):
        g = B.norme(np.array(d)); e = np.array(c) - .26 * g; P = np.array(souple([e, e - .34 * g] + Q, .55)); p += balaye(P, .125, 7, "gaine_noire") + revolution([(-.30, 0), (-.30, .15), (.05, .23), (.05, 0)], 9, "noir_satin").T(repere(e, g)) + tige(-.15, .15, .148, 9, "cable_blanc").T(repere(.5 * (P[2] + P[3]), P[3] - P[2]))
    p += tige(0, 3.24, .11, 10, "soute_kaki")''')
rem('''"[M] LVY1 ; [E] fonction inconnue", (2, 0, -3), densite=.7)); return L''', '''"[M] LVY1 ; [E] fonction inconnue", (2, 0, -3), densite=.7)); L.append(d_(tetes([((M @ [x, y, 1.262, 1])[:3], (0, 0, -1)) for x in (-1.10, 1.10) for y in (-2.50, 2.50)], .23), "SOUTE_COFFRET_VIS", FU, "Quatre vis du couvercle du coffret crème", "[E]", (2, 0, -3.5), atlas="U", ouvert=1)); return L''')
# ---- anneaux d'arrimage
rem('an = G.tore(0, .47, .075, 18, 6, "inox")', 'an = G.tore(0, .47, .075, 18, 5, "inox")')
# ---- calculateur : plots reduits a ce qui se voit, faisceaux moins decoupes
rem('pied = revolution([(.11, 0), (.11, .57), (.50, .57), (.50, 0)], 10, "caoutchouc_noir")', 'pied = revolution([(.11, .50), (.57, .50)], 10, "caoutchouc_noir")')
rem('(X0, Y0, A_AV - 1.80)], 2.0)); p = balaye(P, .40, 8, ga)', '(X0, Y0, A_AV - 1.80)], 1.0)); P = trace(P, 13.0, 5.0); p = balaye(P, .40, 8, ga)')
rem('ar - .05)], 1.6)); p += balaye(Q, .30, 8, ga)', 'ar - .05)], 1.0)); Q = trace(Q, 13.0, 5.0); p += balaye(Q, .30, 8, ga)')
rem('H_CAL(x + s * .28, Y_FX + .38, 1.42)] + f, r * .56, 8, ga, 1.2)', 'H_CAL(x + s * .28, Y_FX + .38, 1.42)] + f, r * .56, 7, ga, 1.6)')
# ---- baie : vrai boudin au bord, tole vue d'un seul cote
i = t.index("    D = T.serre(T.decale(C_TR, .035), 1.2, 1.2); W = T._dehors(D, True)"); j = t.index("\n", i)
t = t[:i] + '''    D = T.serre(T.decale(C_TR, .035), 1.2, 1.2); W = T._dehors(D, True); E, H = (np.broadcast_to(np.array(v), (len(D), 10)) for v in ((.30, -.012, -.022, -.060, -.120, -.158, -.168, -.20, -.20, .30), (-.12, -.12, -.098, -.082, -.082, -.098, -.12, -.12, -.17, -.17))); p = ouvre(anneau(sections(D, W, E, H, KC), ["noir_satin"] + ["joint_noir"] * 5 + ["noir_satin"] * 2 + ["cuivre"] * 2))      # joint boudin au bord de la feuillure''' + t[j:]
rem('p += nappe(G0, G0 + EP_BAIE * np.c_[m, np.zeros(len(m))][:, None], "gris_boitier")', 'p += ouvre(nappe(G0, G0 + EP_BAIE * np.c_[m, np.zeros(len(m))][:, None], "gris_boitier", "cuivre", "cuivre"))')
rem('p += extrusion(q, min(a, a + da), max(a, a + da), fin="gris_boitier")', 'p += ouvre(extrusion(q, min(a, a + da), max(a, a + da), fin="gris_boitier"), vers=(0, 0, 1.0 if da > 0 else -1.0))')
rem('''"[M] ouverture ; [E] profondeur et parois", (-6, 3, 0), densite=.7)); return L''', '''"[M] ouverture ; [E] profondeur et parois", (-6, 3, 0), densite=.7, ouvert=1)); return L'''); rem('    L.append(d_(p, "GPU_BAIE", FU,', '    p.sens = True; L.append(d_(p, "GPU_BAIE", FU,')
# ---- prise : derriere l'embase, seulement les deux cables et leurs ecrous
i = t.index("    for x, r in ((1, .1875), (0, .1875), (-1, .095)): q += tige(-.86"); j = t.index("\n", i)
t = t[:i] + '''    for x, r in ((1, .1875), (0, .1875)): q += B.propre(G.six_pans(3.2 * r, 1.5 * r, 0, "visserie", z0=-.10 - 1.6 * r)).T(tra(x, 0, 0)) + tige(-.30 - 2.4 * r, -.16 - 1.5 * r, 2.1 * r, 10, "cuivre").T(tra(x, 0, 0))''' + t[j:]
rem('q += B.cable(P, .21, 9, "gaine_noire", .7)', 'q += B.cable(P, .21, 8, "gaine_noire", 1.1)')
rem('(1.18, .37), (1.18, 0)], 24, "nickel", seuil=30)', '(1.18, .37), (1.18, 0)], 20, "nickel", seuil=30)'); rem('(1.76, .27), (1.76, 0)], 28, "alu_poli_ext", seuil=30)', '(1.76, .27), (1.76, 0)], 24, "alu_poli_ext", seuil=30)'); rem('somme([tige(.09, .15, .075, 8, "visserie", .02).T(tra(x, y, 0)) for x in (-.37, .37) for y in (-.37, .37)])', 'somme([VIS6(.075, .09, .15).T(tra(x, y, 0)) for x in (-.37, .37) for y in (-.37, .37)])')
# ---- cable de parc
rem('P = trace(P, 8.0, 7.0)', 'P = trace(P, 10.5, 9.0)'); rem('q = balaye(P + .285 * s, .275, 12, "silicone_orange") + balaye(P - .285 * s, .275, 12, "silicone_orange")', 'q = balaye(P + .285 * s, .275, 11, "silicone_orange") + balaye(P - .285 * s, .275, 11, "silicone_orange")'); rem('q += bloc(ovale(1.20, .64, 20), -.13, .13, .03, "noir_mat", bas=.03)', 'q += bloc(ovale(1.20, .64, 16), -.13, .13, .03, "noir_mat", bas=.03)')
# ---- etiquettes
rem('''    pose("coffret_creme",''', '''    pose("coffre_eps", "SOUTE_ELEC", (12.70, 10.46, -82.9), (1, 0, 0), (0, 0, -1), "Plaque du coffret électrique (EPS)", "[O] nom, contenu et place du coffret, manuel 7.9 ; [E] plaque"); pose("coffre_dctu", "SOUTE_DCTU", H_CAL(4.75, 3.95, 1.62), (1, 0, 0), (0, 0, -1), "Plaque du boîtier de données du moteur", "[O] nom, manuel 7.15.8 ; [E] plaque")
    pose("coffret_creme",''')
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
