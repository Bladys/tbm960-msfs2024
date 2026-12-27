import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
np.set_printoptions(precision=3, suppress=True)
print("AILERON_I", G.AILERON_I, "E", G.AILERON_E, "axe", K.AX_AIL, "av", K._av, "ha", K._ha)
print("RAIL_E: O", G.RAIL_E.O, "U", G.U_VOLET, "R", G.R_VOLET, "H", G.H_VOLET)
E = G.AILERON_E
for n in ("aileron_e", "saumon"): print(n, "x au droit de l'axe", float(G.x_plan(n, E[1], E[2])))
print("t (mm) de AILERON_E depuis RAIL_E", G.RAIL_E.sht(E))
c = G.axe_aileron(K.X_GUIGNOL); print("axe a X_GUIGNOL", c, G.RAIL_E.sht(c))
print("HB0", K.HB0, G.RAIL_E.sht(K.HB0)); print("A0", K.E0["A"], "B0", K.E0["B"], "K0", K.K0, "D", K.D_TAMB, "R", K.R_PIV)
for x in (229, 232, 233.5, 236, 238, 239, 240, 241):
    for a in (-150, -153, -155, -158, float(G.LONGERON_AR(x)), -162, -164, -166, -168):
        try: print("x %.1f a %.2f : yh %.2f yb %.2f" % (x, a, G.y_haut(x, a), G.y_bas(x, a)), end=" | ")
        except Exception as e: print("x", x, a, repr(e))
    print()
print("bords : AILERON_H", [round(float(G.AILERON_H(x)), 2) for x in (201, 220, 239)], "B0", [round(float(G.AILERON_B0(x)), 2) for x in (201, 220, 239)], "B1", [round(float(G.AILERON_B1(x)), 2) for x in (201, 220, 239)], "LONGERON", [round(float(G.LONGERON_AR(x)), 2) for x in (201, 220, 239)])
for x in (201.5, 210, 220, 230, 238.5):
    S = G.section_aileron(x); O = G.axe_aileron(x); print("x", x, "axe", O, "nez avant a %.2f y %.2f ; haut nez y %.2f ; yb %.2f yh(levre) %.2f" % (S[:, 0].max(), S[S[:, 0].argmax(), 1], S[14:39, 1].max(), G.y_bas(x, O[2]), G.y_haut(x, G.AILERON_H(x))), "rayon %.2f" % np.hypot(*(S[20] - O[[2, 1]])))
