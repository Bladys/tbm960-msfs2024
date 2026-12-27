import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, cotes_aile as G
np.set_printoptions(precision=3, suppress=True)
for n in ("aileron_i", "aileron_e", "saumon", "fixe_e", "volet_e"):
    try:
        print(n, G.PLANS[n], [np.asarray(q).round(3).tolist() for q in G.plan_bout(n)])
        for a in (-160, -163, -165.8, -167.5, -170, -175, -180): print("   a", a, " y+3 %.3f  y+.7 %.3f  y-2 %.3f" % tuple(G.x_plan(n, y, a) for y in (3, .7, -2)))
    except Exception as x: print(n, repr(x))
print("I", G.AILERON_I, "E", G.AILERON_E); print("SP", G.SPOILER_I, G.SPOILER_E)
print("RAIL_E mat", G.RAIL_E.mat()); print("trous", [k for k in dir(G) if "RAIL" in k])
for x in (150, 153.6, 157, 159.3, 172, 186.2, 197, 233.5, 238): 
    print(x, "long %.3f" % G.LONGERON_AR(x), "yh %.3f yb %.3f a -164: %.3f %.3f  -167: %.3f %.3f" % (G.y_haut(x, G.LONGERON_AR(x)), G.y_bas(x, G.LONGERON_AR(x)), G.y_haut(x, -164.0), G.y_bas(x, -164.0), G.y_haut(x, -167.0), G.y_bas(x, -167.0)))
