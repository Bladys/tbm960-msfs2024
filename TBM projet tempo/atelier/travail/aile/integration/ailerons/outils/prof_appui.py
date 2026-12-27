# profondeur de la ferrure d'appui sous l'extrados, et profondeur du panneau du logement du volet, le long de x
import sys, math; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
for x in (158.75, 159.3, 175.0, 186.2, 196.0):
    a = float(G.SPOILER_AV(x)); b = float(G.LEVRE_B(x)); d = .22 * float(G.y_haut(x, b) - G.y_bas(x, b)); al = float(G.LONGERON_AR(x)); o = K._axs(x)
    print("x %.2f : bord avant %.2f bord arriere %.2f longeron %.2f axe a %.2f y %.3f (sous l'extrados %.3f) ; panneau du logement %.3f in ; epaisseur aile au bord avant %.2f" % (x, a, float(G.SPOILER_AR(x)), al, o[2], o[1], float(G.y_haut(x, o[2])) - o[1], d, float(G.y_haut(x, a) - G.y_bas(x, a))))
