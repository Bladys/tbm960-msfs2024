# -*- coding: utf-8 -*-
"""cinquieme passe : triangles rendus la ou ils ne se voient pas (budget 45 000)."""
import sys
F, D = sys.argv[1], sys.argv[2]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:160]); t = t.replace(a, b)


rem("PAS_C = 5.4 ", "PAS_C = 6.2 ")
# connecteurs du coffret : plus de disques caches sous le corps, manchons de reperage ouverts
rem('revolution([(-.30, 0), (-.30, .27), (.06, .29), (.08, .22), (.14, .22), (.14, 0)], 14, "nickel")', 'revolution([(-.30, 0), (-.30, .27), (.06, .29), (.08, .22), (.14, .22)], 12, "nickel")')
rem('revolution([(.12, 0), (.12, .23), (.16, .26), (.98, .26), (1.05, .23), (1.05, .17), (.86, .15), (.86, 0)], 18, "plastique_blanc", fins=[f1] * 3 + [f2] * 4)', 'revolution([(.13, .25), (.98, .26), (1.05, .23), (1.05, .17), (.86, .15), (.86, 0)], 16, "plastique_blanc", fins=[f1] + [f2] * 4)')
rem('tige(-.15, .15, .148, 9, "cable_blanc")', 'revolution([(-.15, .120), (-.15, .146), (.15, .146), (.15, .120)], 9, "cable_blanc")')
rem('    L.append(d_(elec + p, "SOUTE_ELEC"', '    s = oriente(elec + p); s.sens = True; L.append(d_(s, "SOUTE_ELEC"'); rem('[E] forme du coffret, nature des connecteurs", (0, 5, 0), densite=.45))', '[E] forme du coffret, nature des connecteurs", (0, 5, 0), densite=.45, ouvert=1))')
# anneaux et boucles : dessous plaque au plancher
rem('pl = bloc(rect(1.15, .92, .22, pas=45), .0, .07, .02, "inox") + bloc(rect(.42, .30, .05, pas=90), .04, .22, .03, "inox")', 'pl = ouvre(bloc(rect(1.15, .92, .22, pas=45), .0, .07, .02, "inox"), vers=(0, 0, -1.0)) + ouvre(bloc(rect(.42, .30, .05, pas=90), .04, .22, .03, "inox"), vers=(0, 0, -1.0))')
rem('p += bloc(rect(1.62, 1.36, .12, pas=45), 0, .10, .03, "alu_brosse").T(M)', 'p += ouvre(bloc(rect(1.62, 1.36, .12, pas=45), 0, .10, .03, "alu_brosse"), vers=(0, 0, -1.0)).T(M)')
rem('    L.append(d_(ann + p, "SOUTE_ARRIMAGE"', '    p = oriente(ann + p); p.sens = True; L.append(d_(p, "SOUTE_ARRIMAGE"'); rem('"[R] présence ; [E] forme, places", (0, 5, 0))); return L', '"[R] présence ; [E] forme, places", (0, 5, 0), ouvert=1)); return L')
# capuchon du chargeur
rem('revolution([(1.10, 0), (1.10, .44), (1.14, .475), (1.34, .475), (1.36, .45), (1.42, .45), (1.44, .475), (1.62, .475), (1.68, .44), (1.70, .30), (1.76, .27), (1.76, 0)], 24, "alu_poli_ext", seuil=30)', 'revolution([(1.10, .36), (1.10, .455), (1.13, .475), (1.35, .475), (1.38, .445), (1.41, .475), (1.62, .475), (1.68, .44), (1.70, .30), (1.76, .27), (1.76, 0)], 24, "alu_poli_ext", seuil=30)')
rem('(1.18, .37), (1.18, 0)], 20, "nickel", seuil=30)', '(1.12, .37)], 20, "nickel", seuil=30)')
rem('], .032, 5, "inox_poli", .35); L.append(d_(p.T(N), "GPU_CHARGEUR"', '], .032, 5, "inox_poli", .35); p = oriente(p); p.sens = True; p = p.T(N); p.sens = True; L.append(d_(p, "GPU_CHARGEUR"'); rem('"[M] LVYd, F-HAHF place ; [E] forme", (5, -5, 2), densite=1.1)); return L', '"[M] LVYd, F-HAHF place ; [E] forme", (5, -5, 2), densite=1.1, ouvert=1)); return L')
# cable de parc : colliers noirs plus simples, sections doublees retirees
rem('q += bloc(ovale(1.20, .64, 16), -.13, .13, .03, "noir_mat", bas=.03)', 'q += bloc(ovale(1.20, .64, 12), -.13, .13, .03, "noir_mat", bas=.03)')
open(F, "w", encoding="utf-8", newline="\n").write(t)
t = open(D, encoding="utf-8").read(); rem("coffre_trous_av=(13.60, 3.50), coffre_trous_ar=(13.60, 4.63))", "coffre_trous_av=(13.58, 3.50), coffre_trous_ar=(13.58, 4.62))"); open(D, "w", encoding="utf-8", newline="\n").write(t); print("ok")
