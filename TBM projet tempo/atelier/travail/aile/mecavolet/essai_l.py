import sys; sys.dont_write_bytecode = True; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G
for x in G.FERRURES_LOGEMENT + [45.0]:
    L = G.logement_volet(x, 33); P = G.ligne_bielles(x); d = np.linalg.norm(L - [P[2], P[1]], axis=1); print("x", x, "axe a,y", P[2].round(2), P[1].round(2), "longeron", float(G.LONGERON_AR(x)).__round__(2), "distance mini au volet", d.min().round(2), "haut", float(G.y_haut(x, P[2])).__round__(2), "bas", float(G.y_bas(x, P[2])).__round__(2), "levre b", float(G.LEVRE_B(x)).__round__(2), "nez", float(G.a_nez(x)).__round__(2))
    print("   courbe (a,y)", [(round(float(a), 2), round(float(y), 2)) for a, y in L[::3]])
print(G.JEU_LEVRE, G.EP_LEVRE, [n for n in dir(G) if "ENC" in n or "LOG" in n or "PLAQ" in n])
