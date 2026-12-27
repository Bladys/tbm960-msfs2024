import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
np.set_printoptions(precision=1, suppress=True); MM = 1 / 25.4
for n, x in (("commande", G.X_SPOILER_COMMANDE), ("appui", G.X_SPOILER_APPUI)): print("axe spoiler", n, x, K._axs(x), "cmd", K.vers_cmd(K._axs(x)))
print("fond spoiler (dessus) dans le repere cmd, a z = 15 :")
for x in (150, 156, 160, 165, 168.1, 172, 176, 182, 186.2, 190, 196):
    a = float(G.LONGERON_AR(x)) - 15 * MM; b = float(G.LEVRE_B(x)); y = float(G.y_haut(x, a)) - (.22 * float(G.y_haut(x, b) - G.y_bas(x, b)) - .079); print("  x", x, K.vers_cmd(np.array([x, y, a])), "SP_AV %.2f LONG %.2f" % (G.SPOILER_AV(x), G.LONGERON_AR(x)))
for nom, plan in (("NERVURE_E t-76", (G.RAIL_E, -76.0)), ("rail E t0", (G.RAIL_E, 0.0)), ("PAROI_E t26.6", (G.RAIL_E, 26.6))):
    for y in (-4.5, -3, -1.5, 0): print(nom, "y", y, "x a la cote du longeron", round(float(G.x_plan(plan, y, -161.8)), 2), end=" ; ")
    print()
for h in (216, 336):
    P = G.RAIL_E.pt(-209, h, 0); print("oreille rail E h", h, P, "cmd", K.vers_cmd(P))
